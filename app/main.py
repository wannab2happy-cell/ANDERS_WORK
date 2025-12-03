# app/main.py

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
from dotenv import load_dotenv

# 로컬 파일 import
from .database import init_db, get_db
from . import crud
from . import models as schemas
from .gemini_service import GeminiService
from .mail_service import MailService

load_dotenv()

# --- 서비스 초기화 (환경 변수 로드) ---
mail_config = schemas.MailConfig(
    email_address=os.getenv("MAIL_ADDRESS"),
    password=os.getenv("MAIL_PASSWORD"),
    imap_server=os.getenv("IMAP_SERVER"),
    imap_port=int(os.getenv("IMAP_PORT")),
    smtp_server=os.getenv("SMTP_SERVER"),
    smtp_port=int(os.getenv("SMTP_PORT"))
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY 환경 변수가 설정되지 않았습니다.")

gemini_service = GeminiService(api_key=GEMINI_API_KEY)
mail_service = MailService(config=mail_config)

app = FastAPI(
    title="anders_Work: 실전 메일 업무 챗봇 MVP",
    version="1.0.0"
)

# --- 이벤트 핸들러 ---
@app.on_event("startup")
def startup_event():
    init_db()

# --- 🎯 Email Processor MVP 워크플로우 API ---

@app.post("/mail/simulate/1-start", response_model=schemas.MailResponseDraft, status_code=201)
def step_1_start_mail_processing(
    mail_data: schemas.MailData, 
    recipient: str = "anders_btl_user@company.com", 
    db: Session = Depends(get_db)
):
    """
    1단계: 메일 내용을 입력받아 DB에 저장하고, 한글로 번역/요약한 결과를 반환합니다. (대화 시작)
    """
    db_mail = crud.create_mail_history(db, mail_data, recipient)
    
    try:
        # LLM을 사용하여 번역/요약 자동 선택 및 요청
        content_lower = mail_data.original_content.lower()
        if any(c in content_lower for c in "abcdefghijklmnopqrstuvwxyz") and not any(c in mail_data.original_content for c in "가나다라마바사아자차카타파하"):
            # 영문 메일로 추정되면 번역 수행
            processed_draft = gemini_service.process_mail_content(
                mail_id=mail_data.mail_id, content=mail_data.original_content, action="번역", target_lang="Korean"
            )
        else:
            # 한글 메일로 추정되면 요약 수행
            processed_draft = gemini_service.process_mail_content(
                mail_id=mail_data.mail_id, content=mail_data.original_content, action="요약", target_lang=None
            )
        
        crud.update_mail_context(db, db_mail, processed_draft.processed_text, "llm_summary")
        return processed_draft
        
    except Exception as e:
        # LLM 통신 실패 시 500 에러 발생
        raise HTTPException(status_code=500, detail=f"LLM 처리 오류 발생: {e}")


@app.post("/mail/simulate/2-reply-draft", response_model=schemas.MailResponseDraft)
def step_2_generate_reply_draft(mail_id: str, prompt: str, db: Session = Depends(get_db)):
    """
    2단계: 이전 번역/요약 내용(대화 기억)을 기반으로 한글 답장 초안을 생성합니다.
    """
    db_mail = crud.get_mail_history(db, mail_id)
    if not db_mail:
        raise HTTPException(status_code=404, detail="Mail history not found. Start processing (step 1) first.")

    try:
        # 대화 맥락을 기억하는 세션에 답장 프롬프트 전달
        full_prompt = f"다음 지시에 따라 답장 초안을 작성해주세요:\n'{prompt}'"
        
        processed_draft = gemini_service.process_mail_content(
            mail_id=mail_id, content=full_prompt, action="답장초안", 
        )

        crud.update_mail_context(db, db_mail, processed_draft.processed_text, "llm_draft_response")
        
        return processed_draft

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM 답장 생성 오류 발생: {e}")

@app.post("/mail/sync", response_model=List[schemas.MailResponseDraft])
def sync_emails(db: Session = Depends(get_db)):
    """
    실제 메일 서버(IMAP)에서 읽지 않은 메일을 가져와 DB에 저장하고,
    AI로 자동 번역/요약하여 결과를 반환합니다.
    """
    try:
        # 1. 실제 메일 가져오기
        emails = mail_service.fetch_unprocessed_emails(limit=5)
        responses = []
        
        for mail_data in emails:
            # 이미 처리된 메일인지 확인 (중복 방지)
            existing = crud.get_mail_history(db, mail_data.mail_id)
            if existing:
                continue

            # 2. DB 저장
            # 수신자는 현재 계정으로 설정
            db_mail = crud.create_mail_history(db, mail_data, recipient=mail_config.email_address)
            
            # 3. AI 자동 처리 (번역/요약)
            content_lower = mail_data.original_content.lower()
            
            # 간단한 언어 감지 로직
            is_english = any(c in content_lower for c in "abcdefghijklmnopqrstuvwxyz") and not any(c in mail_data.original_content for c in "가나다라마바사아자차카타파하")
            
            action = "번역" if is_english else "요약"
            target_lang = "Korean" if is_english else None
            
            processed_draft = gemini_service.process_mail_content(
                mail_id=mail_data.mail_id, 
                content=mail_data.original_content, 
                action=action, 
                target_lang=target_lang
            )
            
            # 결과 업데이트
            crud.update_mail_context(db, db_mail, processed_draft.processed_text, "llm_summary")
            responses.append(processed_draft)
            
        return responses

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"메일 동기화 실패: {e}")
