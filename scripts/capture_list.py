"""원고의 그림 자리 표시 【그림 n: 찍을 화면, 표시할 곳】 을 모아 캡처 목록표(캡처목록.md)를 만든다.

사용: python capture_list.py <원고폴더>
"""
import re, sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)
book = Path(sys.argv[1])
rows, warn = [], []
for f in sorted((book / "chapters").glob("*.md")):
    for l in f.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^【그림 (\d+): ?(.+?)】$", l.strip())
        if m:
            n, desc = int(m.group(1)), m.group(2)
            what, sep, mark = desc.partition(", ")
            if not sep:
                warn.append(f"그림 {n}: 쉼표가 없어 「표시할 곳」을 나누지 못함 → 「찍을 화면, 표시할 곳」으로 고치면 캡션이 깔끔해짐")
            rows.append((n, f"fig-{n:02d}.png", what, mark or "-", f.name))
nums = [r[0] for r in rows]
if nums != list(range(1, len(nums) + 1)):
    warn.append(f"그림 번호가 1부터 차례대로가 아님: {nums}")
out = ["# 캡처 목록", "", "| 번호 | 파일 이름 | 찍을 화면 | 표시할 곳 | 장 파일 | 상태 |", "|---|---|---|---|---|---|"]
out += [f"| {n} | {fn} | {w} | {mk} | {cf} | 찍기 전 |" for n, fn, w, mk, cf in rows]
out += ["", "- 저장 위치: images/ (파일 이름 그대로)",
        "- 화면 가로 1200픽셀 이상에서 찍고 필요한 부분만 자르기",
        "- 이메일 · 이름 · 프로필 사진 · 대화 목록 가리기 · 누를 곳은 빨간 네모 1개"]
if warn:
    out += ["", "## 확인할 것"] + [f"- {w}" for w in warn]
(book / "캡처목록.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"그림 {len(rows)}장 → {book / '캡처목록.md'}")
for w in warn:
    print("[확인]", w)
