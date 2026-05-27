// ============================================================
// 학생 성적 관리 시스템 - 백엔드 서버 (Node.js + Express)
// ============================================================

const express = require('express');
const mysql   = require('mysql2/promise');
const cors    = require('cors');

const app  = express();
const PORT = process.env.PORT || 8080;

// ─── 미들웨어 설정 ───────────────────────────────────────
app.use(cors());              // 프론트엔드(다른 포트)에서 요청 허용
app.use(express.json());      // JSON 요청 바디 파싱

// ─── DB 연결 풀 생성 ─────────────────────────────────────
// 연결 풀(pool): 매 요청마다 연결을 새로 만들지 않고 재사용
let pool;

async function createPool() {
    // DB가 준비될 때까지 최대 10번 재시도 (Docker 특성상 DB가 늦게 뜰 수 있음)
    for (let i = 0; i < 10; i++) {
        try {
            pool = mysql.createPool({
                host     : process.env.DB_HOST     || 'localhost',
                user     : process.env.DB_USER     || 'gradeuser',
                password : process.env.DB_PASSWORD || 'grade1234',
                database : process.env.DB_NAME     || 'gradedb',
                charset  : 'UTF8MB4_UNICODE_CI',
                waitForConnections: true,
                connectionLimit   : 10,
            });
            // 연결 테스트 + 한국어 인코딩 강제 설정
            await pool.query("SET NAMES 'utf8mb4'");
            await pool.query('SELECT 1');
            console.log('✅ DB 연결 성공 (utf8mb4)');
            return;
        } catch (err) {
            console.log(`⏳ DB 연결 대기 중... (${i + 1}/10)`);
            await new Promise(r => setTimeout(r, 3000)); // 3초 대기
        }
    }
    throw new Error('DB 연결 실패 - 서버를 종료합니다.');
}

// ─── 등급 계산 함수 ──────────────────────────────────────
// 평균 점수를 받아 등급 문자열 반환
function calculateGrade(average) {
    if (average >= 90) return 'A';
    if (average >= 80) return 'B';
    if (average >= 70) return 'C';
    if (average >= 60) return 'D';
    return 'F';
}

// ============================================================
// API 라우터 - 학생 (students)
// ============================================================

// [GET] /api/students - 전체 학생 목록 조회
app.get('/api/students', async (req, res) => {
    try {
        const [rows] = await pool.query(
            'SELECT id, name, student_no, created_at FROM students ORDER BY name COLLATE utf8mb4_unicode_ci'
        );
        res.json(rows);
    } catch (err) {
        console.error('학생 목록 조회 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// [POST] /api/students - 학생 등록
app.post('/api/students', async (req, res) => {
    const { name, student_no } = req.body;

    // 입력값 검증
    if (!name || !student_no) {
        return res.status(400).json({ error: '이름과 학번을 모두 입력해주세요.' });
    }

    try {
        const [result] = await pool.query(
            'INSERT INTO students (name, student_no) VALUES (?, ?)',
            [name.trim(), student_no.trim()]
        );
        res.status(201).json({
            message : '학생이 등록되었습니다.',
            id      : result.insertId,
            name,
            student_no,
        });
    } catch (err) {
        // 학번 중복 에러 처리
        if (err.code === 'ER_DUP_ENTRY') {
            return res.status(409).json({ error: '이미 존재하는 학번입니다.' });
        }
        console.error('학생 등록 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// [DELETE] /api/students/:id - 학생 삭제 (성적도 함께 삭제됨 - CASCADE)
app.delete('/api/students/:id', async (req, res) => {
    try {
        await pool.query('DELETE FROM students WHERE id = ?', [req.params.id]);
        res.json({ message: '학생이 삭제되었습니다.' });
    } catch (err) {
        console.error('학생 삭제 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// ============================================================
// API 라우터 - 성적 (scores)
// ============================================================

// [POST] /api/scores - 성적 입력
app.post('/api/scores', async (req, res) => {
    const { student_id, subject, score } = req.body;

    // 입력값 검증
    if (!student_id || !subject || score === undefined) {
        return res.status(400).json({ error: '학생, 과목, 점수를 모두 입력해주세요.' });
    }
    if (score < 0 || score > 100) {
        return res.status(400).json({ error: '점수는 0~100 사이여야 합니다.' });
    }

    try {
        const [result] = await pool.query(
            'INSERT INTO scores (student_id, subject, score) VALUES (?, ?, ?)',
            [student_id, subject.trim(), score]
        );
        res.status(201).json({
            message : '성적이 저장되었습니다.',
            id      : result.insertId,
        });
    } catch (err) {
        console.error('성적 입력 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// ============================================================
// API 라우터 - 결과 조회 (results)
// ============================================================

// [GET] /api/results - 학생별 평균·등급 포함 전체 조회
app.get('/api/results', async (req, res) => {
    try {
        // JOIN으로 학생 정보와 성적을 합쳐서 가져옴
        const [rows] = await pool.query(`
            SELECT
                s.id          AS student_id,
                s.name        AS student_name,
                s.student_no,
                sc.id         AS score_id,
                sc.subject,
                sc.score
            FROM students s
            LEFT JOIN scores sc ON s.id = sc.student_id
            ORDER BY s.name COLLATE utf8mb4_unicode_ci, sc.subject
        `);

        // 학생별로 그룹핑하여 평균·등급 계산
        const studentMap = {};
        for (const row of rows) {
            if (!studentMap[row.student_id]) {
                studentMap[row.student_id] = {
                    student_id  : row.student_id,
                    student_name: row.student_name,
                    student_no  : row.student_no,
                    scores      : [],
                };
            }
            // 성적이 있는 경우만 추가
            if (row.score_id) {
                studentMap[row.student_id].scores.push({
                    id     : row.score_id,
                    subject: row.subject,
                    score  : row.score,
                });
            }
        }

        // 평균·등급 계산 후 배열로 변환
        const results = Object.values(studentMap).map(student => {
            const scores  = student.scores;
            const average = scores.length > 0
                ? Math.round(scores.reduce((sum, s) => sum + s.score, 0) / scores.length)
                : null;
            return {
                ...student,
                average,
                grade: average !== null ? calculateGrade(average) : '-',
            };
        });

        res.json(results);
    } catch (err) {
        console.error('결과 조회 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// [PUT] /api/students/:id - 학생 정보 수정 (Update)
// - URL 파라미터(:id)로 수정 대상 특정
// - body: { name, student_no } 전달
// - 학번 중복 시 409 Conflict 반환 (UNIQUE 제약 조건)
app.put('/api/students/:id', async (req, res) => {
    const { name, student_no } = req.body;
    if (!name || !student_no) {
        return res.status(400).json({ error: '이름과 학번을 모두 입력해주세요.' });
    }
    try {
        await pool.query(
            'UPDATE students SET name=?, student_no=? WHERE id=?',
            [name.trim(), student_no.trim(), req.params.id]
        );
        res.json({ message: '학생 정보가 수정되었습니다.' });
    } catch (err) {
        if (err.code === 'ER_DUP_ENTRY') {
            return res.status(409).json({ error: '이미 존재하는 학번입니다.' });
        }
        console.error('학생 수정 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// [PUT] /api/scores/:id - 성적 수정 (Update)
// - URL 파라미터(:id)로 수정할 scores 행 특정
// - body: { score } 전달 (0~100 범위 검증)
// - 수정 후 /api/results 재조회 시 평균·등급 자동 재계산됨
app.put('/api/scores/:id', async (req, res) => {
    const { score } = req.body;
    if (score === undefined || score < 0 || score > 100) {
        return res.status(400).json({ error: '점수는 0~100 사이여야 합니다.' });
    }
    try {
        await pool.query('UPDATE scores SET score=? WHERE id=?', [score, req.params.id]);
        res.json({ message: '성적이 수정되었습니다.' });
    } catch (err) {
        console.error('성적 수정 오류:', err);
        res.status(500).json({ error: '서버 오류' });
    }
});

// ─── 서버 시작 ───────────────────────────────────────────
createPool().then(() => {
    app.listen(PORT, () => {
        console.log(`🚀 백엔드 서버 실행 중: http://localhost:${PORT}`);
    });
}).catch(err => {
    console.error(err.message);
    process.exit(1);
});
