# 이미지 상단 제목(총회 안내) 텍스트 교체

템플릿 이미지의 상단 제목 **“총회 안내”**를 **“월곶신협 총회안내”**로 바꿔서 새 이미지를 생성하는 스크립트입니다.

## 준비

### 옵션 A) 가장 간단하게(권장)

```bash
python3 -m pip install -r requirements.txt
```

### 옵션 B) 가상환경(venv) 사용

Ubuntu에서 `venv`가 없으면 아래 패키지를 먼저 설치해야 합니다.

```bash
sudo apt update
sudo apt install -y python3-venv
```

그 다음:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 사용법

원본 이미지를 `input.png`로 두고 실행:

```bash
python3 tools/replace_title.py --in input.png --out output.png --text "월곶신협 총회안내"
```

## 참고

- 한국어 폰트는 시스템에 설치된 폰트를 자동으로 찾습니다(예: Noto, Nanum 계열).  
  만약 글자가 깨지면, 리눅스에 한국어 폰트를 설치한 뒤 다시 실행해 주세요.