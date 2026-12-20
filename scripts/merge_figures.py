"""images/ 의 화면 그림과 초안을 합친다: 【그림 n: …】 → ![그림 n 캡션](images/fig-NN.png)

사용: python merge_figures.py <원고폴더>
- 캡션은 쉼표 앞 「찍을 화면」 부분. 저자가 확인하고 짧게 다듬는다
- 그림 파일이 아직 없으면 자리 표시를 그대로 둔다(나중에 다시 실행)
- 그림 폭이 1200픽셀보다 작으면 알린다(png 머리만 읽음, 따로 설치할 것 없음)
"""
import re, struct, sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)
book = Path(sys.argv[1])
imgs = {p.name: p for p in (book / "images").glob("fig-*.png")}
used, missing, small = set(), [], []


def png_width(p):
    with open(p, "rb") as fh:
        head = fh.read(24)
    return struct.unpack(">I", head[16:20])[0] if head[:8] == b"\x89PNG\r\n\x1a\n" else None


for f in sorted((book / "chapters").glob("*.md")):
    def rep(m):
        n = int(m.group(1))
        cap = m.group(2).split(", ")[0].strip()
        fn = f"fig-{n:02d}.png"
        if fn not in imgs:
            missing.append(fn)
            return m.group(0)
        used.add(fn)
        return f"![그림 {n} {cap}](images/{fn})"
    t = f.read_text(encoding="utf-8")
    t2 = re.sub(r"^【그림 (\d+): ?(.+?)】$", rep, t, flags=re.M)
    if t2 != t:
        f.write_text(t2, encoding="utf-8")
for fn in sorted(used):
    w = png_width(imgs[fn])
    if w and w < 1200:
        small.append(f"{fn}({w}px)")
print(f"합친 그림 {len(used)}장")
print("아직 없는 그림:", ", ".join(missing) or "없음")
already = {re.search(r"fig-\d+\.png", l).group(0) for f in (book / "chapters").glob("*.md") for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("![") and "fig-" in l}
print("본문에 안 쓰인 그림:", ", ".join(sorted(set(imgs) - already)) or "없음")
print("폭 1200px 미만:", ", ".join(small) or "없음")
