"""
Main Application Entry Point
BOB-Narsum WhatsApp AI Agent for KPPN Budget Analysis
"""

import asyncio
import sys
from pathlib import Path
from loguru import logger

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from core.business_logic import BOBNarsumService
from utils.config_manager import ConfigManager
from utils.logger import setup_logger


def main():
    """Main entry point for BOB-Narsum"""
    try:
        # Load configuration
        config = ConfigManager()
        
        # Setup logging
        setup_logger(
            log_level=config.get('logging.level', 'INFO'),
            log_file=config.get('logging.file'),
            rotation=config.get('logging.rotation', '1 day'),
            retention=config.get('logging.retention', '30 days')
        )
        
        logger.info("Starting BOB-Narsum WhatsApp AI Agent")
        logger.info(config.get_summary())
        
        # Validate configuration
        validation_issues = config.validate_config()
        if validation_issues['errors']:
            logger.error("Configuration errors found:")
            for error in validation_issues['errors']:
                logger.error(f"  - {error}")
            logger.error("Please fix configuration errors before starting")
            return 1
        
        if validation_issues['warnings']:
            logger.warning("Configuration warnings:")
            for warning in validation_issues['warnings']:
                logger.warning(f"  - {warning}")
        
        # Start the service
        service = BOBNarsumService()
        
        # Run the async service
        asyncio.run(run_service(service))
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
        return 0
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        return 1


async def run_service(service: BOBNarsumService):
    """Run the BOB-Narsum service"""
    try:
        # Start service
        if await service.start():
            logger.info("BOB-Narsum service started successfully!")
            logger.info("Bot is now monitoring WhatsApp messages...")
            logger.info("Press Ctrl+C to stop")
            
            # Keep running until interrupted
            while service.is_service_running:
                await asyncio.sleep(1)
                
        else:
            logger.error("Failed to start BOB-Narsum service")
            
    except KeyboardInterrupt:
        logger.info("Shutdown signal received")
    except Exception as e:
        logger.error(f"Service error: {e}")
    finally:
        logger.info("Stopping service...")
        await service.stop()
        logger.info("BOB-Narsum service stopped")


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
