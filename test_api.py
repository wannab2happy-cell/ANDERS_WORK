import requests
import json

def test_translation():
    url = "http://localhost:8000/mail/simulate/1-start"
    payload = {
        "mail_id": "test_007",
        "sender": "client@example.com",
        "subject": "Test Email",
        "original_content": "Hello, this is a test email. I hope you are doing well. Please translate this message."
    }
    
    print(f"📡 요청 보냄: {url}")
    print(f"📝 원문: {payload['original_content']}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        
        print("\n✅ 응답 성공!")
        print(f"🇰🇷 번역 결과: {result['processed_text']}")
        print(f"💾 컨텍스트 저장: {result['context_saved']}")
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        if 'response' in locals():
            print(f"응답 내용: {response.text}")

if __name__ == "__main__":
    test_translation()
