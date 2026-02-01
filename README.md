# 깨진 단어(문구) 수정본

이 저장소는 제공된 홍보물/안내문 이미지에 포함된 문구 중, **띄어쓰기/조사 누락 등으로 어색하거나 “깨져 보이는” 표현**을 읽기 좋은 형태로 정리한 텍스트와, 동일한 수정을 자동 적용하는 간단한 치환 도구를 포함합니다.

## 포함 파일

- `data/2026-02-13_40th_general_meeting_corrected.md`: 이미지 내용 기반 **정리/수정본 텍스트**
- `corrections/ko_word_fixes.json`: “깨진/어색한 문구 → 수정 문구” 치환표
- `scripts/apply_fixes.py`: 치환표를 이용해 텍스트에 자동 적용하는 스크립트

## 사용 방법

아래는 파일을 입력으로 받아 수정본을 출력하는 예시입니다.

```bash
python3 scripts/apply_fixes.py --in input.txt --out output.txt
```

표준입력/표준출력도 지원합니다.

```bash
cat input.txt | python3 scripts/apply_fixes.py > output.txt
```