# app/crud.py

from sqlalchemy.orm import Session
from . import database as models
from . import models as schemas
from typing import Optional

# --- Mail History CRUD 함수 ---

def create_mail_history(db: Session, mail_data: schemas.MailData, recipient: str) -> models.MailHistory:
    """새로운 메일 내용을 DB에 저장합니다. (대화 기록 시작)"""
    db_mail = models.MailHistory(
        mail_id=mail_data.mail_id,
        sender=mail_data.sender,
        recipient=recipient,
        subject=mail_data.subject,
        original_content=mail_data.original_content,
        last_processed_context=mail_data.original_content
    )
    db.add(db_mail)
    db.commit()
    db.refresh(db_mail)
    return db_mail

def get_mail_history(db: Session, mail_id: str) -> Optional[models.MailHistory]:
    """특정 mail_id의 대화 기록을 조회합니다. (대화 기억의 기반)"""
    return db.query(models.MailHistory).filter(models.MailHistory.mail_id == mail_id).first()

def update_mail_context(db: Session, db_mail: models.MailHistory, new_context: str, llm_field: str):
    """LLM 처리 결과와 마지막 처리 컨텍스트를 업데이트합니다."""
    setattr(db_mail, llm_field, new_context)
    db_mail.last_processed_context = new_context
    db_mail.status = "PROCESSED"
    
    db.commit()
    db.refresh(db_mail)
    return db_mail
