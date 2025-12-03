# app/mail_service.py

import imaplib
import smtplib
import email
from email.header import decode_header
from email.message import EmailMessage
from typing import List, Dict, Optional
from .models import MailConfig, MailData

class MailService:
    """IMAP/SMTP 프로토콜을 사용하여 메일 수신(fetch) 및 발신(send)을 처리하는 클래스."""
    def __init__(self, config: MailConfig):
        self.config = config

    def _get_imap_connection(self) -> imaplib.IMAP4_SSL:
        """IMAP 서버에 연결하고 로그인합니다."""
        try:
            mail = imaplib.IMAP4_SSL(self.config.imap_server, self.config.imap_port)
            mail.login(self.config.email_address, self.config.password)
            return mail
        except Exception as e:
            raise ConnectionError(f"IMAP 연결/로그인 실패: {e}")

    def _decode_str(self, text_bytes, encoding):
        """헤더 디코딩 헬퍼 함수"""
        if isinstance(text_bytes, bytes):
            return text_bytes.decode(encoding if encoding else 'utf-8', errors='ignore')
        return text_bytes

    def fetch_unprocessed_emails(self, limit: int = 5) -> List[MailData]:
        """메일함에서 처리되지 않은(UNSEEN) 메일 목록을 가져옵니다."""
        mail = self._get_imap_connection()
        try:
            mail.select('INBOX')
            
            # 읽지 않은 메일 검색
            status, messages = mail.search(None, 'UNSEEN')
            if status != 'OK' or not messages[0]:
                return []

            mail_ids = messages[0].split()
            results = []

            # 최신 메일부처 처리 (limit 적용)
            for i in mail_ids[-limit:]:
                try:
                    res, msg_data = mail.fetch(i, '(RFC822)')
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            
                            # 1. 제목 디코딩
                            subject_parts = decode_header(msg["Subject"])
                            subject = "".join([self._decode_str(t, e) for t, e in subject_parts])
                            
                            # 2. 발신자 디코딩
                            from_parts = decode_header(msg.get("From"))
                            sender = "".join([self._decode_str(t, e) for t, e in from_parts])
                            
                            # 3. 본문 추출
                            body = ""
                            if msg.is_multipart():
                                for part in msg.walk():
                                    content_type = part.get_content_type()
                                    content_disposition = str(part.get("Content-Disposition"))
                                    
                                    if "attachment" not in content_disposition:
                                        if content_type == "text/plain":
                                            payload = part.get_payload(decode=True)
                                            if payload:
                                                body = payload.decode(errors='ignore')
                                            break 
                                        elif content_type == "text/html" and not body:
                                            payload = part.get_payload(decode=True)
                                            if payload:
                                                body = payload.decode(errors='ignore')
                            else:
                                payload = msg.get_payload(decode=True)
                                if payload:
                                    body = payload.decode(errors='ignore')

                            # 4. 고유 ID 생성 (Message-ID 활용)
                            message_id = msg.get("Message-ID", str(i)).strip('<>')
                            
                            if body: # 본문이 있는 경우에만 추가
                                results.append(MailData(
                                    mail_id=message_id,
                                    sender=sender,
                                    subject=subject,
                                    original_content=body.strip()
                                ))
                except Exception as e:
                    print(f"메일 파싱 중 오류 발생 (ID: {i}): {e}")
                    continue
            
            return results
            
        finally:
            try:
                mail.close()
                mail.logout()
            except:
                pass

    def send_email(self, recipient: str, subject: str, body: str):
        """SMTP를 사용하여 메일을 발송합니다."""
        try:
            with smtplib.SMTP_SSL(self.config.smtp_server, self.config.smtp_port) as smtp:
                smtp.login(self.config.email_address, self.config.password)
                msg = EmailMessage()
                msg.set_content(body)
                msg['Subject'] = subject
                msg['From'] = self.config.email_address
                msg['To'] = recipient
                smtp.send_message(msg)
            return True
        except Exception as e:
            raise ConnectionError(f"SMTP 메일 발송 실패: {e}")
