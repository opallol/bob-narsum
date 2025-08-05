"""
Conversation Context Manager
Manages conversation flow, context, and intelligent response generation
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from loguru import logger
from typing import List, Dict, Any, Optional
from .deepseek_client import DeepSeekClient


class ContextManager:
    def __init__(self, data_path="./session"):
        self.data_path = Path(data_path)
        self.data_path.mkdir(exist_ok=True)
        self.context_file = self.data_path / "contexts.json"
        self.contexts = self.load_contexts()
        self.deepseek = DeepSeekClient()
        
    def load_contexts(self) -> Dict:
        """Load conversation contexts from file"""
        try:
            if self.context_file.exists():
                with open(self.context_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Failed to load contexts: {e}")
            return {}
    
    def save_contexts(self):
        """Save conversation contexts to file"""
        try:
            with open(self.context_file, 'w', encoding='utf-8') as f:
                json.dump(self.contexts, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save contexts: {e}")
    
    def update_context(self, contact: str, context_data: Dict[str, Any]):
        """Update context for a contact"""
        if contact not in self.contexts:
            self.contexts[contact] = {
                'first_interaction': datetime.now().isoformat(),
                'last_interaction': datetime.now().isoformat(),
                'user_interests': [],
                'current_topic': None,
                'analysis_history': [],
                'file_references': [],
                'conversation_stage': 'greeting'
            }
        
        # Update last interaction
        self.contexts[contact]['last_interaction'] = datetime.now().isoformat()
        
        # Update context data
        for key, value in context_data.items():
            if key == 'user_interests' and isinstance(value, list):
                # Merge interests without duplicates
                current_interests = set(self.contexts[contact].get('user_interests', []))
                current_interests.update(value)
                self.contexts[contact]['user_interests'] = list(current_interests)
            elif key == 'file_references' and isinstance(value, list):
                # Add new file references
                current_files = self.contexts[contact].get('file_references', [])
                current_files.extend([f for f in value if f not in current_files])
                self.contexts[contact]['file_references'] = current_files[-10:]  # Keep last 10 files
            else:
                self.contexts[contact][key] = value
        
        self.save_contexts()
    
    def get_context(self, contact: str) -> Dict[str, Any]:
        """Get context for a contact"""
        return self.contexts.get(contact, {})
    
    def analyze_conversation_stage(self, contact: str, message: str, conversation_history: List[Dict]) -> str:
        """Analyze current conversation stage"""
        message_lower = message.lower()
        history_length = len(conversation_history)
        
        # Greeting stage
        if history_length <= 2 and any(greeting in message_lower for greeting in ['halo', 'hai', 'hello', 'hi']):
            return 'greeting'
        
        # File sharing stage
        if any(keyword in message_lower for keyword in ['attach', 'file', '.xlsx', '.xls', 'upload']):
            return 'file_sharing'
        
        # Analysis request stage
        if any(keyword in message_lower for keyword in ['analisis', 'analisa', 'tertinggi', 'terendah', 'bandingkan']):
            return 'analysis_request'
        
        # Question answering stage
        if any(keyword in message_lower for keyword in ['apa', 'bagaimana', 'mengapa', 'dimana', 'kapan', 'siapa']):
            return 'question_answering'
        
        # Closing stage
        if any(keyword in message_lower for keyword in ['terima kasih', 'thanks', 'selesai', 'cukup', 'tidak']):
            return 'closing'
        
        # Default to conversation
        return 'conversation'
    
    def extract_user_interests(self, message: str) -> List[str]:
        """Extract user interests from message"""
        interests = []
        interest_keywords = {
            'anggaran': ['anggaran', 'budget'],
            'ikpa': ['ikpa', 'indikator'],
            'realisasi': ['realisasi', 'pelaksanaan'],
            'satker': ['satker', 'satuan kerja'],
            'pagu': ['pagu'],
            'belanja': ['belanja'],
            'monitoring': ['monitoring', 'pantau'],
            'analisis': ['analisis', 'analisa'],
            'laporan': ['laporan', 'report']
        }
        
        message_lower = message.lower()
        for interest, keywords in interest_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                interests.append(interest)
        
        return interests
    
    def generate_contextual_prompt(self, contact: str, message: str, conversation_history: List[Dict], analysis_data: str = None) -> str:
        """Generate contextual prompt for AI"""
        context = self.get_context(contact)
        stage = self.analyze_conversation_stage(contact, message, conversation_history)
        interests = self.extract_user_interests(message)
        
        # Update context
        self.update_context(contact, {
            'current_topic': self._extract_topic(message),
            'conversation_stage': stage,
            'user_interests': interests
        })
        
        # Build contextual prompt
        prompt_parts = [
            f"Konteks User: {contact}",
            f"Stage Percakapan: {stage}",
            f"Minat User: {', '.join(context.get('user_interests', []))}",
            f"Topik Saat Ini: {context.get('current_topic', 'umum')}"
        ]
        
        if context.get('file_references'):
            prompt_parts.append(f"File yang Pernah Dibahas: {', '.join(context['file_references'][-3:])}")
        
        # Add conversation history
        if conversation_history:
            recent_history = conversation_history[-5:]  # Last 5 messages
            history_text = "\n".join([
                f"{'BOB' if msg.get('is_bot') else 'User'}: {msg['message']}" 
                for msg in recent_history
            ])
            prompt_parts.append(f"Riwayat Percakapan Terakhir:\n{history_text}")
        
        # Add analysis data if available
        if analysis_data:
            prompt_parts.append(f"Data Analisis Tersedia:\n{analysis_data}")
        
        prompt_parts.append(f"Pesan Terbaru: {message}")
        
        return "\n\n".join(prompt_parts)
    
    def _extract_topic(self, message: str) -> str:
        """Extract main topic from message"""
        topics = {
            'ikpa': ['ikpa', 'indikator pelaksanaan anggaran'],
            'realisasi': ['realisasi', 'pelaksanaan'],
            'satker': ['satker', 'satuan kerja'],
            'anggaran': ['anggaran', 'budget', 'pagu'],
            'laporan': ['laporan', 'report'],
            'analisis': ['analisis', 'analisa']
        }
        
        message_lower = message.lower()
        for topic, keywords in topics.items():
            if any(keyword in message_lower for keyword in keywords):
                return topic
        
        return 'umum'
    
    def get_personalized_system_prompt(self, contact: str) -> str:
        """Get personalized system prompt based on user context"""
        context = self.get_context(contact)
        interests = context.get('user_interests', [])
        stage = context.get('conversation_stage', 'greeting')
        
        base_prompt = """
Kamu adalah BOB-Narsum, asisten AI KPPN yang ramah dan profesional.

Karakteristik:
- Ahli dalam analisis anggaran dan keuangan negara
- Dapat menganalisis file Excel dan memberikan insight
- Komunikasi natural dan membantu
- Fokus pada kebutuhan user

"""
        
        # Add personalization based on interests
        if interests:
            base_prompt += f"User ini tertarik pada: {', '.join(interests)}. "
            base_prompt += "Berikan respon yang sesuai dengan minat mereka.\n"
        
        # Add stage-specific instructions
        stage_instructions = {
            'greeting': "User baru menyapa. Berikan sambutan yang ramah dan jelaskan kemampuan Anda.",
            'file_sharing': "User sedang berbagi file. Konfirmasi penerimaan dan tawarkan untuk menganalisis.",
            'analysis_request': "User meminta analisis. Berikan analisis yang detail dan akurat.",
            'question_answering': "User bertanya. Berikan jawaban yang informatif dan spesifik.",
            'closing': "User sepertinya akan mengakhiri percakapan. Berikan penutup yang ramah."
        }
        
        if stage in stage_instructions:
            base_prompt += f"\nSituasi saat ini: {stage_instructions[stage]}\n"
        
        base_prompt += """
Gunakan bahasa Indonesia yang natural. Jika tidak yakin dengan data, katakan dengan jujur.
Selalu tawarkan bantuan lanjutan di akhir respon.
"""
        
        return base_prompt


# Test function
def test_context_manager():
    """Test context management functionality"""
    cm = ContextManager()
    
    # Test conversation analysis
    test_contact = "6289508592525"
    test_messages = [
        "Halo Bob",
        "Saya ingin analisis IKPA",
        "File mana yang tertinggi?",
        "Terima kasih"
    ]
    
    conversation_history = []
    
    for i, msg in enumerate(test_messages):
        stage = cm.analyze_conversation_stage(test_contact, msg, conversation_history)
        interests = cm.extract_user_interests(msg)
        
        print(f"Message {i+1}: {msg}")
        print(f"Stage: {stage}")
        print(f"Interests: {interests}")
        
        # Simulate conversation history
        conversation_history.append({
            'message': msg,
            'is_bot': False,
            'timestamp': datetime.now().isoformat()
        })
        
        # Generate contextual prompt
        prompt = cm.generate_contextual_prompt(test_contact, msg, conversation_history)
        print(f"Contextual Prompt Length: {len(prompt)} chars")
        print("---")


if __name__ == "__main__":
    test_context_manager()
