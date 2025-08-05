"""
DeepSeek AI Client
Handles communication with DeepSeek API for AI responses
"""

import os
import json
import httpx
from loguru import logger
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()


class DeepSeekClient:
    def __init__(self):
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1"
        self.model = os.getenv('MODEL_NAME', 'deepseek-chat')
        self.max_tokens = int(os.getenv('MAX_TOKENS', '2048'))
        self.temperature = float(os.getenv('TEMPERATURE', '0.7'))
        
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY not found in environment variables")
        
        # Initialize HTTP client
        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
        
        logger.info("DeepSeek client initialized")
    
    def get_response(self, user_message: str, system_prompt: str = None) -> Optional[str]:
        """Get AI response from DeepSeek"""
        try:
            # Prepare messages
            messages = []
            
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            messages.append({
                "role": "user", 
                "content": user_message
            })
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "stream": False
            }
            
            logger.info(f"Sending request to DeepSeek API...")
            
            # Make API request
            response = self.client.post(
                f"{self.base_url}/chat/completions",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                
                logger.info("Successfully received AI response")
                return ai_response.strip()
            
            else:
                logger.error(f"API request failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting AI response: {e}")
            return None
    
    def get_response_with_context(self, messages_history: list, new_message: str, system_prompt: str = None) -> Optional[str]:
        """Get AI response with conversation context"""
        try:
            # Prepare full conversation
            conversation = []
            
            if system_prompt:
                conversation.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            # Add conversation history
            for msg in messages_history[-10:]:  # Last 10 messages for context
                role = "assistant" if msg.get('is_bot', False) else "user"
                conversation.append({
                    "role": role,
                    "content": msg['message']
                })
            
            # Add new message
            conversation.append({
                "role": "user",
                "content": new_message
            })
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": conversation,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "stream": False
            }
            
            logger.info(f"Sending contextual request to DeepSeek API...")
            
            # Make API request
            response = self.client.post(
                f"{self.base_url}/chat/completions",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content']
                
                logger.info("Successfully received contextual AI response")
                return ai_response.strip()
            
            else:
                logger.error(f"Contextual API request failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting contextual AI response: {e}")
            return None
    
    def analyze_budget_data(self, data_summary: str, user_question: str) -> Optional[str]:
        """Specialized method for budget data analysis"""
        system_prompt = """
Kamu adalah BOB-Narsum, ahli analisis anggaran KPPN. Tugasmu:

1. Menganalisis data anggaran dengan akurat
2. Memberikan jawaban yang spesifik dan berdasarkan data
3. Menjelaskan perhitungan IKPA jika ditanya
4. Mengidentifikasi satker dengan performa terbaik/terburuk
5. Memberikan insight yang berguna untuk monitoring anggaran

Format jawaban:
- Mulai dengan konfirmasi data yang dianalisis
- Berikan jawaban langsung dan spesifik
- Sertakan angka dan persentase yang relevan
- Tutup dengan pertanyaan atau penawaran bantuan lanjutan

Gunakan bahasa Indonesia yang natural dan profesional.
"""
        
        user_prompt = f"""
Data Anggaran yang tersedia:
{data_summary}

Pertanyaan user:
{user_question}

Tolong analisis data ini dan jawab pertanyaan user dengan akurat.
"""
        
        return self.get_response(user_prompt, system_prompt)
    
    def generate_greeting_response(self, user_name: str = None) -> str:
        """Generate contextual greeting response"""
        greetings = [
            "Halo! Saya BOB-Narsum, asisten KPPN. Saya dapat membantu dengan informasi pagu anggaran, alokasi budget, dan monitoring pelaksanaan anggaran. Ada yang bisa saya bantu?",
            "Selamat datang! Sebagai asisten KPPN, saya siap membantu analisis anggaran, realisasi belanja, dan perhitungan IKPA. Apa yang ingin Anda ketahui?",
            "Halo! BOB-Narsum di sini. Saya dapat membantu menganalisis data anggaran, monitoring pelaksanaan budget, dan memberikan insight tentang performa satker. Silakan tanyakan apa saja!"
        ]
        
        import random
        base_greeting = random.choice(greetings)
        
        if user_name:
            return f"Halo {user_name}! " + base_greeting
        
        return base_greeting
    
    def generate_error_response(self) -> str:
        """Generate error response"""
        return "Maaf, saat ini saya mengalami gangguan teknis. Silakan coba lagi dalam beberapa saat. Jika masalah berlanjut, mohon hubungi administrator."
    
    def close(self):
        """Close the HTTP client"""
        if self.client:
            self.client.close()
            logger.info("DeepSeek client closed")


class ConversationManager:
    """Manages conversation flow and context"""
    
    def __init__(self):
        self.deepseek = DeepSeekClient()
        
    def process_message(self, user_message: str, conversation_history: list, analysis_data: str = None) -> str:
        """Process user message and generate appropriate response"""
        try:
            # Determine message type and generate appropriate response
            message_lower = user_message.lower()
            
            # Greeting detection
            if any(greeting in message_lower for greeting in ['halo', 'hai', 'hello', 'hi']):
                return self.deepseek.generate_greeting_response()
            
            # Budget analysis request
            if analysis_data and any(keyword in message_lower for keyword in ['analisis', 'tertinggi', 'ikpa', 'satker']):
                return self.deepseek.analyze_budget_data(analysis_data, user_message)
            
            # General conversation with context
            return self.deepseek.get_response_with_context(
                conversation_history, 
                user_message,
                self._get_general_system_prompt()
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return self.deepseek.generate_error_response()
    
    def _get_general_system_prompt(self) -> str:
        """Get general system prompt for conversations"""
        return """
Kamu adalah BOB-Narsum, asisten AI profesional untuk KPPN. 

Karakteristik:
- Ramah dan membantu
- Fokus pada domain anggaran dan keuangan negara
- Dapat menganalisis data Excel
- Memberikan jawaban yang akurat dan informatif

Hindari:
- Topik di luar domain KPPN
- Memberikan data yang tidak akurat
- Jawaban yang terlalu panjang

Gunakan bahasa Indonesia yang natural dan profesional.
"""


# Test function
def test_deepseek_client():
    """Test DeepSeek client functionality"""
    client = DeepSeekClient()
    
    # Test basic response
    response = client.get_response(
        "Halo, saya ingin tahu tentang IKPA",
        "Kamu adalah BOB-Narsum, asisten KPPN"
    )
    
    print(f"AI Response: {response}")
    
    # Test greeting
    greeting = client.generate_greeting_response("User Test")
    print(f"Greeting: {greeting}")
    
    client.close()


if __name__ == "__main__":
    test_deepseek_client()
