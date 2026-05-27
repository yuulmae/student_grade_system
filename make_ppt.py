"""
학생 성적 관리 시스템 - 중간고사 발표 PPT 자동 생성 스크립트
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

# ── 색상 팔레트 ──────────────────────────────────
DARK_BLUE  = RGBColor(0x1B, 0x3A, 0x6B)   # 제목 배경
MID_BLUE   = RGBColor(0x27, 0x5D, 0xA6)   # 강조
LIGHT_BLUE = RGBColor(0xD6, 0xE4, 0xF7)   # 배경 포인트
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
GRAY       = RGBColor(0x55, 0x55, 0x55)
GREEN      = RGBColor(0x1A, 0x7A, 0x4A)
ORANGE     = RGBColor(0xC0, 0x55, 0x00)

# ── 슬라이드 레이아웃 ─────────────────────────────
BLANK = prs.slide_layouts[6]   # 완전 빈 슬라이드

# ════════════════════════════════════════════════
# 헬퍼 함수들
# ════════════════════════════════════════════════
def add_rect(slide, l, t, w, h, fill_color=None, line_color=None, line_w=None):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    fill = shape.fill
    if fill_color:
        fill.solid()
        fill.fore_color.rgb = fill_color
    else:
        fill.background()
    line = shape.line
    if line_color:
        line.color.rgb = line_color
        if line_w:
            line.width = line_w
    else:
        line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h,
             font_size=18, bold=False, color=WHITE,
             align=PP_ALIGN.LEFT, wrap=True):
    txb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return txb

def add_slide_header(slide, title, subtitle=""):
    """슬라이드 상단 헤더 바"""
    add_rect(slide, 0, 0, 13.33, 1.1, fill_color=DARK_BLUE)
    add_text(slide, title, 0.4, 0.15, 10, 0.8,
             font_size=28, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        add_text(slide, subtitle, 0.45, 0.72, 10, 0.35,
                 font_size=13, bold=False, color=LIGHT_BLUE, align=PP_ALIGN.LEFT)
    # 슬라이드 번호 장식 라인
    add_rect(slide, 0, 1.1, 13.33, 0.04, fill_color=MID_BLUE)

def add_bullet_box(slide, title, bullets, l, t, w, h, icon="▶"):
    """제목+불릿 박스 컴포넌트"""
    add_rect(slide, l, t, w, h, fill_color=LIGHT_BLUE)
    add_rect(slide, l, t, w, 0.52, fill_color=MID_BLUE)
    add_text(slide, title, l+0.12, t+0.07, w-0.25, 0.42,
             font_size=16, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    txb = slide.shapes.add_textbox(Inches(l+0.12), Inches(t+0.58), Inches(w-0.25), Inches(h-0.68))
    txb.word_wrap = True
    tf = txb.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = f"{icon}  {b}"
        run.font.size = Pt(15)
        run.font.color.rgb = DARK_BLUE

def add_code_box(slide, code_text, l, t, w, h, title=""):
    """코드 블록 박스"""
    add_rect(slide, l, t, w, h, fill_color=RGBColor(0x1E, 0x1E, 0x2E))
    if title:
        add_rect(slide, l, t, w, 0.35, fill_color=RGBColor(0x2D, 0x2D, 0x3F))
        add_text(slide, title, l+0.1, t+0.04, w-0.2, 0.28,
                 font_size=11, bold=True, color=RGBColor(0xA0, 0xC0, 0xFF))
        code_top = t + 0.38
    else:
        code_top = t + 0.1
    txb = slide.shapes.add_textbox(
        Inches(l+0.15), Inches(code_top), Inches(w-0.3), Inches(h-0.5))
    txb.word_wrap = False
    tf = txb.text_frame
    tf.word_wrap = False
    lines = code_text.strip().split('\n')
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size = Pt(10)
        run.font.name = "Consolas"
        run.font.color.rgb = RGBColor(0xCC, 0xE5, 0xFF)

# ════════════════════════════════════════════════════════════════
# 슬라이드 1: 표지
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)

# 배경
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=DARK_BLUE)
add_rect(slide, 0, 5.8, 13.33, 1.7, fill_color=MID_BLUE)
add_rect(slide, 0, 3.3, 13.33, 0.06, fill_color=LIGHT_BLUE)

# 장식 원
for cx, cy, sz, alpha in [(11.5, 1.2, 2.5, RGBColor(0x27,0x5D,0xA6)),
                           (12.2, 2.8, 1.5, RGBColor(0x1B,0x3A,0x6B))]:
    r = slide.shapes.add_shape(9, Inches(cx), Inches(cy), Inches(sz), Inches(sz))
    r.fill.solid(); r.fill.fore_color.rgb = alpha; r.line.fill.background()

add_text(slide, "학생 성적 관리 시스템",
         0.8, 1.4, 10, 1.2, font_size=40, bold=True, color=WHITE)
add_text(slide, "Student Grade Management System",
         0.85, 2.65, 10, 0.6, font_size=18, bold=False, color=LIGHT_BLUE)
add_text(slide, "Docker Compose  ·  Node.js REST API  ·  MySQL  ·  Nginx",
         0.85, 3.5, 12, 0.5, font_size=15, bold=False, color=LIGHT_BLUE)

add_text(slide, "한국폴리텍대학 스마트금융과",
         0.8, 6.0, 6, 0.5, font_size=14, bold=False, color=WHITE)
add_text(slide, "2025년 중간고사 프로젝트",
         0.8, 6.45, 6, 0.5, font_size=13, bold=False, color=LIGHT_BLUE)

# ════════════════════════════════════════════════════════════════
# 슬라이드 2: 목차
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "목차", "Contents")

items = [
    ("01", "프로젝트 개요",       "개발 배경 및 목표"),
    ("02", "기술 스택",           "사용 기술 및 선택 이유"),
    ("03", "시스템 아키텍처",     "컨테이너 구조 및 네트워크"),
    ("04", "DB 설계",             "테이블 구조 및 관계"),
    ("05", "REST API 명세",       "CRUD 엔드포인트 6개"),
    ("06", "주요 기능 시연",      "등록·성적입력·결과조회·수정"),
    ("07", "수업 내용 적용",      "Docker, REST, DB 개념 적용 포인트"),
    ("08", "트러블슈팅",          "해결한 문제 3가지"),
]

cols = 2
rows = 4
for i, (num, title, sub) in enumerate(items):
    col = i % cols
    row = i // cols
    lx = 0.5 + col * 6.4
    ty = 1.4 + row * 1.45
    add_rect(slide, lx, ty, 6.0, 1.25,
             fill_color=WHITE, line_color=MID_BLUE, line_w=15000)
    add_rect(slide, lx, ty, 0.65, 1.25, fill_color=MID_BLUE)
    add_text(slide, num, lx+0.05, ty+0.25, 0.55, 0.7,
             font_size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, title, lx+0.75, ty+0.1, 5.0, 0.5,
             font_size=15, bold=True, color=DARK_BLUE)
    add_text(slide, sub, lx+0.75, ty+0.62, 5.0, 0.45,
             font_size=12, bold=False, color=GRAY)

# ════════════════════════════════════════════════════════════════
# 슬라이드 3: 프로젝트 개요
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "01  프로젝트 개요", "Project Overview")

add_bullet_box(slide, "개발 배경", [
    "학생 성적을 수동으로 엑셀 관리 → 실수 多, 공유 불편",
    "DB + 웹 서버 기반으로 누구나 접근 가능한 시스템 필요",
    "수업에서 배운 Docker · REST API · DB 설계를 직접 적용",
], 0.4, 1.3, 5.9, 3.1)

add_bullet_box(slide, "구현 기능  (CRUD 완전 구현)", [
    "학생 등록 / 조회 / 수정 / 삭제",
    "과목별 성적 입력 / 수정",
    "평균 계산 및 등급 자동 산출  (A~F)",
    "결과 조회 탭 아코디언 UI  (학생별 접기/펼치기)",
], 6.5, 1.3, 6.4, 3.1)

add_bullet_box(slide, "개발 목표", [
    "컨테이너 3개로 구성된 완전한 웹 서비스 구현",
    "단일 명령어 (docker-compose up) 로 전체 실행",
    "REST API 표준 설계  (GET / POST / PUT / DELETE)",
], 0.4, 4.6, 12.5, 2.6)

# ════════════════════════════════════════════════════════════════
# 슬라이드 4: 기술 스택
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "02  기술 스택", "Tech Stack")

techs = [
    ("Frontend",  "Nginx + HTML/CSS/JS",   "정적 파일 서빙\n단일 페이지 앱(SPA)\n3탭 UI 구성",        MID_BLUE),
    ("Backend",   "Node.js + Express",     "REST API 서버\n포트 8080\nmysql2/promise 연동",      GREEN),
    ("Database",  "MySQL 8.0",             "utf8mb4 인코딩\n학생/성적 2개 테이블\nAUTO_INCREMENT PK", ORANGE),
    ("Infra",     "Docker Compose",        "3개 컨테이너 오케스트레이션\nNamed Volume (데이터 영속)\nhealthcheck 의존성", RGBColor(0x7B,0x2D,0x8B)),
]

for i, (layer, name, detail, color) in enumerate(techs):
    lx = 0.4 + i * 3.2
    add_rect(slide, lx, 1.3, 2.9, 5.5, fill_color=WHITE,
             line_color=color, line_w=20000)
    add_rect(slide, lx, 1.3, 2.9, 0.62, fill_color=color)
    add_text(slide, layer, lx+0.1, 1.34, 2.7, 0.5,
             font_size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, name, lx+0.1, 2.05, 2.7, 0.6,
             font_size=16, bold=True, color=color, align=PP_ALIGN.CENTER)
    add_text(slide, detail, lx+0.15, 2.82, 2.6, 3.5,
             font_size=14, bold=False, color=GRAY, align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# 슬라이드 5: 시스템 아키텍처
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "03  시스템 아키텍처", "System Architecture")

# 브라우저
add_rect(slide, 0.3, 1.5, 2.2, 1.2, fill_color=LIGHT_BLUE, line_color=MID_BLUE, line_w=15000)
add_text(slide, "브라우저", 0.3, 1.65, 2.2, 0.4, font_size=13, bold=True, color=DARK_BLUE, align=PP_ALIGN.CENTER)
add_text(slide, "http://localhost", 0.3, 2.1, 2.2, 0.35, font_size=10, color=GRAY, align=PP_ALIGN.CENTER)

# 화살표 텍스트
add_text(slide, "HTTP :80  →", 2.6, 1.95, 1.5, 0.3, font_size=10, color=DARK_BLUE, bold=True)

# Nginx
add_rect(slide, 4.1, 1.3, 2.5, 1.6, fill_color=WHITE, line_color=GREEN, line_w=20000)
add_rect(slide, 4.1, 1.3, 2.5, 0.45, fill_color=GREEN)
add_text(slide, "grade_frontend", 4.1, 1.33, 2.5, 0.4, font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "Nginx", 4.1, 1.85, 2.5, 0.35, font_size=14, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
add_text(slide, "index.html 서빙", 4.1, 2.25, 2.5, 0.4, font_size=10, color=GRAY, align=PP_ALIGN.CENTER)

# 화살표
add_text(slide, "REST API :8080  →", 6.7, 1.95, 2.2, 0.3, font_size=10, color=DARK_BLUE, bold=True)

# Node.js
add_rect(slide, 8.9, 1.3, 2.5, 1.6, fill_color=WHITE, line_color=MID_BLUE, line_w=20000)
add_rect(slide, 8.9, 1.3, 2.5, 0.45, fill_color=MID_BLUE)
add_text(slide, "grade_backend", 8.9, 1.33, 2.5, 0.4, font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "Node.js", 8.9, 1.85, 2.5, 0.35, font_size=14, bold=True, color=MID_BLUE, align=PP_ALIGN.CENTER)
add_text(slide, "Express REST API", 8.9, 2.25, 2.5, 0.4, font_size=10, color=GRAY, align=PP_ALIGN.CENTER)

# MySQL
add_rect(slide, 8.9, 3.5, 2.5, 1.6, fill_color=WHITE, line_color=ORANGE, line_w=20000)
add_rect(slide, 8.9, 3.5, 2.5, 0.45, fill_color=ORANGE)
add_text(slide, "grade_db", 8.9, 3.53, 2.5, 0.4, font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "MySQL 8.0", 8.9, 4.05, 2.5, 0.35, font_size=14, bold=True, color=ORANGE, align=PP_ALIGN.CENTER)
add_text(slide, "gradedb / 포트 3306", 8.9, 4.45, 2.5, 0.4, font_size=10, color=GRAY, align=PP_ALIGN.CENTER)

# 수직 화살표
add_text(slide, "↕  mysql2/promise", 9.0, 3.05, 2.5, 0.35, font_size=10, color=DARK_BLUE, bold=True)

# Docker Compose 박스
add_rect(slide, 3.8, 1.0, 8.0, 4.5, fill_color=None, line_color=RGBColor(0xAA,0xAA,0xAA), line_w=12000)
add_text(slide, "Docker Compose  (grade_network)", 4.0, 1.0, 6.0, 0.4,
         font_size=11, bold=True, color=GRAY)

# 네트워크/볼륨 설명
add_bullet_box(slide, "컨테이너 의존성 순서", [
    "1.  grade_db 먼저 기동 (healthcheck 통과 대기)",
    "2.  grade_backend 기동 (DB 연결 10회 재시도)",
    "3.  grade_frontend 기동 (Nginx 서빙 시작)",
], 0.3, 5.7, 6.0, 1.5)
add_bullet_box(slide, "데이터 영속성", [
    "db_data Named Volume → 컨테이너 삭제해도 데이터 유지",
    "init.sql 바인드 마운트 → 최초 실행 시 자동 테이블 생성",
], 6.5, 5.7, 6.4, 1.5)

# ════════════════════════════════════════════════════════════════
# 슬라이드 6: DB 설계
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "04  DB 설계", "Database Design")

# students 테이블
add_rect(slide, 0.4, 1.3, 5.5, 3.5, fill_color=WHITE, line_color=MID_BLUE, line_w=20000)
add_rect(slide, 0.4, 1.3, 5.5, 0.5, fill_color=MID_BLUE)
add_text(slide, "students 테이블", 0.5, 1.35, 5.3, 0.4,
         font_size=14, bold=True, color=WHITE)
rows_data = [
    ("student_id", "INT", "PK, AUTO_INCREMENT"),
    ("name",       "VARCHAR(50)", "학생 이름"),
    ("student_no", "VARCHAR(20)", "학번 (UNIQUE)"),
    ("created_at", "DATETIME",   "등록 시각"),
]
for i, (col, typ, desc) in enumerate(rows_data):
    bg = LIGHT_BLUE if i % 2 == 0 else WHITE
    add_rect(slide, 0.4, 1.8+i*0.6, 5.5, 0.58, fill_color=bg)
    add_text(slide, col,  0.55, 1.85+i*0.6, 1.6, 0.45, font_size=13, bold=True, color=DARK_BLUE)
    add_text(slide, typ,  2.2,  1.85+i*0.6, 1.5, 0.45, font_size=13, color=GREEN)
    add_text(slide, desc, 3.8,  1.85+i*0.6, 2.0, 0.45, font_size=12, color=GRAY)

# 관계선
add_text(slide, "1", 6.0, 2.7, 0.3, 0.4, font_size=14, bold=True, color=DARK_BLUE)
add_text(slide, "─────────────  N", 5.9, 2.95, 1.4, 0.4, font_size=13, bold=True, color=DARK_BLUE)
add_text(slide, "CASCADE DELETE", 5.75, 3.35, 1.8, 0.35, font_size=9, color=ORANGE)

# scores 테이블
add_rect(slide, 7.4, 1.3, 5.5, 4.1, fill_color=WHITE, line_color=ORANGE, line_w=20000)
add_rect(slide, 7.4, 1.3, 5.5, 0.5, fill_color=ORANGE)
add_text(slide, "scores 테이블", 7.5, 1.35, 5.3, 0.4,
         font_size=14, bold=True, color=WHITE)
rows_data2 = [
    ("score_id",   "INT",         "PK, AUTO_INCREMENT"),
    ("student_id", "INT",         "FK → students"),
    ("subject",    "VARCHAR(30)", "과목명"),
    ("score",      "INT",         "점수 (0~100)"),
    ("created_at", "DATETIME",    "입력 시각"),
]
for i, (col, typ, desc) in enumerate(rows_data2):
    bg = RGBColor(0xFF,0xF0,0xE0) if i % 2 == 0 else WHITE
    add_rect(slide, 7.4, 1.8+i*0.6, 5.5, 0.58, fill_color=bg)
    add_text(slide, col,  7.55, 1.85+i*0.6, 1.6, 0.45, font_size=13, bold=True, color=DARK_BLUE)
    add_text(slide, typ,  9.2,  1.85+i*0.6, 1.5, 0.45, font_size=13, color=GREEN)
    add_text(slide, desc, 10.8, 1.85+i*0.6, 2.0, 0.45, font_size=12, color=GRAY)

# 등급 계산 박스
add_bullet_box(slide, "등급 산출 알고리즘 (서버사이드)", [
    "A : 평균 ≥ 90점",
    "B : 평균 ≥ 80점",
    "C : 평균 ≥ 70점",
    "D : 평균 ≥ 60점",
    "F : 평균 < 60점",
], 0.4, 5.1, 5.5, 2.15, icon="•")

add_code_box(slide,
"""SELECT s.student_id, s.name,
  AVG(sc.score) AS average,
  COUNT(sc.score_id) AS cnt
FROM students s
LEFT JOIN scores sc
  ON s.student_id = sc.student_id
GROUP BY s.student_id
ORDER BY s.name
  COLLATE utf8mb4_unicode_ci;""",
7.4, 5.1, 5.5, 2.15, title="결과 조회 핵심 쿼리")

# ════════════════════════════════════════════════════════════════
# 슬라이드 7: REST API 명세
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "05  REST API 명세", "REST API Specification")

METHOD_COLORS = {
    "GET":    RGBColor(0x28, 0x80, 0x28),
    "POST":   RGBColor(0x1A, 0x5C, 0xB0),
    "PUT":    RGBColor(0xB0, 0x6A, 0x00),
    "DELETE": RGBColor(0xB0, 0x20, 0x20),
}

apis = [
    ("GET",    "/api/students",      "학생 전체 조회",    "학번 가나다 정렬 반환"),
    ("POST",   "/api/students",      "학생 등록",         "중복 학번 시 409 반환"),
    ("PUT",    "/api/students/:id",  "학생 정보 수정",    "이름·학번 수정 가능"),
    ("DELETE", "/api/students/:id",  "학생 삭제",         "성적 CASCADE 삭제"),
    ("POST",   "/api/scores",        "성적 입력",         "0~100 범위 검증"),
    ("PUT",    "/api/scores/:id",    "성적 수정",         "0~100 범위 검증"),
    ("GET",    "/api/results",       "결과 조회",         "평균·등급 포함 JOIN"),
]

for i, (method, path, title, desc) in enumerate(apis):
    ty = 1.3 + i * 0.83
    mc = METHOD_COLORS.get(method, MID_BLUE)
    add_rect(slide, 0.3, ty, 1.2, 0.72, fill_color=mc)
    add_text(slide, method, 0.3, ty+0.14, 1.2, 0.44,
             font_size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_rect(slide, 1.55, ty, 11.45, 0.72,
             fill_color=WHITE if i%2==0 else LIGHT_BLUE)
    add_text(slide, path,  1.7,  ty+0.13, 3.5, 0.48, font_size=14, bold=True, color=DARK_BLUE)
    add_text(slide, title, 5.3,  ty+0.13, 2.5, 0.48, font_size=14, bold=False, color=DARK_BLUE)
    add_text(slide, desc,  8.0,  ty+0.13, 5.0, 0.48, font_size=13, bold=False, color=GRAY)

# ════════════════════════════════════════════════════════════════
# 슬라이드 8: 주요 기능 시연 (캡처 자리)
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "06  주요 기능 시연", "Demo")

IMG_DIR = r"C:\Users\user\OneDrive\바탕 화면\student-grade-system"

screens = [
    ("학생 등록 탭",     "등록·조회·수정·삭제 CRUD",     IMG_DIR + r"\등록하기.png"),
    ("성적 입력 탭",     "과목별 점수 입력",              IMG_DIR + r"\3.png"),
    ("학생 삭제 기능",   "삭제 확인 팝업 처리",           IMG_DIR + r"\5.png"),
    ("결과 조회 (펼침)", "아코디언 → 과목별 상세",        IMG_DIR + r"\4.png"),
]

import os

for i, (title, desc, img_path) in enumerate(screens):
    col = i % 2
    row = i // 2
    lx = 0.4 + col * 6.4
    ty = 1.4 + row * 2.8
    add_rect(slide, lx, ty, 6.1, 2.4, fill_color=WHITE,
             line_color=MID_BLUE, line_w=15000)
    add_rect(slide, lx, ty, 6.1, 0.45, fill_color=MID_BLUE)
    add_text(slide, title, lx+0.1, ty+0.06, 5.9, 0.35,
             font_size=13, bold=True, color=WHITE)
    add_text(slide, desc,  lx+0.1, ty+0.52, 5.9, 0.35,
             font_size=11, color=GRAY)
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(lx+0.1), Inches(ty+0.92), Inches(5.9), Inches(1.38))
    else:
        add_text(slide, "[ 화면 캡처 이미지 삽입 ]",
                 lx+0.5, ty+1.0, 5.1, 1.0,
                 font_size=16, color=RGBColor(0xAA,0xAA,0xAA), align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# 슬라이드 9: 수업 내용 적용
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
add_slide_header(slide, "07  수업 내용 적용", "Applying Class Concepts")

points = [
    ("컨테이너 가상화",   "Docker로 Frontend/Backend/DB를 격리된 컨테이너로 분리\n서비스별 독립 배포·재시작 가능"),
    ("서비스 오케스트레이션","docker-compose.yml로 3개 컨테이너 의존성·네트워크·볼륨 한 번에 관리"),
    ("REST API 설계",     "HTTP 메서드(GET/POST/PUT/DELETE)를 자원(/students, /scores)에 매핑\nHTTP 상태코드(200/201/409/500) 적절히 반환"),
    ("관계형 DB 설계",    "students ↔ scores 1:N 관계, FK + CASCADE DELETE 적용\nutf8mb4로 한글 완전 지원"),
    ("비동기 처리",       "Node.js async/await + mysql2/promise로 논블로킹 DB 처리\nFrontend fetch API로 비동기 CRUD"),
    ("데이터 영속성",     "Named Volume(db_data)으로 컨테이너 재시작 후에도 데이터 유지"),
]

for i, (title, desc) in enumerate(points):
    col = i % 2
    row = i // 2
    lx = 0.4 + col * 6.4
    ty = 1.4 + row * 1.9
    add_rect(slide, lx, ty, 6.1, 1.75, fill_color=WHITE,
             line_color=MID_BLUE, line_w=12000)
    add_rect(slide, lx, ty, 0.15, 1.75, fill_color=MID_BLUE)
    add_text(slide, title, lx+0.28, ty+0.1, 5.7, 0.48,
             font_size=15, bold=True, color=DARK_BLUE)
    add_text(slide, desc,  lx+0.28, ty+0.62, 5.7, 1.0,
             font_size=13, color=GRAY)

# ════════════════════════════════════════════════════════════════
# 슬라이드 10: 트러블슈팅
# ════════════════════════════════════════════════════════════════
import os

troubles = [
    (
        "문제 1  |  undefined 버그",
        "증상",  "결과 조회 화면에 이름·학번이 undefined로 표시됨",
        "원인",  "프론트엔드 필드명(student_name)과 API 응답 필드명(name) 불일치",
        "해결",  "API 응답 필드명을 name, student_no 로 통일하여 수정",
        ORANGE,
        IMG_DIR + r"\7.png",
    ),
    (
        "문제 2  |  Nginx 변경사항 미반영",
        "증상",  "index.html 수정 후 브라우저에 반영되지 않음",
        "원인",  "docker-compose up 만 실행 → 이미지 재빌드 안 함 (기존 이미지 재사용)",
        "해결",  "docker-compose up --build -d 로 반드시 재빌드",
        MID_BLUE,
        IMG_DIR + r"\10.png",
    ),
    (
        "문제 3  |  한글 깨짐 (utf8mb4)",
        "증상",  "학생 이름이 DB에 ??? 또는 빈값으로 저장됨",
        "원인",  "MySQL 기본 charset = latin1 → 한글 저장 불가",
        "해결",  "CREATE DATABASE charset=utf8mb4 + 연결 시 SET NAMES utf8mb4 설정",
        GREEN,
        IMG_DIR + r"\8.png",
    ),
]

for idx, (title, l1, d1, l2, d2, l3, d3, color, img_path) in enumerate(troubles):
    slide = prs.slides.add_slide(BLANK)
    add_rect(slide, 0, 0, 13.33, 7.5, fill_color=RGBColor(0xF4, 0xF7, 0xFC))
    add_slide_header(slide, f"08  트러블슈팅  ({idx+1}/3)", "Troubleshooting")

    # ── 왼쪽: 텍스트 영역 (7.5 인치) ──
    add_rect(slide, 0.3, 1.25, 7.6, 6.0, fill_color=WHITE,
             line_color=color, line_w=18000)
    add_rect(slide, 0.3, 1.25, 7.6, 0.62, fill_color=color)
    add_text(slide, title, 0.45, 1.29, 7.3, 0.52,
             font_size=18, bold=True, color=WHITE)

    # 증상
    add_rect(slide, 0.3, 2.0, 7.6, 0.38, fill_color=RGBColor(0xFF,0xEE,0xEE) if color==ORANGE
             else RGBColor(0xE8,0xF0,0xFF) if color==MID_BLUE else RGBColor(0xE6,0xF7,0xEE))
    add_text(slide, f"❌  {l1}", 0.45, 2.02, 1.2, 0.32, font_size=13, bold=True, color=color)
    add_text(slide, d1,         1.7,  2.02, 6.1, 0.32, font_size=13, color=DARK_BLUE)

    # 원인
    add_text(slide, f"🔍  {l2}", 0.45, 2.55, 1.2, 0.35, font_size=13, bold=True, color=GRAY)
    txb = slide.shapes.add_textbox(Inches(1.7), Inches(2.52), Inches(6.1), Inches(1.2))
    txb.word_wrap = True
    tf2 = txb.text_frame; tf2.word_wrap = True
    p2 = tf2.paragraphs[0]; r2 = p2.add_run()
    r2.text = d2; r2.font.size = Pt(13); r2.font.color.rgb = GRAY

    # 구분선
    add_rect(slide, 0.4, 3.7, 7.4, 0.03, fill_color=color)

    # 해결
    add_rect(slide, 0.3, 3.85, 7.6, 0.48, fill_color=color)
    add_text(slide, f"✅  {l3}", 0.45, 3.88, 1.2, 0.38, font_size=14, bold=True, color=WHITE)
    add_text(slide, d3,          1.7,  3.88, 6.1, 0.38, font_size=14, bold=True, color=WHITE)

    # 해결 후 설명 영역
    add_rect(slide, 0.3, 4.38, 7.6, 2.7, fill_color=WHITE)
    add_text(slide, "[ 해결 후 정상 작동 확인 ]", 0.45, 4.45, 7.3, 0.4,
             font_size=13, bold=False, color=RGBColor(0xAA,0xAA,0xAA))

    # ── 오른쪽: 이미지 영역 (4.8 인치) ──
    add_rect(slide, 8.2, 1.25, 4.8, 6.0, fill_color=WHITE,
             line_color=RGBColor(0xCC,0xCC,0xCC), line_w=12000)
    add_rect(slide, 8.2, 1.25, 4.8, 0.48, fill_color=RGBColor(0xDD,0xDD,0xDD))
    add_text(slide, "발생 화면 (스크린샷)", 8.25, 1.28, 4.7, 0.38,
             font_size=13, bold=True, color=GRAY, align=PP_ALIGN.CENTER)

    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(8.25), Inches(1.8), Inches(4.7), Inches(5.1))
    else:
        # 이미지 없을 때 placeholder
        add_rect(slide, 8.35, 1.85, 4.6, 5.1,
                 fill_color=RGBColor(0xF0,0xF0,0xF0))
        add_text(slide, f"📷\n\n스크린샷을\n여기에 삽입\n\n(trouble{idx+1}.png)",
                 8.35, 2.8, 4.6, 3.2,
                 font_size=15, color=RGBColor(0xAA,0xAA,0xAA), align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# 슬라이드 11: 마무리
# ════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(BLANK)
add_rect(slide, 0, 0, 13.33, 7.5, fill_color=DARK_BLUE)
add_rect(slide, 0, 5.5, 13.33, 2.0, fill_color=MID_BLUE)
add_rect(slide, 0, 3.1, 13.33, 0.06, fill_color=LIGHT_BLUE)

add_text(slide, "감사합니다",
         1.0, 1.2, 11.0, 1.5, font_size=48, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "Q & A",
         1.0, 2.7, 11.0, 0.8, font_size=28, bold=False, color=LIGHT_BLUE, align=PP_ALIGN.CENTER)

add_text(slide, "📁  GitHub 저장소  |  🌐  http://localhost  |  🐳  docker-compose up --build -d",
         0.5, 5.7, 12.3, 0.6, font_size=13, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "학생 성적 관리 시스템  ·  한국폴리텍대학 스마트금융과  ·  2025 중간고사",
         0.5, 6.3, 12.3, 0.5, font_size=12, color=LIGHT_BLUE, align=PP_ALIGN.CENTER)

# ── 저장 ─────────────────────────────────────────
out_path = r"C:\Users\user\OneDrive\바탕 화면\student-grade-system\발표자료.pptx"
prs.save(out_path)
print(f"PPT 생성 완료: {out_path}")
