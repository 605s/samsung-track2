"""기능 ID · 테스트 ID 검사의 공통 로직 — test_2_ids.py · test_3_ids.py가 쓴다(CLAUDE.md 「이름 규칙」의 ID 규칙).

잡는 것
    1. 형식: 기능 ID F-{DOMAIN}-{NNN}, 테스트 ID T-{DOMAIN}-{NNN}-{TYPE}-{NNN}, 테스트 ID의 도메인 · 번호가 그 행의 기능 ID와 같은가
    2. 중복: 기능 ID · 테스트 ID가 매핑과 테스트 주석에서 한 번씩만 쓰였나
    3. 어긋남: 매핑의 테스트 이름이 테스트 파일에 있고, 그 테스트 위 주석의 ID가 매핑과 같은가 / 주석의 테스트 ID가 매핑에 있나
테스트 칸이 빈 행(아직 테스트를 만들기 전인 기능)은 건너뛴다.
"""

import re
from pathlib import Path

APP = Path(__file__).resolve().parents[2]
MAP = APP / "notes" / "FEATURE_MAP.md"
TEST_DIRS = [APP / "catalog" / "tests", APP / "reservations" / "tests"]

DOMAINS = ("CATALOG", "PRICING", "PICKUP", "COMMON")
TYPES = ("FUNC", "REG", "INT", "PERF")
FEATURE_ID = re.compile(rf"^F-({'|'.join(DOMAINS)})-(\d{{3}})$")
TEST_ID = re.compile(rf"^T-({'|'.join(DOMAINS)})-(\d{{3}})-({'|'.join(TYPES)})-(\d{{3}})$")
TEST_REF = re.compile(r"(T-[A-Z]+-\d+-[A-Z]+-\d+)\s*→\s*(test_\w+)")
ANY_TEST_ID = re.compile(r"\bT-[A-Z]+-\d+-[A-Z]+-\d+\b")
ANY_FEATURE_ID = re.compile(r"\bF-[A-Z]+-\d+\b")


def map_rows():
    """매핑 표의 행: [{"feature": 기능 ID, "tests": [(테스트 ID, 테스트 이름)], "source": 검증 기준 칸}]"""
    rows = []
    for line in MAP.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 5 or not cells[0].startswith("F-"):
            continue
        rows.append({"feature": cells[0], "tests": TEST_REF.findall(cells[3]), "source": cells[4]})
    return rows


def rows_for(problem):
    """그 문제의 행(검증 기준 칸이 「<문제 번호> · 」로 시작)."""
    return [row for row in map_rows() if row["source"].startswith(f"{problem} ·")]


def test_comments():
    """{테스트 이름: 그 테스트 바로 위 주석 줄} — 모든 테스트 파일에서."""
    found = {}
    for folder in TEST_DIRS:
        for file in sorted(folder.glob("test_*.py")):
            lines = file.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                match = re.match(r"\s*def (test_\w+)\(", line)
                if match:
                    above = lines[i - 1].strip() if i else ""
                    found.setdefault(match.group(1), []).append(above if above.startswith("#") else "")
    return found


def format_problems(rows):
    out = []
    for row in rows:
        f = FEATURE_ID.match(row["feature"])
        if not f:
            out.append(f"기능 ID 형식이 틀림: {row['feature']}")
            continue
        for tid, _name in row["tests"]:
            t = TEST_ID.match(tid)
            if not t:
                out.append(f"테스트 ID 형식이 틀림: {tid}")
            elif (t.group(1), t.group(2)) != (f.group(1), f.group(2)):
                out.append(f"테스트 ID {tid}의 도메인 · 번호가 기능 {row['feature']}와 다름")
    return out


def duplicate_problems():
    rows = map_rows()
    out = []
    features = [row["feature"] for row in rows]
    out += [f"기능 ID 중복(매핑): {fid}" for fid in sorted({x for x in features if features.count(x) > 1})]
    tids = [tid for row in rows for tid, _ in row["tests"]]
    out += [f"테스트 ID 중복(매핑): {tid}" for tid in sorted({x for x in tids if tids.count(x) > 1})]
    commented = [tid for notes in test_comments().values() for c in notes for tid in ANY_TEST_ID.findall(c)]
    out += [f"테스트 ID 중복(주석): {tid}" for tid in sorted({x for x in commented if commented.count(x) > 1})]
    return out


def mismatch_problems(rows):
    comments = test_comments()
    mapped = {tid for row in map_rows() for tid, _ in row["tests"]}
    out = []
    for row in rows:
        for tid, name in row["tests"]:
            if name not in comments:
                out.append(f"{tid} → {name}: 테스트 파일에 이 테스트가 없음")
                continue
            notes = comments[name]
            ids = {t for c in notes for t in ANY_TEST_ID.findall(c)}
            if ids and tid not in ids:
                out.append(f"{name}: 주석의 테스트 ID {sorted(ids)}가 매핑 {tid}와 다름")
            fids = {f for c in notes for f in ANY_FEATURE_ID.findall(c)}
            if fids and row["feature"] not in fids:
                out.append(f"{name}: 주석의 기능 ID {sorted(fids)}가 매핑 {row['feature']}와 다름")
    domains = {FEATURE_ID.match(r["feature"]).group(1) for r in rows if FEATURE_ID.match(r["feature"])}
    for name, notes in comments.items():
        for c in notes:
            for tid in ANY_TEST_ID.findall(c):
                if tid.split("-")[1] in domains and tid not in mapped:
                    out.append(f"{name}: 주석의 {tid}가 매핑에 없음")
    return out
