"""
WhatsApp Message Manager
Handles message processing, formatting, and response logic
"""

import json
import time
from datetime import datetime
from pathlib import Path
from loguru import logger
from typing import List, Dict, Any


class MessageManager:
    def __init__(self, data_path="./session"):
        self.data_path = Path(data_path)
        self.data_path.mkdir(exist_ok=True)
        self.conversation_file = self.data_path / "conversations.json"
        self.conversations = self.load_conversations()
        
    def load_conversations(self) -> Dict:
        """Load conversation history from file"""
        try:
            if self.conversation_file.exists():
                with open(self.conversation_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Failed to load conversations: {e}")
            return {}
    
    def save_conversations(self):
        """Save conversation history to file"""
        try:
            with open(self.conversation_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversations, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save conversations: {e}")
    
    def add_message(self, contact: str, message: str, is_bot: bool = False):
        """Add message to conversation history"""
        if contact not in self.conversations:
            self.conversations[contact] = []
        
        self.conversations[contact].append({
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'is_bot': is_bot
        })
        
        # Keep only last 50 messages per conversation
        if len(self.conversations[contact]) > 50:
            self.conversations[contact] = self.conversations[contact][-50:]
        
        self.save_conversations()
        logger.info(f"Message added for {contact}: {'Bot' if is_bot else 'User'}")
    
    def get_conversation_context(self, contact: str, limit: int = 10) -> List[Dict]:
        """Get recent conversation history for context"""
        if contact not in self.conversations:
            return []
        
        return self.conversations[contact][-limit:]
    
    def format_context_for_ai(self, contact: str) -> str:
        """Format conversation context for AI prompt"""
        context = self.get_conversation_context(contact)
        if not context:
            return "Ini adalah percakapan baru."
        
        formatted = "Riwayat percakapan sebelumnya:\n"
        for msg in context:
            sender = "BOB" if msg['is_bot'] else "User"
            formatted += f"{sender}: {msg['message']}\n"
        
        return formatted
    
    def is_greeting(self, message: str) -> bool:
        """Check if message is a greeting"""
        greetings = ['halo', 'hai', 'hello', 'hi', 'selamat', 'pagi', 'siang', 'sore', 'malam']
        message_lower = message.lower()
        return any(greeting in message_lower for greeting in greetings)
    
    def is_question_about_budget(self, message: str) -> bool:
        """Check if message is about budget/anggaran"""
        budget_keywords = [
            'anggaran', 'budget', 'pagu', 'realisasi', 'belanja', 
            'ikpa', 'indikator', 'satker', 'dipa', 'kppn'
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in budget_keywords)
    
    def extract_attachment_info(self, message: str) -> List[str]:
        """Extract attachment file names from message"""
        # Simple extraction - look for common file extensions
        import re
        file_pattern = r'[\w\-. ]+\.(?:xlsx?|csv|pdf)'
        files = re.findall(file_pattern, message, re.IGNORECASE)
        return files
    
    def clean_message(self, message: str) -> str:
        """Clean and normalize message text"""
        # Remove extra whitespace
        message = ' '.join(message.split())
        
        # Remove common WhatsApp artifacts
        message = message.replace('_', ' ')
        message = message.replace('*', '')
        
        return message.strip()


class MessageProcessor:
    def __init__(self):
        self.message_manager = MessageManager()
    
    def process_incoming_message(self, contact: str, message: str) -> Dict[str, Any]:
        """Process incoming message and determine response strategy"""
        cleaned_message = self.message_manager.clean_message(message)
        
        # Add to conversation history
        self.message_manager.add_message(contact, cleaned_message, is_bot=False)
        
        # Analyze message
        analysis = {
            'contact': contact,
            'original_message': message,
            'cleaned_message': cleaned_message,
            'is_greeting': self.message_manager.is_greeting(cleaned_message),
            'is_budget_question': self.message_manager.is_question_about_budget(cleaned_message),
            'attachments': self.message_manager.extract_attachment_info(cleaned_message),
            'context': self.message_manager.format_context_for_ai(contact),
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Processed message from {contact}: {analysis}")
        return analysis
    
    def add_bot_response(self, contact: str, response: str):
        """Add bot response to conversation history"""
        self.message_manager.add_message(contact, response, is_bot=True)


# Test function
def test_message_manager():
    """Test message management functionality"""
    processor = MessageProcessor()
    
    # Test processing messages
    test_messages = [
        "Halo Bob",
        "Attached file: INDIKATOR PELAKSANAAN ANGGARAN 2025.xlsx",
        "Nilai akhir Indikator Pelaksanaan Anggaran tertinggi satker mana?",
        "Terima kasih"
    ]
    
    for msg in test_messages:
        result = processor.process_incoming_message("6289508592525", msg)
        print(f"Processed: {result}")
        
        # Simulate bot response
        processor.add_bot_response("6289508592525", f"Response to: {msg}")


if __name__ == "__main__":
    test_message_manager()
