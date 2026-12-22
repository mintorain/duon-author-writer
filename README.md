# 두온교육 1인 저자 원고 작성 스킬 (duon-author-writer)

> **© 2026 두온교육(주). All rights reserved.**
> **수정·변경 금지, 상업적 이용 금지.** 오픈소스가 아닙니다. 자세한 조건은 [저작권 및 이용 조건](#저작권-및-이용-조건)을 확인하세요.

두온교육 출판사에서 **혼자 책을 쓰는 저자**를 위한 AI 스킬입니다.
책 원고(프롤로그, 장별 본문, 에필로그, 저자 소개)를 출판사 형식에 맞춰 쓰고, 스스로 점검한 뒤, 출판사에 보낼 제출 파일(zip)을 만들어 줍니다.
표지, 판권, 책 디자인과 PDF 만들기는 출판사 편집팀이 합니다.

같은 스킬을 **Claude Code, 챗GPT(코덱스), 제미나이(Gemini CLI)** 에서 쓸 수 있습니다.
여러 저자가 장을 나눠 쓰는 공저 책이면 [duon-coauthor-writer](https://github.com/mintorain/duon-coauthor-writer) 를 씁니다.

## 1. 준비물

- 위 AI 도구 가운데 하나
- 파이썬 3.9 이상 (점검·제출 파일 만들기에 씁니다. 추가 설치할 것은 없습니다)

## 2. 설치

쓰는 AI 에 맞춰 아래 명령 하나를 터미널에서 실행합니다.

| AI | 설치 명령 |
|---|---|
| Claude Code · 클로드 데스크탑(Code 탭) | `git clone https://github.com/mintorain/duon-author-writer ~/.claude/skills/duon-author-writer` |
| 챗GPT(코덱스) | `git clone https://github.com/mintorain/duon-author-writer ~/.agents/skills/duon-author-writer` |
| 제미나이(Gemini CLI) | `gemini skills install https://github.com/mintorain/duon-author-writer` |

- 코덱스는 설치 뒤 다시 시작하고, `$duon-author-writer` 로 부르거나 평소 말로 요청합니다.
- 제미나이는 설치 뒤 대화창에서 `/skills reload` 를 입력합니다.
- 깃(git)이 없으면 이 페이지의 **Code → Download ZIP** 으로 받아, 압축을 푼 폴더 이름을 `duon-author-writer` 로 바꾸고 위 표의 위치에 둡니다.
- 새 버전으로 바꿀 때는 설치한 폴더에서 `git pull` 을 실행합니다.

## 3. 사용법

원고를 쓸 폴더에서 AI 를 열고 평소 말로 요청합니다.

| 하고 싶은 일 | 이렇게 말합니다 |
|---|---|
| 시작하기 | 「책 원고 쓰기 시작할게. 제목은 ○○, 5장으로 쓸 거야」 |
| 이미 쓴 원고 옮기기 | 「한글 파일로 써 둔 원고를 장별로 나눠서 출판 형식으로 옮겨줘」 |
| 형식 맞추기 | 「내 책 원고 형식 맞춰줘」 |
| 점검 | 「책 원고 점검해줘」 |
| 제출 파일 만들기 | 「책 원고 제출 파일 만들어줘」 |
| 수정본 보내기 | 「수정 원고 다시 보낼게, 제출 파일 만들어줘」 |

AI 는 아래 순서로 도와줍니다.

1. **원고 폴더 만들기**: `원고정보.json`, `chapters/`(프롤로그·장·에필로그 틀), `author.md`(저자 소개 틀), `images/`(그림 폴더)
2. **쓰기·형식 맞추기**: 장 제목, 부 간지, 실습 프롬프트 상자, 표·그림 캡션
3. **점검**: `점검결과.txt` 에 [오류]·[권장] 항목을 적어 줍니다. [오류]가 없어야 제출할 수 있습니다
4. **제출 파일 만들기**: `제출/제출_<이름>_<날짜시각>.zip`

만든 zip 파일을 출판사 편집팀에 이메일이나 메신저로 보내면 됩니다. 표지에 바라는 분위기나 뒷표지 소개 문구가 있으면 함께 알려 주세요.

## 4. 원고 형식 한눈에 보기

```
chapters/00-prologue.md     # 프롤로그 처음 책을 쓰는 당신에게
chapters/01.md              # 1장 왜 지금 기록인가
chapters/02.md              # 2장 기록을 책으로 묶기
chapters/99-epilogue.md     # 에필로그
```

장 파일 안은 이렇게 씁니다.

```
# 1장 왜 지금 기록인가                  ← 장 제목(번호로 시작, 파일마다 한 번)

## 기록이 쌓이면 생기는 일               ← 절

### 하루 10분 기록법                     ← 소제목

::: tip 실습 프롬프트 1                  ← 번호는 책 전체에서 차례로
아래 메모를 읽고 오늘 할 일 세 가지를 골라 줘.
:::

[표] 표 1 기록 도구 비교
| 도구 | 장점 |
|---|---|
| 도구 가 | 빠름 |

![그림 1 기록 흐름](images/fig-01.png)
```

자세한 기준(부로 장 묶기, 저자 소개 쓰는 법 등)은 [references/writing-guide.md](references/writing-guide.md) 에 있습니다.

## 5. 꼭 지킬 것

- 저자 소개에 **전화번호를 넣지 않습니다.** 이메일·홈페이지는 넣어도 됩니다.
- 화면 갈무리에 다른 사람의 이름·연락처가 보이면 가립니다.
- 편집팀은 원고 문장을 직접 고치지 않습니다. 고칠 곳은 목록으로 보내 드리고, 저자가 승인한 것만 고칩니다.

## 6. 폴더 구성

| 경로 | 내용 |
|---|---|
| `SKILL.md` | AI 가 읽는 스킬 설명 |
| `agents/openai.yaml` | 코덱스 표시 이름과 호출 설정 |
| `references/writing-guide.md` | 1인 저자 원고 작성 기준 |
| `LICENSE` | 저작권 및 이용 조건 전문 |
| `scripts/new_book.py` | 원고 폴더와 틀 만들기 |
| `scripts/gdoc_import.py` | 구글 문서 Markdown 초안을 장 파일로 옮기기 |
| `scripts/capture_list.py` | 그림 자리에서 캡처 목록표 만들기 |
| `scripts/merge_figures.py` | 찍은 그림과 초안 합치기 |
| `scripts/check_book.py` | 원고 점검 |
| `scripts/make_submission.py` | 점검 후 제출 zip 만들기 |

AI 없이 직접 실행할 수도 있습니다.

```bash
python scripts/new_book.py 내책원고 --book "책 제목" --subtitle "부제" --author "이름" --chapters 5
python scripts/check_book.py 내책원고
python scripts/make_submission.py 내책원고
```

## 저작권 및 이용 조건

**© 2026 두온교육(주). All rights reserved.** 이 저장소의 저작권은 두온교육(주)에 있습니다.

| 구분 | 가능 여부 |
|---|---|
| 개인 학습·비상업적 목적으로 원본 그대로 사용 | 가능 |
| 두온교육에 제출할 책 원고 작성·점검·제출 | 가능 |
| 내용 수정·변경, 2차적 저작물 제작 | **불가** |
| 판매, 유료 강의·유료 서비스·영리 업무 등 상업적 이용 | **불가** |
| 저작권 표시 삭제·변경 | **불가** |

이 스킬로 쓴 원고의 권리는 저자에게 있습니다. 금지된 이용이 필요하면 두온교육(주)의 사전 서면 허락을 받아야 합니다. 전문은 [LICENSE](LICENSE)에 있습니다.

문의: 두온교육(주) 070-5089-5960
