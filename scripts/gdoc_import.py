"""구글 문서에서 Markdown(.md)으로 내려받은 초안을 원고 폴더의 장 파일로 나누어 옮긴다.

사용: python gdoc_import.py <내려받은.md> <원고폴더>
- 구글 문서 「제목 1」 = 장 구분: 프롤로그… / N장 … / 에필로그… / 저자 소개
- 내려받기 때 붙는 표시(제목의 **, 목록 앞 >, \\[ \\])를 걷어 내고 문장은 그대로 둔다
- [실습 프롬프트 1] … [끝], [실무 팁] … [끝], [사례] … [끝] → ::: tip 상자
- 【그림 n: …】 자리 표시는 그대로 둔다(capture_list.py → merge_figures.py)
- 끝에 원문과 글자 대조(한글·영문·숫자만 비교)를 한다. 불일치면 종료 코드 1
"""
import re, sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
src, book = Path(sys.argv[1]), Path(sys.argv[2])
if src.suffix.lower() != ".md":
    sys.exit("구글 문서에서 파일 → 다운로드 → Markdown(.md) 으로 받은 파일을 주세요")
chs = book / "chapters"
if not chs.is_dir():
    sys.exit(f"원고 폴더가 아닙니다(chapters 없음): {book}  먼저 new_book.py 로 만드세요")

text = src.read_text(encoding="utf-8").replace("\\[", "[").replace("\\]", "]")
BOX = re.compile(r"^\[(실습 프롬프트 \d+|실무 팁|사례)\]$")
ITEM = re.compile(r"^(\* |- |\d+\. |\| )")

secs, cur = [], None
for line in text.splitlines():
    line = line.rstrip()
    m = re.match(r"^# \*\*(.+?)\*\*$", line) or re.match(r"^# (.+)$", line)
    if m:
        cur = [m.group(1).strip(), []]
        secs.append(cur)
    elif cur is not None:
        cur[1].append(line)


def body(lines):
    out, inbox = [], False
    for l in lines:
        l = re.sub(r"^> ?", "", l)
        l = re.sub(r"^(#{2,3}) \*\*(.+?)\*\*$", r"\1 \2", l)
        s = l.strip()
        mb = BOX.match(s)
        if mb:
            out += ["", f"::: tip {mb.group(1)}"]
            inbox = True
        elif s == "[끝]":
            out += [":::", ""]
            inbox = False
        elif s == "":
            out.append("")
        elif inbox:
            out.append(s)
        elif ITEM.match(s):
            if out and out[-1] and not ITEM.match(out[-1]):
                out.append("")
            out.append(re.sub(r"^\* ", "- ", s))
        else:
            if out and out[-1] != "":
                out.append("")
            out.append(s)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


done, author = [], False
for title, lines in secs:
    if title.startswith(("프롤로그", "들어가며")):
        f = chs / "00-prologue.md"
    elif title.startswith(("에필로그", "나가며", "맺음말")):
        f = chs / "99-epilogue.md"
    elif title.startswith("저자 소개"):
        (book / "author.md").write_text(body(lines), encoding="utf-8")
        author = True
        continue
    else:
        m = re.match(r"(\d+)장", title)
        if not m:
            sys.exit(f"[오류] 「제목 1」이 「N장 …」으로 시작하지 않습니다: {title}")
        f = chs / f"{int(m.group(1)):02d}.md"
    f.write_text(f"# {title}\n\n" + body(lines), encoding="utf-8")
    done.append(f.name)


def chars(s):
    s = re.sub(r":::( tip [^\n]*)?|\[(실습 프롬프트 \d+|실무 팁|사례|끝)\]", "", s)
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s)


order = [chs / n for n in done]
got = "".join(p.read_text(encoding="utf-8") for p in order)
if author:
    got += "저자 소개" + (book / "author.md").read_text(encoding="utf-8")
ok = chars(text) == chars(got)
print(f"옮긴 장 파일 {len(done)}개: {', '.join(done)} · 저자 소개 {'있음' if author else '없음'}")
print("원문 대조:", "일치 (문장 그대로)" if ok else "불일치 → 장 제목 순서와 [끝] 짝을 확인하세요")
sys.exit(0 if ok else 1)
