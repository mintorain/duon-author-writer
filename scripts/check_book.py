#!/usr/bin/env python3
"""1인 저자 원고 점검 (파이썬 기본 기능만 사용).

사용: python check_book.py <원고폴더>
결과: <원고폴더>/점검결과.txt  (화면에는 요약만)
  [오류] 고쳐야 제출할 수 있는 것   [권장] 기준과 다른 것(고치면 좋음)   [정보] 글자 수 등
끝 코드: 오류가 있으면 1, 없으면 0
"""
import json
import re
import sys
from pathlib import Path

PHONE = re.compile(r"(?<!\d)(?:0\d{1,2}[-.\s)]?\d{3,4}[-.\s]?\d{4}|\+82[-\s]?\d{1,2}[-\s]?\d{3,4}[-\s]?\d{4})(?!\d)")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
PHOTO_NAMES = ("author.jpg", "author.jpeg", "author.png")
PRO = ("프롤로그", "들어가며")
EPI = ("에필로그", "나가며", "맺음말")
CH_RE = re.compile(r"^제?(\d+)장\s+\S")
TEMPLATE_BITS = ("(장 제목)", "(절 제목)", "(소제목)", "(본문)", "(직함)", "(이메일 주소)")


def chapter_files(root):
    d = root / "chapters"
    return sorted(p for p in d.glob("*.md")) if d.exists() else []


def check_file(p, root, st, err, warn):
    """장 파일 하나. st = 책 전체 상태(실습 번호·그림 사용·절 번호 모양)."""
    rel = f"chapters/{p.name}"
    lines = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n")
    title, in_box, box_line, box_kind, fence = None, False, 0, "", False
    for no, l in enumerate(lines, 1):
        s = l.strip()
        if s.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if any(b in s for b in TEMPLATE_BITS) or re.fullmatch(r"\([^)]{1,40}\)", s):
            warn.append(f"{rel} 줄 {no}: 틀의 안내 문구가 남아 있습니다: {s[:40]}")
        if re.match(r"^#\s", s):
            if title is not None:
                err.append(f"{rel} 줄 {no}: 장 제목(# )이 두 번 있습니다. 파일 하나에는 장 하나만 씁니다")
            else:
                title = s[2:].strip()
                pre = [x.strip() for x in lines[:no - 1] if x.strip()]
                if pre and not (pre[0].startswith("::: info PART") and pre[-1] == ":::" and len(pre) == 3):
                    err.append(f"{rel}: 장 제목(# ) 앞에는 부(PART) 간지 세 줄만 올 수 있습니다")
        if re.search(r"【그림 \d+", s):
            err.append(f"{rel} 줄 {no}: 아직 그림과 합치지 않은 자리 표시입니다: {s[:30]} → 캡처 후 merge_figures.py 를 실행하세요")
        if re.match(r"^#{4,}\s", s):
            err.append(f"{rel} 줄 {no}: 네 단계 이상 제목(####)은 쓰지 않습니다 → ### 로 바꾸세요")
        if s.startswith("## "):
            t = s[3:].strip()
            st["h2_numbered" if re.match(r"^\d+(\.\d+)*[.)]?\s|^\d+-\d+\s", t) else "h2_plain"].append(f"{rel} 줄 {no}")
        if s.startswith(":::"):
            rest = s[3:].strip()
            if not in_box:
                kind = rest.split(" ")[0] if rest else ""
                if kind not in ("tip", "info"):
                    err.append(f"{rel} 줄 {no}: 상자는 `::: tip 상자 이름` 으로 엽니다(부 간지는 `::: info PART 01`)")
                if kind == "info" and not re.match(r"^info PART \d{2}$", rest):
                    err.append(f"{rel} 줄 {no}: 부 간지는 `::: info PART 01` 형식입니다")
                in_box, box_line, box_kind = True, no, kind
                name = rest[3:].strip() if kind == "tip" else ""
                if kind == "tip" and not name:
                    warn.append(f"{rel} 줄 {no}: 상자 이름이 없습니다")
                if name.startswith("실습"):
                    st["prompt"] += 1
                    m = re.match(r"^실습 프롬프트 (\d+)(\s|$)", name)
                    if not m:
                        warn.append(f"{rel} 줄 {no}: 실습 상자 이름은 「실습 프롬프트 {st['prompt']}」 형식입니다: 「{name[:30]}」")
                    elif int(m.group(1)) != st["prompt"]:
                        warn.append(f"{rel} 줄 {no}: 실습 번호 {m.group(1)} 이 책 전체 차례와 다릅니다(이 자리는 {st['prompt']})")
            elif rest:
                err.append(f"{rel} 줄 {no}: 앞 상자(줄 {box_line})를 닫지 않고 새 상자를 열었습니다")
            else:
                in_box = False
            continue
        if in_box and box_kind == "tip" and s.startswith("|") and not lines[no - 2].strip().startswith("|"):
            warn.append(f"{rel} 줄 {no}: 상자 안에 표가 있습니다. 상자를 닫고 표를 밖에 두세요")
    if in_box:
        err.append(f"{rel} 줄 {box_line}: 상자를 닫는 `:::` 가 없습니다")
    if title is None:
        err.append(f"{rel}: 장 제목(# 첫 줄)이 없습니다")

    i = 0
    while i < len(lines):                                     # 표
        if lines[i].lstrip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            rows = [re.split(r"(?<!\\)\|", l.strip())[1:-1] for l in lines[i:j]]
            n = {len(r) for r in rows}
            if len(n) > 1:
                err.append(f"{rel} 줄 {i + 1}: 표의 행마다 칸 수가 다릅니다({sorted(n)})")
            if j - i < 2 or not re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
                err.append(f"{rel} 줄 {i + 1}: 표 둘째 줄에 구분 행(|---|---|)이 없습니다")
            if max(n) > 5:
                warn.append(f"{rel} 줄 {i + 1}: 표가 {max(n)}칸입니다. 5칸 이하가 읽기 좋습니다")
            prev = next((lines[k].strip() for k in range(i - 1, -1, -1) if lines[k].strip()), "")
            if not prev.startswith("[표]"):
                warn.append(f"{rel} 줄 {i + 1}: 표 위에 「[표] 표 번호 제목」 캡션이 없습니다")
            i = j
        else:
            i += 1

    body = "\n".join(lines)
    for alt, path in IMG.findall(body):
        if not path.startswith("images/"):
            err.append(f"{rel}: 그림 경로는 images/ 폴더 안이어야 합니다: {path}")
        elif not (root / path).exists():
            err.append(f"{rel}: 그림 파일이 없습니다: {path}")
        st["used"].add(path)
        if not alt.strip():
            warn.append(f"{rel}: 그림 캡션이 비어 있습니다: {path}")
    for m in PHONE.finditer(body):
        err.append(f"{rel}: 전화번호로 보이는 글자가 있습니다 「{m.group(0)}」. 개인정보라 넣지 않습니다")
    st["chars"] += len(re.sub(r"\s", "", re.sub(r"^#+\s.*$", "", body, flags=re.M)))
    return title or ""


def check(root):
    err, warn, info = [], [], []
    meta_p = root / "원고정보.json"
    if not meta_p.exists():
        return ["원고정보.json 이 없습니다. new_book.py 로 만들거나 직접 작성하세요"], [], []
    meta = json.loads(meta_p.read_text(encoding="utf-8-sig"))
    for k in ("book", "author"):
        if not str(meta.get(k, "")).strip():
            err.append(f"원고정보.json 에 {k} 값이 없습니다")
    files = chapter_files(root)
    if not files:
        return err + ["chapters/ 폴더에 장 파일(.md)이 없습니다"], warn, info

    st = {"prompt": 0, "used": set(), "h2_numbered": [], "h2_plain": [], "chars": 0}
    titles = [check_file(p, root, st, err, warn) for p in files]

    # 책 구성: 프롤로그 → N장 … → 에필로그
    if not titles[0].startswith(PRO):
        warn.append(f"첫 파일({files[0].name})이 프롤로그가 아닙니다: 「{titles[0][:30]}」")
    if not titles[-1].startswith(EPI):
        warn.append(f"마지막 파일({files[-1].name})이 에필로그가 아닙니다: 「{titles[-1][:30]}」")
    s0 = 1 if titles[0].startswith(PRO) else 0
    s1 = len(titles) - 1 if titles[-1].startswith(EPI) else len(titles)
    expect = 1
    for p, t in zip(files[s0:s1], titles[s0:s1]):
        m = CH_RE.match(t)
        if not m:
            err.append(f"chapters/{p.name}: 장 제목은 「{expect}장 제목」처럼 번호로 시작해야 장 표지가 붙습니다: 「{t[:30]}」")
        elif int(m.group(1)) != expect:
            warn.append(f"chapters/{p.name}: 장 번호 {m.group(1)}장이 차례와 다릅니다(이 자리는 {expect}장)")
        expect += 1
    if st["h2_numbered"] and st["h2_plain"]:
        warn.append(f"절 제목에 번호가 있는 곳({len(st['h2_numbered'])}곳)과 없는 곳({len(st['h2_plain'])}곳)이 섞여 있습니다. "
                    f"한 가지로 맞추면 좋습니다(예: {st['h2_plain'][0]})")

    if (root / "images").exists():
        for f in sorted((root / "images").iterdir()):
            if f.is_file() and f"images/{f.name}" not in st["used"]:
                warn.append(f"본문에서 쓰지 않는 그림 파일: images/{f.name}")

    ap_ = root / "author.md"
    if not ap_.exists():
        err.append("author.md(저자 소개)가 없습니다")
    else:
        au = ap_.read_text(encoding="utf-8-sig")
        paras = [p.strip() for p in re.split(r"\n\s*\n", au.strip()) if p.strip()]
        name = paras[0].strip("*").strip() if paras else ""
        if not paras or not paras[0].startswith("**"):
            err.append("author.md 첫 문단은 굵은 이름(**이름**)이어야 합니다")
        elif name != str(meta.get("author", "")).strip():
            err.append(f"author.md 이름 「{name}」이 원고정보.json 저자 「{meta.get('author')}」와 다릅니다")
        n = len(re.sub(r"\s", "", au))
        info.append(f"저자 소개 {n}자")
        if n > 900:
            warn.append(f"저자 소개가 {n}자입니다. 한 면에 들어가도록 600자 안팎으로 줄이면 좋습니다")
        if any(b in au for b in TEMPLATE_BITS) or "(약력 문단" in au:
            warn.append("author.md 에 틀의 안내 문구가 남아 있습니다")
        for m in PHONE.finditer(au):
            err.append(f"author.md: 전화번호로 보이는 글자가 있습니다 「{m.group(0)}」. 개인정보라 넣지 않습니다")
    if not any((root / n).exists() for n in PHOTO_NAMES):
        warn.append("저자 사진(author.jpg 또는 author.png)이 없습니다")

    info.append(f"장 파일 {len(files)}개(본문 장 {s1 - s0}개) · 본문 {st['chars']}자(공백 제외) · "
                f"실습 상자 {st['prompt']}개 · 그림 {len(st['used'])}개")
    return err, warn, info


def main():
    if len(sys.argv) != 2:
        sys.exit("사용: python check_book.py <원고폴더>")
    root = Path(sys.argv[1])
    err, warn, info = check(root)
    out = ["1인 저자 원고 점검 결과", ""]
    out += [f"[오류] {e}" for e in err] + [f"[권장] {w}" for w in warn] + [f"[정보] {i}" for i in info]
    out += ["", "판정: " + ("오류를 고친 뒤 다시 점검하세요" if err else "제출할 수 있습니다" +
                            (" (권장 항목도 확인해 주세요)" if warn else ""))]
    if root.exists():
        (root / "점검결과.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"오류 {len(err)} · 권장 {len(warn)} → {root / '점검결과.txt'}")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
