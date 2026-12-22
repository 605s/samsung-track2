# 지킬 기능 체크리스트

한 줄 = 기능 하나 = 「유저가 하는 일 → 보이는 결과」. 줄 끝의 값은 2022년 원본(legacy-start · `.venv`)을 서버로 띄워 화면에서 직접 확인한 값이다. 이 목록이 4부에서 기능 중심 테스트가 된다.

## 요청의 여덟 줄

- K1 메뉴: 어느 화면에서든 위 메뉴로 이동한다 → 메뉴 글자 순서 Breads · Locations · Blog · Gallery · Contact Us · About, 사이트 이름 The Wagtail Bakery를 누르면 홈
- K2 좁은 화면 메뉴: 창을 좁히면 ☰ 단추(aria-label 「Mobile menu」)가 보이고, 누르면 같은 메뉴가 펼쳐진다
- K3 블로그 목록: /blog/ → 글 6개가 날짜 최신순 — The Great Icelandic Baking Show(March 21, 2019) · Desserts with Benefits · Bread and Circuses · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Tracking Wild Yeast(Jan. 12, 2019), 글마다 날짜와 지은이
- K4 블로그 태그: /blog/ 의 태그 단추 8개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast) 중 yeast를 누르면 /blog/tags/yeast/ → 「Viewing all blog posts by yeast」와 그 태그의 글 3개만(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda — 원본 순서 그대로)
- K5 빵: /breads/ → 빵 카드마다 Origin과 Type이 보인다(예: Anadama — United States (New England) · Yeast bread, Bhakri — India · Pakistan · Unleavened Flatbread), 이름을 누르면 상세(/breads/anadama-bread/)에도 같은 원산지와 종류
- K6 매장: /locations/ → 매장 6곳(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)과 주소, 매장 상세(예: Hof = /locations/new-york/)에 요일별 영업시간(MON 8 a.m. - 6 p.m. … SAT · SUN Closed)과 지금 시각에 따른 영업 상태 문구(「Sorry, this location is currently closed」 등)
- K7 검색: /search/?q=bread → 「You searched for “bread”」와 맞는 빵 · 글(Bread · Bagel · Black bread · Blog post: Bread and Circuses 등). 매장 이름(q=reykjavik)으로 찾으면 그 매장이 나온다
- K8 문의: /contact-us/ 에서 Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body를 채워 보내면 → 「Thanks!」 「We've received your message and will get back to you shortly.」, 보낸 문의 1건이 저장된다
- K9 외부 연동 API: /api/v2/pages/ → total_count 30(live 페이지), 항목마다 id · meta(type · detail_url · html_url · slug · first_published_at · locale) · title, /api/v2/images/ 도 응답한다
- K10 데이터: DB의 페이지 31개(홈 포함 live 31) · 이미지 37개가 그대로다

## 둘러보며 더한 줄

- K11 홈: / → 제목 「Welcome to the Wagtail Bakery!」, 소개 문장, 「Learn more about Wagtail」 단추, 빵 소개 블록(Anadama · Anpan · Appam · Arepa)
- K12 갤러리: /gallery/ → 이미지 제목(Breads 1 … Sandwich Bread)이 원본 순서대로 보인다
- K13 일반 페이지와 빵 경로: /about/ 본문(「Welcome to the Wagtail Demo Site!」)과 위치 표시(Home › About)가 보인다
- K14 빵 목록 페이지 나누기: /breads/ 아래 previous · 1 (current) · next 단추가 보인다
- K15 없는 주소: 없는 주소를 열면 404 화면이 뜬다
