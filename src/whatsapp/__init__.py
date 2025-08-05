"""
WhatsApp Bot Main Module
Coordinates WhatsApp handling, message processing, and AI responses
"""

import time
import threading
from loguru import logger
from .handler import WhatsAppHandler
from .message_manager import MessageProcessor
from ..ai.deepseek_client import DeepSeekClient
from ..analysis.excel_analyzer import ExcelAnalyzer


class WhatsAppBot:
    def __init__(self):
        self.wa_handler = WhatsAppHandler()
        self.message_processor = MessageProcessor()
        self.ai_client = DeepSeekClient()
        self.excel_analyzer = ExcelAnalyzer()
        self.is_running = False
        self.bot_number = "6289611155155"
        
    def start(self):
        """Start the WhatsApp bot"""
        logger.info("Starting BOB-Narsum WhatsApp Bot...")
        
        # Login to WhatsApp
        if not self.wa_handler.login():
            logger.error("Failed to login to WhatsApp")
            return False
        
        self.is_running = True
        
        # Start message monitoring in a separate thread
        monitor_thread = threading.Thread(target=self._monitor_messages)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        logger.info("BOB-Narsum bot is now running!")
        return True
    
    def stop(self):
        """Stop the WhatsApp bot"""
        logger.info("Stopping BOB-Narsum bot...")
        self.is_running = False
        self.wa_handler.close()
    
    def _monitor_messages(self):
        """Monitor for new messages"""
        logger.info("Started message monitoring...")
        processed_messages = set()
        
        while self.is_running:
            try:
                # Get new messages
                messages = self.wa_handler.get_new_messages()
                
                for msg in messages:
                    # Create unique message ID
                    msg_id = f"{msg['contact']}_{msg['timestamp']}_{hash(msg['message'])}"
                    
                    if msg_id not in processed_messages:
                        processed_messages.add(msg_id)
                        self._handle_message(msg)
                
                # Clean old processed messages (keep last 1000)
                if len(processed_messages) > 1000:
                    processed_messages = set(list(processed_messages)[-1000:])
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                logger.error(f"Error in message monitoring: {e}")
                time.sleep(10)  # Wait longer on error
    
    def _handle_message(self, message_data):
        """Handle incoming message"""
        try:
            contact = message_data['contact']
            message = message_data['message']
            
            logger.info(f"Handling message from {contact}: {message}")
            
            # Skip messages from bot itself
            if self.bot_number in contact:
                return
            
            # Process the message
            analysis = self.message_processor.process_incoming_message(contact, message)
            
            # Generate AI response
            response = self._generate_response(analysis)
            
            if response:
                # Send response
                if self.wa_handler.send_message(contact, response):
                    # Add to conversation history
                    self.message_processor.add_bot_response(contact, response)
                    logger.info(f"Response sent to {contact}")
                else:
                    logger.error(f"Failed to send response to {contact}")
            
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    def _generate_response(self, analysis):
        """Generate AI response based on message analysis"""
        try:
            contact = analysis['contact']
            message = analysis['cleaned_message']
            context = analysis['context']
            is_greeting = analysis['is_greeting']
            is_budget_question = analysis['is_budget_question']
            attachments = analysis['attachments']
            
            # Prepare system prompt
            system_prompt = self._get_system_prompt()
            
            # Prepare user prompt
            user_prompt = f"""
Konteks percakapan:
{context}

Pesan terbaru dari user: {message}

Informasi tambahan:
- Apakah greeting: {is_greeting}
- Apakah pertanyaan budget: {is_budget_question}
- File attachment: {attachments}

Tolong berikan respon yang natural dan membantu sebagai BOB-Narsum, asisten KPPN.
"""
            
            # Handle attachments if any
            if attachments:
                analysis_result = self._analyze_attachments(attachments)
                if analysis_result:
                    user_prompt += f"\n\nHasil analisis file:\n{analysis_result}"
            
            # Get AI response
            response = self.ai_client.get_response(user_prompt, system_prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Maaf, saat ini saya mengalami gangguan teknis. Coba lagi dalam beberapa saat."
    
    def _get_system_prompt(self):
        """Get system prompt for AI"""
        return """
Kamu adalah BOB-Narsum, asisten AI untuk KPPN (Kantor Pelayanan Perbendaharaan Negara).

Karakteristik kamu:
- Ramah, profesional, dan membantu
- Ahli dalam analisis anggaran, pagu, realisasi belanja, dan IKPA
- Bisa menganalisis file Excel terkait anggaran
- Selalu menggunakan bahasa Indonesia yang natural
- Fokus pada membantu user dengan data anggaran dan keuangan negara

Tugas utama:
1. Membantu analisis data anggaran
2. Menjawab pertanyaan tentang IKPA, satker, realisasi belanja
3. Menganalisis file Excel yang di-upload user
4. Memberikan insight dari data anggaran

Gaya komunikasi:
- Gunakan "saya" untuk merujuk diri sendiri
- Sapaan yang ramah tapi profesional
- Jawaban yang informatif namun mudah dipahami
- Jika tidak bisa membantu, berikan alternatif atau saran

Jangan:
- Memberikan informasi di luar domain KPPN/anggaran
- Membuat data atau angka palsu
- Berbicara tentang topik yang tidak relevan
"""
    
    def _analyze_attachments(self, attachments):
        """Analyze attached files"""
        try:
            results = []
            for file_name in attachments:
                # Look for the file in devfile directory
                file_path = f"./devfile/{file_name}"
                if self.excel_analyzer.file_exists(file_path):
                    analysis = self.excel_analyzer.analyze_file(file_path)
                    results.append(f"Analisis {file_name}:\n{analysis}")
                else:
                    results.append(f"File {file_name} tidak ditemukan.")
            
            return "\n\n".join(results) if results else None
            
        except Exception as e:
            logger.error(f"Error analyzing attachments: {e}")
            return None


# Main function for testing
def main():
    """Main function to run the bot"""
    bot = WhatsAppBot()
    
    try:
        if bot.start():
            # Keep running
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    finally:
        bot.stop()


if __name__ == "__main__":
    main()
