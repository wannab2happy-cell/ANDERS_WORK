# 📧 ANDERS_AI_MailBot - 메일 챗봇 MVP

LLM 기반의 번역, 요약, 문맥 기억 기능을 갖춘 실전 메일 업무 챗봇

## 🎯 주요 기능

- **자동 번역**: 영문 메일을 한글로 자동 번역
- **스마트 요약**: 한글 메일을 BTL 업무 관점에서 핵심 3가지로 요약
- **문맥 기억**: 대화 세션을 유지하여 이전 내용을 기억
- **답장 초안 생성**: 문맥을 고려한 전문적인 답장 초안 작성

## 📁 프로젝트 구조

```
anders_Work/
├── app/
│   ├── __init__.py          # 패키지 초기화
│   ├── main.py              # FastAPI 애플리케이션 및 엔드포인트
│   ├── database.py          # SQLAlchemy ORM 모델 및 DB 설정
│   ├── models.py            # Pydantic 데이터 모델
│   ├── crud.py              # 데이터베이스 CRUD 로직
│   ├── gemini_service.py    # Gemini LLM 서비스
│   └── mail_service.py      # IMAP/SMTP 메일 서비스
├── requirements.txt         # 필수 라이브러리
├── .env                     # 환경 변수 (API 키, 메일 설정)
└── anders_work.db          # SQLite 데이터베이스 (자동 생성)
```

## 🛠️ 설치 및 설정

### 1. 라이브러리 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env` 파일을 열고 실제 값으로 수정하세요:

```env
# Gemini API Key (필수)
GEMINI_API_KEY="your_actual_gemini_api_key"

# 메일 계정 정보
MAIL_ADDRESS="your_email@company.com"
MAIL_PASSWORD="your_app_password"

# IMAP 설정
IMAP_SERVER="imap.company.com"
IMAP_PORT=993

# SMTP 설정
SMTP_SERVER="smtp.company.com"
SMTP_PORT=465
```

## 🚀 실행 방법

### 서버 시작

```bash
cd anders_Work
uvicorn app.main:app --reload
```

서버가 시작되면 다음 주소에서 접근 가능합니다:
- API: http://localhost:8000
- API 문서 (Swagger): http://localhost:8000/docs
- API 문서 (ReDoc): http://localhost:8000/redoc

## 📡 API 사용법

### 1단계: 메일 처리 시작 (번역/요약)

**엔드포인트**: `POST /mail/simulate/1-start`

**요청 예시**:
```json
{
  "mail_id": "mail_001",
  "sender": "client@example.com",
  "subject": "Project Update",
  "original_content": "Dear Team, I hope this email finds you well. I wanted to provide an update on our current project status..."
}
```

**응답 예시**:
```json
{
  "processed_text": "팀 여러분께, 이 이메일이 잘 전달되길 바랍니다. 현재 프로젝트 상태에 대한 업데이트를 제공하고자 합니다...",
  "context_saved": true
}
```

### 2단계: 답장 초안 생성

**엔드포인트**: `POST /mail/simulate/2-reply-draft`

**요청 예시**:
```json
{
  "mail_id": "mail_001",
  "prompt": "프로젝트 진행 상황을 긍정적으로 답변하고, 다음 주 미팅을 제안해주세요"
}
```

**응답 예시**:
```json
{
  "processed_text": "안녕하세요,\n\n프로젝트 업데이트를 주셔서 감사합니다. 현재 진행 상황이 매우 긍정적이며...",
  "context_saved": true
}
```

## 🔑 핵심 기능 설명

### 1. 자동 언어 감지 및 처리
- 영문 메일 → 한글 번역
- 한글 메일 → 핵심 요약 (3가지 포인트)

### 2. 대화 세션 관리
- 각 `mail_id`별로 독립적인 채팅 세션 유지
- 이전 대화 내용을 완벽하게 기억
- 문맥을 고려한 답장 생성

### 3. 데이터베이스 저장
- 모든 메일 처리 내역 저장
- 원문, 번역/요약, 답장 초안 모두 보관
- 대화 컨텍스트 추적 가능

## 📊 개발 진행 상황

| 번호 | 파일/모듈 | 내용 | 상태 |
|------|-----------|------|------|
| 1.1.1 | 프로젝트 구조 | 폴더 및 파일 생성 | ✅ 완료 |
| 1.1.2 | requirements.txt | 필수 라이브러리 설치 | ✅ 완료 |
| 1.1.3 | .env | 환경 변수 정의 | ✅ 완료 |
| 1.2.1 | app/models.py | Pydantic 데이터 모델 정의 | ✅ 완료 |
| 1.2.2 | app/database.py | SQLAlchemy ORM 및 DB 초기화 | ✅ 완료 |
| 1.3.1 | app/gemini_service.py | LLM 서비스 및 대화 기억 로직 | ✅ 완료 |
| 1.3.2 | app/mail_service.py | IMAP/SMTP 통신 클래스 구조 | ✅ 완료 |
| 1.4.1 | app/crud.py | DB CRUD (기록/컨텍스트 관리) | ✅ 완료 |
| 1.4.2 | app/main.py | FastAPI 엔드포인트 및 워크플로우 연결 | ✅ 완료 |

## 🧪 테스트 방법

1. **서버 시작 확인**
   ```bash
   uvicorn app.main:app --reload
   ```

2. **Swagger UI에서 테스트**
   - http://localhost:8000/docs 접속
   - `/mail/simulate/1-start` 엔드포인트 테스트
   - `/mail/simulate/2-reply-draft` 엔드포인트 테스트

3. **curl로 테스트**
   ```bash
   # 1단계: 메일 처리
   curl -X POST "http://localhost:8000/mail/simulate/1-start" \
     -H "Content-Type: application/json" \
     -d '{
       "mail_id": "test_001",
       "sender": "test@example.com",
       "subject": "Test",
       "original_content": "Hello, this is a test email."
     }'

   # 2단계: 답장 초안
   curl -X POST "http://localhost:8000/mail/simulate/2-reply-draft?mail_id=test_001&prompt=간단히 감사 인사를 전해주세요"
   ```

## 🔮 향후 개선 사항

- [ ] 실제 IMAP/SMTP 메일 연동
- [ ] 웹 UI 대시보드 추가
- [ ] 다국어 번역 지원 확장
- [ ] 메일 템플릿 관리 기능
- [ ] 사용자 인증 및 권한 관리
- [ ] 메일 발송 기능 통합

## 📝 라이선스

Internal Use Only - Anders BTL Team

## 👥 개발자

Anders BTL Team - AI Mail Assistant Project
