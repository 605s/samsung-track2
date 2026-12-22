"""기능 중심 테스트가 여는 화면과 보내는 입력(notes/keep.md의 줄마다)."""

PAGES = [
    "/",                        # K1 · K2 · K11 홈과 메뉴
    "/blog/",                   # K3 블로그 목록 · K4 태그 단추
    "/blog/tags/yeast/",        # K4 태그 거르기
    "/breads/",                 # K5 빵 · K14 페이지 나누기
    "/breads/anadama-bread/",   # K5 빵 상세
    "/locations/",              # K6 매장 목록
    "/locations/new-york/",     # K6 매장 상세(Hof) — 영업시간 · 영업 상태
    "/search/?q=bread",         # K7 검색
    "/search/?q=reykjavik",     # K7 매장 검색
    "/contact-us/",             # K8 문의 폼
    "/gallery/",                # K12 갤러리
    "/about/",                  # K13 일반 페이지
]

API_URLS = [
    "/api/v2/pages/",           # K9
    "/api/v2/images/",          # K9
]

CONTACT_POST = {                # K8
    "subject": "Hello",
    "your_name": "Kim",
    "your_email": "kim@example.com",
    "purpose": "Question",
    "body": "Is the bakery open on Sunday?",
}
