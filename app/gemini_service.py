# app/gemini_service.py

import google.generativeai as genai
from typing import Dict, Any, Optional
from .models import MailResponseDraft

class GeminiService:
    """Google Gemini API를 사용하여 텍스트 번역, 요약, 문맥 기반 초안 작성을 처리하는 클래스."""
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.chat_sessions: Dict[str, genai.ChatSession] = {} 
        self.system_instruction = (
            "당신은 앤더스 BTL 팀의 전문 AI 메일 어시스턴트입니다. "
            "응답할 때는 항상 전문적이고 친절한 BTL 업무 톤을 유지해야 합니다. "
            "가장 중요한 것은, 이전 대화 기록(Context)을 완벽하게 기억하고 답변에 반영해야 합니다."
        )
        # 모델 설정
        self.model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction=self.system_instruction
        )

    def _get_chat_session(self, mail_id: str) -> genai.ChatSession:
        """특정 메일 ID에 해당하는 채팅 세션을 가져오거나 새로 생성합니다. """
        if mail_id not in self.chat_sessions:
            self.chat_sessions[mail_id] = self.model.start_chat(history=[])
        return self.chat_sessions[mail_id]

    def process_mail_content(self, mail_id: str, content: str, action: str, target_lang: Optional[str] = None) -> MailResponseDraft:
        """메일 내용에 따라 번역, 요약, 답장 초안 작성을 수행하고 세션에 기록합니다."""
        session = self._get_chat_session(mail_id)
        
        prompt = ""
        
        if action == "번역":
            lang = target_lang if target_lang else "Korean"
            prompt = f"다음 메일 내용을 {lang}로 완벽하게 번역해 주세요:\n\n---\n{content}"
        
        elif action == "요약":
            prompt = f"다음 메일 내용을 BTL 업무 관점에서 가장 중요한 핵심 3가지로 간결하게 요약해 주세요. (한국어):\n\n---\n{content}"
            
        elif action == "답장초안":
            prompt = f"이전 대화 맥락과 이 메일 내용({content})을 고려하여, 발신자에게 보낼 전문적이고 친절한 답장 초안을 작성해 주세요. (한국어)"
            
        else:
            raise ValueError(f"지원하지 않는 작업 유형: {action}")
            
        response = session.send_message(prompt)
        
        return MailResponseDraft(
            processed_text=response.text,
            context_saved=True
        )
