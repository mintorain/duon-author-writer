#!/usr/bin/env python3
"""제출 묶음(zip) 만들기 (파이썬 기본 기능만 사용).

사용: python make_submission.py <원고폴더>
  1. check_book.py 와 같은 점검을 돌린다. [오류]가 있으면 묶음을 만들지 않는다.
  2. <원고폴더>/제출/제출_<저자>_<날짜시각>.zip 을 만든다.
     담는 것: 원고정보.json, chapters/*.md, author.md, 저자 사진, images/ 의 그림, 점검결과.txt
이 zip 을 출판사 편집팀에 보낸다. 수정본도 같은 방법으로 다시 만들어 보낸다.
"""
import json
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_book import PHOTO_NAMES, chapter_files, check, main as check_main  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("사용: python make_submission.py <원고폴더>")
root = Path(sys.argv[1])
try:
    check_main()
except SystemExit as e:
    if e.code:
        sys.exit("오류가 있어 제출 묶음을 만들지 않았습니다. 점검결과.txt 를 확인하세요")

meta = json.loads((root / "원고정보.json").read_text(encoding="utf-8-sig"))
_, warn, _ = check(root)
files = ["원고정보.json", "author.md", "점검결과.txt"]
files += [f"chapters/{p.name}" for p in chapter_files(root)]
files += [n for n in PHOTO_NAMES if (root / n).exists()][:1]
if (root / "images").exists():
    files += [f"images/{f.name}" for f in sorted((root / "images").iterdir()) if f.is_file()]

out_dir = root / "제출"
out_dir.mkdir(exist_ok=True)
out = out_dir / f"제출_{meta['author']}_{time.strftime('%Y%m%d-%H%M')}.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(root / f, f)
print(f"OK 제출 묶음: {out.resolve()}")
print(f"담은 파일 {len(files)}개 · 권장 항목 {len(warn)}건" + (" (점검결과.txt 참고)" if warn else ""))
