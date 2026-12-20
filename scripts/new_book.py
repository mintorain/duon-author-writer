#!/usr/bin/env python3
"""1인 저자 원고 폴더 만들기 (파이썬 기본 기능만 사용).

사용: python new_book.py <원고폴더> --book "책 제목" --subtitle "부제" --author "이름" [--chapters 3]
만드는 것: 원고정보.json, chapters/00-prologue.md, chapters/01.md … (--chapters 개수), chapters/99-epilogue.md,
          author.md, images/
이미 있는 파일은 건드리지 않는다.
"""
import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--book", required=True)
ap.add_argument("--subtitle", default="")
ap.add_argument("--author", required=True)
ap.add_argument("--chapters", type=int, default=3)
a = ap.parse_args()

root = Path(a.folder)
(root / "images").mkdir(parents=True, exist_ok=True)
(root / "chapters").mkdir(exist_ok=True)

files = {
    "원고정보.json": json.dumps({"book": a.book.strip(), "subtitle": a.subtitle.strip(),
                                 "author": a.author.strip()}, ensure_ascii=False, indent=2) + "\n",
    "chapters/00-prologue.md": "# 프롤로그\n\n(이 책을 쓴 까닭과 독자에게 하고 싶은 말)\n",
    "chapters/99-epilogue.md": "# 에필로그\n\n(책을 마치며 전하는 말)\n",
    "author.md": f"**{a.author.strip()}**\n\n(직함)\n\n(약력 문단, 600자 안팎)\n\n**이메일** (이메일 주소)\n",
}
for n in range(1, a.chapters + 1):
    files[f"chapters/{n:02d}.md"] = (f"# {n}장 (장 제목)\n\n## (절 제목)\n\n(본문)\n\n"
                                     f"### (소제목)\n\n(본문)\n")
made = []
for name, body in files.items():
    p = root / name
    if not p.exists():
        p.write_text(body, encoding="utf-8")
        made.append(name)
print(f"OK {root.resolve()}")
print("새로 만든 파일: " + (", ".join(made) if made else "없음(기존 파일 유지)"))
print("다음: chapters/ 의 장 파일과 author.md 를 채우고, 저자 사진을 author.jpg 로, 그림을 images/ 에 둔다")
