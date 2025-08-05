"""
AI Response Generator
Advanced response generation with context awareness and specialized handlers
"""

from loguru import logger
from typing import Dict, List, Any, Optional
from .deepseek_client import DeepSeekClient
from .context_manager import ContextManager


class ResponseGenerator:
    def __init__(self):
        self.deepseek = DeepSeekClient()
        self.context_manager = ContextManager()
        
    def generate_response(self, contact: str, message: str, conversation_history: List[Dict], 
                         analysis_data: str = None, attachments: List[str] = None) -> str:
        """Generate intelligent response based on context and message analysis"""
        try:
            # Analyze conversation stage
            stage = self.context_manager.analyze_conversation_stage(contact, message, conversation_history)
            
            # Get personalized system prompt
            system_prompt = self.context_manager.get_personalized_system_prompt(contact)
            
            # Generate contextual user prompt
            user_prompt = self.context_manager.generate_contextual_prompt(
                contact, message, conversation_history, analysis_data
            )
            
            # Handle specific cases
            if stage == 'greeting':
                return self._handle_greeting(contact, message)
            elif stage == 'file_sharing':
                return self._handle_file_sharing(contact, message, attachments)
            elif stage == 'analysis_request' and analysis_data:
                return self._handle_analysis_request(message, analysis_data, system_prompt)
            elif stage == 'closing':
                return self._handle_closing(contact, message)
            else:
                # General conversation
                return self._handle_general_conversation(user_prompt, system_prompt)
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return self._get_fallback_response()
    
    def _handle_greeting(self, contact: str, message: str) -> str:
        """Handle greeting messages"""
        context = self.context_manager.get_context(contact)
        is_returning_user = bool(context.get('first_interaction'))
        
        if is_returning_user:
            greetings = [
                "Halo lagi! Senang bertemu kembali. Sebagai asisten KPPN, saya siap membantu analisis anggaran Anda. Ada yang ingin dibahas hari ini?",
                "Selamat datang kembali! BOB-Narsum di sini, siap membantu dengan data anggaran dan IKPA. Apa yang bisa saya bantu?",
                "Halo! Kembali lagi untuk analisis anggaran? Saya siap membantu dengan perhitungan IKPA, monitoring realisasi, atau analisis satker. Silakan tanyakan!"
            ]
        else:
            greetings = [
                "Halo! Saya BOB-Narsum, asisten KPPN. Saya dapat membantu dengan informasi pagu anggaran, alokasi budget, dan monitoring pelaksanaan anggaran. Ada yang bisa saya bantu?",
                "Selamat datang! Sebagai asisten KPPN, saya siap membantu analisis anggaran, realisasi belanja, dan perhitungan IKPA. Apa yang ingin Anda ketahui?",
                "Halo! BOB-Narsum di sini. Saya dapat membantu menganalisis data anggaran, monitoring pelaksanaan budget, dan memberikan insight tentang performa satker. Silakan tanyakan apa saja!"
            ]
        
        import random
        return random.choice(greetings)
    
    def _handle_file_sharing(self, contact: str, message: str, attachments: List[str] = None) -> str:
        """Handle file sharing messages"""
        if attachments:
            # Update context with file references
            self.context_manager.update_context(contact, {
                'file_references': attachments
            })
            
            file_list = ", ".join(attachments)
            return f"Terima kasih, saya telah menerima file: {file_list}. Saya akan menjadikan file-file ini sebagai referensi untuk analisis. Kamu bisa menganalisis data ini?"
        else:
            return "Saya melihat Anda menyebutkan file, tapi sepertinya file belum berhasil diterima. Bisa coba kirim ulang file Excel-nya? Saya siap menganalisis data anggaran yang Anda berikan."
    
    def _handle_analysis_request(self, message: str, analysis_data: str, system_prompt: str) -> str:
        """Handle analysis request with data"""
        analysis_prompt = f"""
Data yang tersedia untuk analisis:
{analysis_data}

Pertanyaan user: {message}

Berikan analisis yang akurat dan spesifik berdasarkan data yang tersedia. 
Sertakan angka, persentase, dan insight yang relevan.
"""
        
        return self.deepseek.get_response(analysis_prompt, system_prompt)
    
    def _handle_closing(self, contact: str, message: str) -> str:
        """Handle closing/farewell messages"""
        closings = [
            "Sama-sama! Senang bisa membantu analisis anggaran Anda. Jika ada pertanyaan lain tentang IKPA, realisasi belanja, atau data satker, jangan ragu untuk menghubungi saya lagi. Tetap semangat!",
            "Terima kasih sudah menggunakan layanan BOB-Narsum. Semoga analisis yang saya berikan bermanfaat untuk monitoring anggaran Anda. Kabari saya jika butuh bantuan kembali!",
            "Baiklah, BOB senang bisa membantu. Jika nanti ada data anggaran baru yang perlu dianalisis atau pertanyaan tentang IKPA, saya siap membantu. Sampai jumpa!"
        ]
        
        import random
        return random.choice(closings)
    
    def _handle_general_conversation(self, user_prompt: str, system_prompt: str) -> str:
        """Handle general conversation"""
        return self.deepseek.get_response(user_prompt, system_prompt)
    
    def _get_fallback_response(self) -> str:
        """Get fallback response for errors"""
        fallbacks = [
            "Maaf, saat ini saya mengalami gangguan teknis. Bisa coba tanya lagi dalam beberapa saat?",
            "Sepertinya ada kendala teknis. Mohon tunggu sebentar dan coba lagi. Terima kasih atas kesabarannya.",
            "Maaf terjadi error sementara. Silakan ulangi pertanyaan Anda, saya akan berusaha membantu lebih baik."
        ]
        
        import random
        return random.choice(fallbacks)
    
    def analyze_message_intent(self, message: str) -> Dict[str, Any]:
        """Analyze message intent for better response generation"""
        message_lower = message.lower()
        
        intent_analysis = {
            'is_question': any(word in message_lower for word in ['apa', 'bagaimana', 'mengapa', 'dimana', 'kapan', 'siapa', '?']),
            'is_request': any(word in message_lower for word in ['tolong', 'bisa', 'minta', 'bantu']),
            'is_comparison': any(word in message_lower for word in ['tertinggi', 'terendah', 'terbaik', 'terburuk', 'bandingkan']),
            'is_data_query': any(word in message_lower for word in ['berapa', 'jumlah', 'total', 'nilai', 'angka']),
            'has_urgency': any(word in message_lower for word in ['urgent', 'segera', 'cepat', 'sekarang']),
            'sentiment': self._analyze_sentiment(message_lower)
        }
        
        return intent_analysis
    
    def _analyze_sentiment(self, message: str) -> str:
        """Basic sentiment analysis"""
        positive_words = ['terima kasih', 'bagus', 'baik', 'senang', 'puas', 'helpful']
        negative_words = ['buruk', 'jelek', 'lambat', 'error', 'gagal', 'tidak bisa']
        
        positive_count = sum(1 for word in positive_words if word in message)
        negative_count = sum(1 for word in negative_words if word in message)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'


# AI Response Coordinator
class AIResponseCoordinator:
    """Coordinates all AI response generation components"""
    
    def __init__(self):
        self.response_generator = ResponseGenerator()
        self.context_manager = ContextManager()
        
    def get_ai_response(self, contact: str, message: str, conversation_history: List[Dict],
                       analysis_data: str = None, attachments: List[str] = None) -> str:
        """Main method to get AI response"""
        try:
            # Generate response
            response = self.response_generator.generate_response(
                contact, message, conversation_history, analysis_data, attachments
            )
            
            # Update context with the response
            self.context_manager.update_context(contact, {
                'last_bot_response': response,
                'last_response_time': datetime.now().isoformat()
            })
            
            logger.info(f"Generated AI response for {contact}")
            return response
            
        except Exception as e:
            logger.error(f"Error in AI response coordination: {e}")
            return "Maaf, terjadi kesalahan teknis. Silakan coba lagi."


# Test function
def test_response_generator():
    """Test response generation"""
    coordinator = AIResponseCoordinator()
    
    test_cases = [
        {
            'contact': '6289508592525',
            'message': 'Halo Bob',
            'history': []
        },
        {
            'contact': '6289508592525', 
            'message': 'Attached file: IKPA 2025.xlsx',
            'history': [{'message': 'Halo Bob', 'is_bot': False}],
            'attachments': ['IKPA 2025.xlsx']
        },
        {
            'contact': '6289508592525',
            'message': 'Nilai IKPA tertinggi satker mana?',
            'history': [{'message': 'Halo Bob', 'is_bot': False}],
            'analysis_data': 'Sample analysis data...'
        }
    ]
    
    for i, case in enumerate(test_cases):
        print(f"\n--- Test Case {i+1} ---")
        response = coordinator.get_ai_response(**case)
        print(f"Message: {case['message']}")
        print(f"Response: {response}")


if __name__ == "__main__":
    test_response_generator()
