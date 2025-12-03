# app/database.py

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# 데이터베이스 파일명 설정 (프로젝트 루트에 저장)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLALCHEMY_DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'anders_work.db')}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- ORM 모델 정의 ---
class MailHistory(Base):
    """메일 내용, LLM 처리 결과 및 대화 기록을 저장하는 테이블."""
    __tablename__ = "mail_history"

    id = Column(Integer, primary_key=True, index=True)
    mail_id = Column(String, unique=True, nullable=False, index=True) # 대화 기억의 키
    sender = Column(String)
    recipient = Column(String)
    subject = Column(String)
    
    original_content = Column(Text, nullable=False)
    llm_summary = Column(Text)              # 요약/번역 결과
    llm_draft_response = Column(Text)       # 최종 답장 초안
    status = Column(String, default="UNPROCESSED")
    created_at = Column(DateTime, default=func.now())
    last_processed_context = Column(Text)   # LLM 채팅 세션의 최종 컨텍스트를 DB에 반영

# --- 초기화 함수 및 의존성 주입 함수 ---
def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
