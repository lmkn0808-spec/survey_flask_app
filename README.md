# Flask 설문 웹앱

독립형 설문 사이트 + 관리자 페이지 + SQLite DB 저장 기능이 포함된 예시 프로젝트입니다.

## 기능
- 설문 응답 페이지
- 응답 SQLite 저장
- 관리자 로그인
- 결과 요약 대시보드
- 전체 응답 테이블
- CSV 다운로드

## 기본 관리자 계정
- 아이디: `admin`
- 비밀번호: `1234`

`app.py`에서 반드시 변경해서 사용하세요.

## 실행 방법

### 1) 가상환경 생성(선택)
```bash
python -m venv venv
```

### 2) 가상환경 실행
Windows:
```bash
venv\Scripts\activate
```

macOS / Linux:
```bash
source venv/bin/activate
```

### 3) Flask 설치
```bash
pip install flask
```

### 4) 실행
```bash
python app.py
```

브라우저에서 아래 주소로 접속:
- 설문 페이지: `http://127.0.0.1:5000/`
- 관리자 페이지: `http://127.0.0.1:5000/admin/login`

## 배포
이 프로젝트는 Render, Railway, PythonAnywhere, VPS 등에 바로 올릴 수 있습니다.

## 문항 수정
`app.py`의 `SURVEY` 딕셔너리에서 문항을 바꾸면 됩니다.
