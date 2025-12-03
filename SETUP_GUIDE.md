# 📧 실제 메일 연동 설정 가이드

ANDERS_AI_MailBot은 이제 실제 메일 서버(Gmail, Outlook 등)와 연동하여 메일을 자동으로 가져오고 분석할 수 있습니다.

## 1. 환경 변수 설정 (.env)

`.env` 파일을 열고 다음 정보를 실제 값으로 수정하세요.

### Gmail 설정 예시
Gmail을 사용하려면 **앱 비밀번호**를 생성해야 합니다. (일반 비밀번호 사용 불가)
1. 구글 계정 관리 > 보안 > 2단계 인증 켜기
2. 앱 비밀번호 검색 > 앱 이름 입력(예: MailBot) > 생성된 16자리 비밀번호 복사

```env
# 메일 계정 정보
MAIL_ADDRESS="your_email@gmail.com"
MAIL_PASSWORD="xxxx xxxx xxxx xxxx"  # 생성된 16자리 앱 비밀번호 (공백 포함 가능)

# Gmail IMAP 설정 (수신)
IMAP_SERVER="imap.gmail.com"
IMAP_PORT=993

# Gmail SMTP 설정 (발신)
SMTP_SERVER="smtp.gmail.com"
SMTP_PORT=465
```

### Outlook / Office 365 설정 예시
```env
# 메일 계정 정보
MAIL_ADDRESS="your_email@outlook.com"
MAIL_PASSWORD="your_password"

# Outlook IMAP 설정
IMAP_SERVER="outlook.office365.com"
IMAP_PORT=993

# Outlook SMTP 설정
SMTP_SERVER="smtp.office365.com"
SMTP_PORT=587
```

### Naver 메일 설정 예시
네이버 메일 설정 > POP3/IMAP 설정 > IMAP/SMTP 사용함으로 설정해야 합니다.
```env
# 메일 계정 정보
MAIL_ADDRESS="your_id@naver.com"
MAIL_PASSWORD="your_password"

# Naver IMAP 설정
IMAP_SERVER="imap.naver.com"
IMAP_PORT=993

# Naver SMTP 설정
SMTP_SERVER="smtp.naver.com"
SMTP_PORT=465
```

## 2. 메일 동기화 실행

설정이 완료되면 다음 API를 호출하여 메일을 가져오고 AI 분석을 실행합니다.

**엔드포인트**: `POST /mail/sync`

**테스트 명령 (Windows PowerShell)**:
```powershell
curl.exe -X POST "http://localhost:8000/mail/sync"
```

**기능 동작**:
1. 설정된 메일함(INBOX)에서 **읽지 않은(UNSEEN)** 메일을 가져옵니다. (최대 5개)
2. 각 메일을 데이터베이스에 저장합니다.
3. 영문 메일은 **한글로 번역**, 한글 메일은 **핵심 요약**을 수행합니다.
4. 처리된 결과(번역문/요약문)를 반환합니다.

## 3. 주의사항

- **보안**: `.env` 파일에 저장된 비밀번호가 노출되지 않도록 주의하세요.
- **방화벽**: 회사 네트워크에서는 IMAP/SMTP 포트(993, 465/587)가 차단될 수 있습니다.
- **오류 발생 시**: 로그를 확인하여 "IMAP 연결 실패" 또는 "인증 실패" 메시지가 있는지 확인하세요.
