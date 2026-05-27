import random

random.seed(42)

surnames = ['김','이','박','최','정','강','조','윤','장','임','한','오','서','신','권','황','안','송','류','전','홍','고','문','양','손','배','백','허','유','남']
given = [
    '민준','서현','지훈','수빈','현우','예진','재현','미소','태현','수민',
    '지수','준혁','예린','민서','동현','하은','승현','지민','유진','정민',
    '서준','다은','현진','건우','소현','원준','나연','성민','혜진','도현',
    '채원','현수','지은','준서','미래','태우','수현','은지','재민','하린',
    '민혁','소연','준영','혜원','성준','지혜','기현','다현','찬호','영서',
    '주원','민아','병준','혜수','우진','나현','진호','연수','상현','규민',
    '아름','병호','세진','정우','경민','혜인','태민','지현','용준','민경',
    '재영','선호','경아','세현','윤서','지원','은현','선우','소라','민호',
    '태양','하늘','바다','가온','한솔','슬기','빛나','기쁨','아진','나라',
    '승진','재호','성호','종현','병민','찬영','용민','석현','영준','동진',
]

# 100개 고유 이름
all_names = []
for s in surnames:
    for g in given:
        name = s + g
        if name not in all_names:
            all_names.append(name)
        if len(all_names) == 100:
            break
    if len(all_names) == 100:
        break

# 학번 (2024:34명, 2025:33명, 2026:33명)
years = [2024]*34 + [2025]*33 + [2026]*33
random.shuffle(years)
used_nos = set()
student_nos = []
for y in years:
    while True:
        suffix = random.randint(1000, 9999)
        no = str(y) + str(suffix)
        if no not in used_nos:
            used_nos.add(no)
            student_nos.append(no)
            break

subjects = ['국어', '영어', '수학', '과학', '사회']

lines = []
lines.append("-- ============================================================")
lines.append("-- 학생 성적 관리 시스템 - DB 초기화 스크립트")
lines.append("-- Docker 최초 실행 시 자동으로 실행됨")
lines.append("-- ============================================================")
lines.append("")
lines.append("ALTER DATABASE gradedb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
lines.append("USE gradedb;")
lines.append("")
lines.append("-- ─── 학생 테이블 ────────────────────────────────────────")
lines.append("CREATE TABLE IF NOT EXISTS students (")
lines.append("    id         INT AUTO_INCREMENT PRIMARY KEY,")
lines.append("    name       VARCHAR(50)  NOT NULL,")
lines.append("    student_no VARCHAR(20)  NOT NULL UNIQUE,")
lines.append("    created_at DATETIME     DEFAULT CURRENT_TIMESTAMP")
lines.append(") CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
lines.append("")
lines.append("-- ─── 성적 테이블 ────────────────────────────────────────")
lines.append("CREATE TABLE IF NOT EXISTS scores (")
lines.append("    id         INT AUTO_INCREMENT PRIMARY KEY,")
lines.append("    student_id INT          NOT NULL,")
lines.append("    subject    VARCHAR(50)  NOT NULL,")
lines.append("    score      INT          NOT NULL,")
lines.append("    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE")
lines.append(") CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
lines.append("")
lines.append("-- ─── 학생 100명 등록 ───────────────────────────────────")

for name, no, year in zip(all_names, student_nos, years):
    dt = f"{year}-03-01 09:00:00"
    lines.append(f"INSERT INTO students (name, student_no, created_at) VALUES ('{name}', '{no}', '{dt}');")

lines.append("")
lines.append("-- ─── 성적 데이터 (학생별 5과목 랜덤) ──────────────────")

for sid in range(1, 101):
    for subj in subjects:
        score = random.randint(40, 100)
        lines.append(f"INSERT INTO scores (student_id, subject, score) VALUES ({sid}, '{subj}', {score});")

output = '\n'.join(lines)
with open(r'C:\Users\user\OneDrive\바탕 화면\student-grade-system\db\init.sql', 'w', encoding='utf-8') as f:
    f.write(output)

print(f"완료: 학생 {len(all_names)}명, 성적 {len(all_names)*len(subjects)}건")
print(f"2024년: {years.count(2024)}명, 2025년: {years.count(2025)}명, 2026년: {years.count(2026)}명")
