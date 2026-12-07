---
name: media-note
description: >-
  영상·팟캐스트 1편으로 짧은 요약 노트(media-v1)를 만든다. 보지 않고도 무슨 말을 하는지 알 수 있게
  두세 문장 요약, 중심 키워드, 시각 링크가 달린 목차 표, 핵심 내용을 700단어 안에 담는다. 주로 YouTube.
  TRIGGERS: 영상 요약, 영상 정리, 유튜브 정리, 이 영상 정리해줘, 강연 요약, 팟캐스트 정리, youtube 요약,
  video note, media note, 타임스탬프 목차. 논문 노트는 paper-driller, 책 노트는 book-note.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
---

# Media Note (media-v1)

## Runtime binding

`SKILL_ROOT` is the directory containing this `SKILL.md` (resolve symlinks). Scripts need only `python3` and
either `uvx` (preferred, always runs the latest yt-dlp) or `yt-dlp` on `PATH`. Media without captions is
transcribed with mlx-whisper through `uvx` (Apple Silicon only; first run downloads a ~1.6 GB model).

## 무엇을 만드나

영상을 **보지 않고도** 무슨 말을 하는지 5분 안에 파악하는 노트다. 어느 시각에 무슨 이야기가 나오는지 목차 표로 보여 주고,
시각을 누르면 그 장면으로 간다. 대본을 옮겨 적지 않는다. 길이 한도(단어 수와 항목 수, 합계 700단어)가 있다.
노트 형식의 정본은 `references/note-spec.md`, 검사의 정본은 `scripts/media_note.py`다. 이 둘과 다르게 쓰지 않는다.

독자는 노트 주인 한 사람이고 영상을 아직 안 봤다. 한국어로 쓴다. 전문 용어와 고유명사는 원어 그대로 두고,
처음 나오는 낯선 용어만 괄호로 짧게 풀어 준다. 절과 문단의 첫 문장은 "무엇에 관한 이야기인가"를 먼저 말하고,
사례와 숫자는 그 뒤에 둔다. 작성자 머릿속의 맥락을 독자가 안다고 가정하지 않는다.

## 호출

```text
/media-note <URL>
```

묻지 않고 바로 진행한다. 저장 위치와 그 폴더의 규칙(파일 이름, `linked-bases`, 색인 갱신)은 이 스킬이 정하지 않는다.
사용자가 준 경로나 작업 중인 보관함의 규칙 문서를 따른다. 둘 다 없을 때만 저장할 곳을 묻는다.

## 순서

1. **자막 수집.**
   ```bash
   python3 "<SKILL_ROOT>/scripts/fetch_transcript.py" "<URL>" --out "$(mktemp -d)"
   ```
   `<SKILL_ROOT>`는 실제 경로로 바꿔 쓴다. 스크립트가 마지막 줄(`출력: …`)에 폴더를 알려 준다. 그 폴더(아래 `OUT`)에
   `meta.json`(제목·채널·게시일·길이·챕터·설명란·대본 종류)과 `transcript.md`(시각이 붙은 대본)가 생긴다. 이후 단계에서는 이 경로를 그대로 쓴다.
   - 자막이 없는 영상·팟캐스트는 스크립트가 음성을 받아 Whisper로 받아쓴다(한 시간 분량에 몇 분). 이때 `meta.json`의 대본 종류는 `whisper`다.
   - 호출한 쪽이 이미 받아 둔 폴더(`meta.json`, `transcript.md`)를 주면 다시 받지 않고 그것을 쓴다.
   - `대본이 비는 구간:` 줄이 나오면(`meta.json`의 `transcript.gaps`) 그 구간에는 대본이 없다. 받아쓰기(`whisper`)라면 받아쓰기가 실패한 구간이니
     `source-coverage: partial`로 적고 `## 주의`에 구간을 밝힌다. 자막이라면 말이 없는 구간일 수 있으니 `## 주의`에 구간만 적는다.
   - exit 2(대본 없음)면 **멈추고 알린다.** 제목과 설명란만으로 내용을 지어내지 않는다.
   - exit 1(영상 정보 실패)이면 오류 줄을 그대로 전하고 멈춘다.
2. **중복 확인.** 노트를 저장할 보관함의 노트 폴더 전체에서 `URL:` 줄에 같은 영상(`meta.json`의 `id`)이 있는 노트를 찾는다.
   예: `grep -rlE '^URL:.*<id>' <노트 폴더>`. 저장할 폴더가 아직 없으면 만든다. 있으면 새로 만들지 않고 그 노트를 갱신한다. 갱신 전에 원본을 임시 파일로 복사해 두고
   (검사의 `--previous`), `## 내 메모` 절과 사람 소유 키(`Verified`, `Reading-Status`, `publish`)는 글자 하나 바꾸지 않는다.
3. **대본을 끝까지 읽는다.** `transcript.md` 전체를 읽는다. 문단 하나가 한 줄이므로 길면 줄 범위로 나눠 읽는다. 앞부분만 읽고 뒤를 추측하지 않는다.
   다 읽지 못했으면 `source-coverage: partial`로 적고 `## 주의`에 어디까지 읽었는지 밝힌다.
4. **작성.** `references/note-spec.md`를 열고 그대로 쓴다. 절 순서는 한눈에 → 목차 → 핵심 내용 → 언급된 자료 → 주의 → Wiki 연결 → 내 메모.
   - 목차는 `meta.json`의 `chapters`가 있으면 그것을 뼈대로 삼는다(15행을 넘으면 이웃한 챕터를 합친다). 없으면 대본에서 주제가 바뀌는 지점으로 나눈다.
   - 모든 시각은 대본의 문단 앞 `[mm:ss]`나 챕터의 시작 시각에서 가져온다. 어림하지 않는다.
   - 시각 링크는 `meta.json`의 `time_url`에서 `{sec}`를 초로 바꿔 만든다. 예: `[19:18](…&t=1158s)`. `time_url`이 `null`이면 `[19:18]`만 쓴다.
5. **검사.** 저장 직후 `count`부터 돌려 절별 단어 수와 항목 수를 한도 안으로 맞춘다(어림하지 말고 `count`로 잰다. 몇 번을 돌려도 된다).
   그다음 `check`를 돌린다. 실패하면 고치고 다시 돌린다(`check`는 최대 3회, 그래도 실패하면 보고하고 멈춘다).
   ```bash
   python3 "<SKILL_ROOT>/scripts/media_note.py" count "$NOTE"     # 절별 단어 수·항목 수와 한도
   python3 "<SKILL_ROOT>/scripts/media_note.py" check "$NOTE" [--previous "$OLD"]
   ```
   `RESULT: PASS`가 나와야 완료다.
6. **보고.** 노트 경로, 대본 종류(`manual`/`auto`/`whisper`와 언어), 검사 결과, 확인하지 못한 것을 짧게 알린다.
   보관함에 색인·배선 절차가 있으면 그 절차로 넘긴다.

## 공통 규칙

- 대본에 없는 내용·숫자·인용·자료를 만들지 않는다. 그 화자나 주제에 대해 원래 알던 지식으로 빈칸을 채우지 않는다.
- 기본은 화자의 주장이다. 작성자가 추론·평가한 문장에만 `[해석]`을 붙인다.
- 화자가 여럿이면 누가 한 말인지 구분한다. 대본에서 화자를 가릴 수 없으면 가릴 수 없다고 `## 주의`에 적는다.
- 직접 인용은 대본 문장 그대로, 원어로, 시각과 함께 쓴다. 번역해서 따옴표에 넣지 않는다.
- 자막과 받아쓰기는 고유명사와 숫자를 틀린다(자동 자막·Whisper는 자주, 사람이 올린 자막도 가끔). 설명란·제목과 대조해 바로잡고, 확인 못 한 표기는 처음 나올 때 한 번 `[표기 불확실]`을 붙인다. 문맥으로 바로잡은 이름은 `## 주의`에 대본 표기와 함께 적는다. 바로잡는 근거는 설명란·제목·대본 안의 다른 표기뿐이다. 원래 알던 지식으로 짐작한 표기를 쓸 때는 `[표기 불확실]`을 붙이고, 짐작도 안 되는 이름은 빼도 된다.
- 화면에만 나오는 것(슬라이드, 데모, 그래프)은 대본에 없다. 화자가 말로 설명한 만큼만 쓰고, 본 것처럼 묘사하지 않는다.
- "모두·항상·최초·증명"은 화자가 그렇게 말했을 때만, 화자의 말로 쓴다.

## 하지 않는 것

- 영상 화면 캡처나 슬라이드 이미지 넣기.
- 대본 전문을 노트나 보관함에 저장하기. 대본은 임시 폴더에만 둔다.

## References

- `references/note-spec.md` — 노트 규격(절별 한도, 목차 표, 시각 링크, 메모 칸, frontmatter 16키, 전체 예시)
- `scripts/fetch_transcript.py` — 메타데이터와 자막 수집(자막이 없으면 음성 받아쓰기), 시각이 붙은 대본 생성
- `scripts/media_note.py` — 검사기 (`check`, `count`)
- `scripts/test_media_note.py` — 두 스크립트의 테스트 (`python3 -m unittest scripts/test_media_note.py`)
