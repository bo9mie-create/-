# 이미지 재생성

`image_config.json`을 수정한 뒤 스크립트를 다시 실행하면 `assets/generated.png`가 재생성됩니다.

## 준비

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 재생성

```bash
python scripts/regenerate_image.py --config image_config.json
```