
"""
Core Business Logic
Integrates all components and implements main business workflows
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from loguru import logger
from datetime import datetime
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Import all necessary modules - fix relative imports
try:
    from whatsapp.handler import WhatsAppHandler
    from whatsapp.message_manager import MessageProcessor
    from ai.response_generator import AIResponseCoordinator
    from analysis.excel_analyzer import ExcelAnalyzer
    from analysis.budget_analytics import BudgetAnalytics
    from utils.config_manager import ConfigManager
    from utils.file_manager import FileManager
except ImportError:
    # Fallback for testing
    try:
        from src.whatsapp.handler import WhatsAppHandler
        from src.whatsapp.message_manager import MessageProcessor
        from src.ai.response_generator import AIResponseCoordinator
        from src.analysis.excel_analyzer import ExcelAnalyzer
        from src.analysis.budget_analytics import BudgetAnalytics
        from src.utils.config_manager import ConfigManager
        from src.utils.file_manager import FileManager
    except ImportError:
        # Create mock classes for testing
        class WhatsAppHandler:
            def __init__(self): pass
        class MessageProcessor:
            def __init__(self): pass
        class AIResponseCoordinator:
            def __init__(self): pass
        class ExcelAnalyzer:
            def __init__(self): pass
        class BudgetAnalytics:
            def __init__(self): pass
        class ConfigManager:
            def __init__(self): 
                self.config = {}
            def load_config(self):
                return {}
        class FileManager:
            def __init__(self): pass


class BOBNarsumCore:
    """
    Core business logic coordinator for BOB-Narsum
    Integrates WhatsApp, AI, and Analysis components
    """
    
    def __init__(self, config_path: str = None):
        # Initialize configuration
        self.config = ConfigManager(config_path)
        
        # Initialize components
        self.whatsapp_handler = WhatsAppHandler(self.config.get('whatsapp.session_path'))
        self.message_processor = MessageProcessor()
        self.ai_coordinator = AIResponseCoordinator()
        self.excel_analyzer = ExcelAnalyzer(self.config.get('files.devfile_path'))
        self.budget_analytics = BudgetAnalytics()
        self.file_manager = FileManager(self.config.get('files.upload_folder'))
        
        # Runtime state
        self.is_running = False
        self.processed_messages = set()
        self.analysis_cache = {}
        
        # Business configuration
        self.bot_number = self.config.get('bot.number')
        self.bot_name = self.config.get('bot.name')
        
        logger.info(f"BOB-Narsum Core initialized - {self.bot_name} ({self.bot_number})")
    
    async def start_service(self) -> bool:
        """Start the BOB-Narsum service"""
        try:
            logger.info("[SERVICE] Starting BOB-Narsum service...")

            # Login to WhatsApp
            logger.info("[SERVICE] Logging in to WhatsApp Web...")
            login_result = self.whatsapp_handler.login()
            logger.info(f"[SERVICE] Login result: {login_result}")
            if not login_result:
                logger.error("[SERVICE] Failed to login to WhatsApp Web")
                return False

            # Pre-load available analysis files
            logger.info("[SERVICE] Pre-loading available analysis files...")
            await self._load_available_files()

            # Start message monitoring
            logger.info("[SERVICE] Starting message monitoring...")
            self.is_running = True
            await self._start_message_monitoring()

            logger.info("[SERVICE] BOB-Narsum service started successfully!")
            return True

        except Exception as e:
            logger.error(f"[SERVICE] Failed to start BOB-Narsum service: {e}")
            return False
    
    async def stop_service(self):
        """Stop the BOB-Narsum service"""
        logger.info("Stopping BOB-Narsum service...")
        self.is_running = False
        
        # Close WhatsApp connection
        self.whatsapp_handler.close()
        
        logger.info("BOB-Narsum service stopped")
    
    async def _start_message_monitoring(self):
        """Start monitoring WhatsApp messages"""
        logger.info("Starting message monitoring...")
        
        while self.is_running:
            try:
                # Get new messages
                messages = self.whatsapp_handler.get_new_messages()
                
                # Process each message
                for message_data in messages:
                    await self._process_incoming_message(message_data)
                
                # Wait before next check
                await asyncio.sleep(self.config.get('monitoring.check_interval', 5))
                
            except Exception as e:
                logger.error(f"Error in message monitoring: {e}")
                await asyncio.sleep(10)  # Wait longer on error
    
    async def _process_incoming_message(self, message_data: Dict[str, Any]):
        """Process a single incoming message"""
        try:
            contact = message_data['contact']
            message = message_data['message']
            timestamp = message_data['timestamp']
            
            # Create unique message ID
            msg_id = f"{contact}_{timestamp}_{hash(message)}"
            
            # Skip if already processed
            if msg_id in self.processed_messages:
                return
            
            # Skip messages from bot itself
            if self.bot_number in contact:
                return
            
            self.processed_messages.add(msg_id)
            logger.info(f"Processing message from {contact}: {message[:100]}...")
            
            # Process the message
            analysis = self.message_processor.process_incoming_message(contact, message)
            
            # Handle the message based on its content
            response = await self._handle_message_content(contact, analysis)
            
            if response:
                # Send response
                if self.whatsapp_handler.send_message(contact, response):
                    # Record bot response
                    self.message_processor.add_bot_response(contact, response)
                    logger.info(f"Response sent to {contact}")
                else:
                    logger.error(f"Failed to send response to {contact}")
            
            # Clean old processed messages periodically
            if len(self.processed_messages) > 1000:
                self.processed_messages = set(list(self.processed_messages)[-1000:])
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
    
    async def _handle_message_content(self, contact: str, analysis: Dict[str, Any]) -> Optional[str]:
        """Handle message content and generate appropriate response"""
        try:
            message = analysis['cleaned_message']
            attachments = analysis['attachments']
            is_greeting = analysis['is_greeting']
            is_budget_question = analysis['is_budget_question']
            context = analysis['context']
            
            # Handle file attachments first
            analysis_data = None
            if attachments:
                analysis_data = await self._process_attachments(attachments)
                
                # If user just sent files, acknowledge receipt
                if not is_budget_question and len(message.split()) < 10:
                    return await self._generate_file_acknowledgment(attachments, analysis_data)
            
            # Handle greetings
            if is_greeting and not is_budget_question:
                return await self._generate_greeting_response(contact, context)
            
            # Handle budget questions with data
            if is_budget_question and (analysis_data or self._has_cached_analysis()):
                return await self._handle_budget_analysis_question(
                    contact, message, analysis_data or self._get_cached_analysis(), context
                )
            
            # Handle general budget questions without specific data
            if is_budget_question:
                return await self._handle_general_budget_question(contact, message, context)
            
            # Handle general conversation
            return await self._handle_general_conversation(contact, message, context)
            
        except Exception as e:
            logger.error(f"Error handling message content: {e}")
            return "Maaf, terjadi kesalahan teknis. Silakan coba lagi dalam beberapa saat."
    
    async def _process_attachments(self, attachments: List[str]) -> Optional[str]:
        """Process attached files and return analysis results"""
        try:
            analysis_results = []
            
            for attachment in attachments:
                # Check if file exists in devfile directory
                file_path = Path(self.config.get('files.devfile_path')) / attachment
                
                if self.excel_analyzer.file_exists(file_path):
                    logger.info(f"Analyzing attachment: {attachment}")
                    
                    # Perform analysis
                    analysis_result = self.excel_analyzer.analyze_file(file_path)
                    analysis_results.append(f"📄 {attachment}:\n{analysis_result}")
                    
                    # Cache the analysis
                    self.analysis_cache[attachment] = {
                        'result': analysis_result,
                        'timestamp': datetime.now(),
                        'file_path': str(file_path)
                    }
                else:
                    analysis_results.append(f"❌ File {attachment} tidak ditemukan di sistem.")
            
            return "\n\n".join(analysis_results) if analysis_results else None
            
        except Exception as e:
            logger.error(f"Error processing attachments: {e}")
            return None
    
    async def _generate_file_acknowledgment(self, attachments: List[str], analysis_data: str) -> str:
        """Generate acknowledgment for received files"""
        file_list = ", ".join(attachments)
        
        if analysis_data:
            return f"Terima kasih! Saya telah menerima dan menganalisis file: {file_list}. " \
                   f"File-file ini sekarang menjadi referensi saya. Apa yang ingin Anda ketahui dari data ini?"
        else:
            return f"Saya telah menerima file: {file_list}, namun ada kendala dalam menganalisis beberapa file. " \
                   f"Pastikan file dalam format Excel (.xlsx) dan berisi data anggaran yang valid."
    
    async def _generate_greeting_response(self, contact: str, context: str) -> str:
        """Generate greeting response"""
        # Use AI to generate personalized greeting
        conversation_history = self.message_processor.message_manager.get_conversation_context(contact)
        
        return self.ai_coordinator.get_ai_response(
            contact=contact,
            message="Halo",
            conversation_history=conversation_history,
            analysis_data=None,
            attachments=None
        )
    
    async def _handle_budget_analysis_question(self, contact: str, message: str, 
                                             analysis_data: str, context: str) -> str:
        """Handle specific budget analysis questions"""
        conversation_history = self.message_processor.message_manager.get_conversation_context(contact)
        
        # Generate AI response with analysis data
        response = self.ai_coordinator.get_ai_response(
            contact=contact,
            message=message,
            conversation_history=conversation_history,
            analysis_data=analysis_data,
            attachments=None
        )
        
        return response
    
    async def _handle_general_budget_question(self, contact: str, message: str, context: str) -> str:
        """Handle general budget questions without specific data"""
        # Check if we have cached analysis
        if self.analysis_cache:
            available_files = list(self.analysis_cache.keys())
            return f"Saya dapat membantu analisis anggaran. Saat ini saya memiliki data dari file: {', '.join(available_files)}. " \
                   f"Silakan kirim file Excel yang ingin dianalisis atau tanyakan tentang data yang sudah tersedia."
        else:
            return "Untuk analisis anggaran, saya perlu file data dalam format Excel. " \
                   f"Silakan kirim file IKPA, Pagu dan Realisasi, atau file anggaran lainnya yang ingin dianalisis."
    
    async def _handle_general_conversation(self, contact: str, message: str, context: str) -> str:
        """Handle general conversation"""
        conversation_history = self.message_processor.message_manager.get_conversation_context(contact)
        
        return self.ai_coordinator.get_ai_response(
            contact=contact,
            message=message,
            conversation_history=conversation_history,
            analysis_data=None,
            attachments=None
        )
    
    def _has_cached_analysis(self) -> bool:
        """Check if there's cached analysis data"""
        return bool(self.analysis_cache)
    
    def _get_cached_analysis(self) -> str:
        """Get summary of cached analysis"""
        if not self.analysis_cache:
            return None
        
        summaries = []
        for filename, cache_data in self.analysis_cache.items():
            summaries.append(f"File: {filename}\n{cache_data['result'][:500]}...")
        
        return "\n\n".join(summaries)
    
    async def _load_available_files(self):
        """Pre-load and analyze available files in devfile directory"""
        try:
            devfile_path = Path(self.config.get('files.devfile_path'))
            
            if not devfile_path.exists():
                logger.warning(f"Devfile directory not found: {devfile_path}")
                return
            
            # Look for Excel files
            excel_files = []
            for ext in ['.xlsx', '.xls']:
                excel_files.extend(devfile_path.glob(f'*{ext}'))
            
            logger.info(f"Found {len(excel_files)} Excel files to pre-analyze")
            
            for file_path in excel_files[:5]:  # Limit to first 5 files
                try:
                    analysis_result = self.excel_analyzer.analyze_file(file_path)
                    self.analysis_cache[file_path.name] = {
                        'result': analysis_result,
                        'timestamp': datetime.now(),
                        'file_path': str(file_path)
                    }
                    logger.info(f"Pre-analyzed: {file_path.name}")
                except Exception as e:
                    logger.warning(f"Could not pre-analyze {file_path.name}: {e}")
            
        except Exception as e:
            logger.error(f"Error loading available files: {e}")
    
    async def process_manual_query(self, contact: str, query: str) -> str:
        """Process a manual query (for testing/debugging)"""
        """Process manual query for testing purposes"""
        fake_message_data = {
            'contact': contact,
            'message': query,
            'timestamp': time.time()
        }
        
        analysis = self.message_processor.process_incoming_message(contact, query)
        response = await self._handle_message_content(contact, analysis)
        
        if response:
            self.message_processor.add_bot_response(contact, response)
        
        return response or "Tidak ada respons yang dihasilkan."
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            'is_running': self.is_running,
            'whatsapp_connected': self.whatsapp_handler.is_logged_in,
            'cached_files': len(self.analysis_cache),
            'processed_messages_count': len(self.processed_messages),
            'available_files': list(self.analysis_cache.keys()),
            'bot_info': {
                'name': self.bot_name,
                'number': self.bot_number
            },
            'uptime': datetime.now().isoformat()
        }


# Service Manager
class BOBNarsumService:
    """Service manager for BOB-Narsum bot"""
    
    def __init__(self, config_path: str = None):
        self.core = BOBNarsumCore(config_path)
        self.is_service_running = False
    
    async def start(self):
        """Start the service"""
        try:
            logger.info("Starting BOB-Narsum service...")
            
            if await self.core.start_service():
                self.is_service_running = True
                logger.info("BOB-Narsum service is now running!")
                return True
            else:
                logger.error("Failed to start BOB-Narsum service")
                return False
                
        except Exception as e:
            logger.error(f"Error starting service: {e}")
            return False
    
    async def stop(self):
        """Stop the service"""
        logger.info("Stopping BOB-Narsum service...")
        self.is_service_running = False
        await self.core.stop_service()
        logger.info("BOB-Narsum service stopped")
    
    async def restart(self):
        """Restart the service"""
        await self.stop()
        await asyncio.sleep(2)
        return await self.start()
    
    def get_status(self) -> Dict[str, Any]:
        """Get service status"""
        status = self.core.get_system_status()
        status['service_running'] = self.is_service_running
        return status
    
    async def test_query(self, contact: str, query: str) -> str:
        """Test a query manually"""
        return await self.core.process_manual_query(contact, query)


# Alias for backward compatibility with entry point
BOBNarsumBot = BOBNarsumService


# Main function for running the service
async def main():
    """Main function to run BOB-Narsum"""
    service = BOBNarsumService()
    
    try:
        # Start the service
        if await service.start():
            logger.info("BOB-Narsum is now running. Press Ctrl+C to stop.")
            
            # Keep running until interrupted
            while service.is_service_running:
                await asyncio.sleep(1)
        else:
            logger.error("Failed to start BOB-Narsum service")
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        await service.stop()



if __name__ == "__main__":
    asyncio.run(main())

# Alias for backward compatibility with entry point
BOBNarsumBot = BOBNarsumService
