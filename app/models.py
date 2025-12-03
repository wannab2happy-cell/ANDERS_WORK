# app/models.py

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# 1. 메일 서비스 설정 모델 (1.1.3의 환경 변수를 로드하기 위한 구조)
class MailConfig(BaseModel):
    """IMAP/SMTP 연결을 위한 설정 정보"""
    email_address: str 
    password: str 
    imap_server: str
    imap_port: int
    smtp_server: str
    smtp_port: int

# 2. 메일 데이터 모델 (사용자 입력 시뮬레이션용)
class MailData(BaseModel):
    """메일 서버에서 가져온 메일의 구조 (시뮬레이션 입력)"""
    mail_id: str = Field(..., description="대화 기록을 위한 고유 ID (예: timestamp 또는 GUID)")
    sender: str
    subject: str
    original_content: str = Field(..., description="원문 내용")
    
class MailResponseDraft(BaseModel):
    """LLM이 생성한 응답 초안 스키마"""
    processed_text: str = Field(..., description="번역된 텍스트, 요약, 또는 답장 초안")
    context_saved: bool = Field(True, description="대화 기록 저장 여부")
