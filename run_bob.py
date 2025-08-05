#!/usr/bin/env python3
"""
BOB-Narsum Main Runner
Starts the WhatsApp AI Agent for KPPN budget analysis
"""

import asyncio
import sys
import os
from pathlib import Path
from loguru import logger
import signal

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Configure logging
logger.remove()
logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")
logger.add("logs/bob_narsum.log", rotation="100 MB", retention="7 days", format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}")

class BOBNarsumRunner:
    """Main application runner"""
    
    def __init__(self):
        self.running = False
        self.bot = None
        
    def setup_signal_handlers(self):
        """Setup graceful shutdown handlers"""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, shutting down gracefully...")
            self.running = False
            
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def start_bot(self):
        """Start the BOB-Narsum bot"""
        try:
            # Import and initialize bot
            from core.business_logic import BOBNarsumBot
            
            logger.info("🚀 Starting BOB-Narsum WhatsApp AI Agent...")
            
            self.bot = BOBNarsumBot()
            logger.info("✅ Bot initialized successfully")
            
            # Start the bot
            await self.bot.start()
            logger.info("✅ Bot services started")
            
            self.running = True
            
            # Keep running until signal received
            while self.running:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            raise
        finally:
            if self.bot:
                await self.bot.stop()
                logger.info("Bot stopped")
    
    def check_environment(self):
        """Check if environment is properly configured"""
        logger.info("🔍 Checking environment...")
        
        # Check .env file
        env_file = Path(".env")
        if not env_file.exists():
            logger.error("❌ .env file not found!")
            return False
        
        # Check required environment variables
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = ["DEEPSEEK_API_KEY", "WHATSAPP_NUMBER", "BOT_NAME"]
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            logger.error(f"❌ Missing required environment variables: {missing_vars}")
            return False
        
        logger.info("✅ Environment configuration OK")
        return True
    
    def check_directories(self):
        """Check if required directories exist"""
        logger.info("📁 Checking directories...")
        
        required_dirs = ["logs", "session", "uploads", "devfile"]
        
        for dir_name in required_dirs:
            dir_path = Path(dir_name)
            if not dir_path.exists():
                logger.info(f"Creating directory: {dir_path}")
                dir_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("✅ Directory structure OK")
        return True
    
    def run_pre_flight_checks(self):
        """Run all pre-flight checks"""
        logger.info("🛫 Running pre-flight checks...")
        
        checks = [
            ("Environment", self.check_environment),
            ("Directories", self.check_directories)
        ]
        
        for check_name, check_func in checks:
            if not check_func():
                logger.error(f"❌ Pre-flight check failed: {check_name}")
                return False
        
        logger.info("✅ All pre-flight checks passed!")
        return True

async def main():
    """Main entry point"""
    runner = BOBNarsumRunner()
    
    try:
        # Setup signal handlers
        runner.setup_signal_handlers()
        
        # Run pre-flight checks
        if not runner.run_pre_flight_checks():
            logger.error("❌ Pre-flight checks failed. Exiting.")
            sys.exit(1)
        
        # Start the bot
        logger.info("🤖 BOB-Narsum starting...")
        await runner.start_bot()
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)
    
    logger.info("👋 BOB-Narsum stopped. Goodbye!")

if __name__ == "__main__":
    print("🤖 BOB-Narsum WhatsApp AI Agent")
    print("=" * 50)
    print("KPPN Budget Analysis Assistant")
    print("Developed for KPPN Balige")
    print("=" * 50)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
