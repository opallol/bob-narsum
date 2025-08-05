"""
Configuration Manager
Handles configuration loading and management for BOB-Narsum
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, Optional, Union, List
from dotenv import load_dotenv
from loguru import logger


class ConfigManager:
    """Configuration manager for BOB-Narsum application"""
    
    def __init__(self, config_path: Optional[str] = None):
        # Load environment variables
        load_dotenv()
        
        # Default configuration
        self.config = self._get_default_config()
        
        # Load custom configuration if provided
        if config_path:
            self._load_config_file(config_path)
        
        # Override with environment variables
        self._load_from_environment()
        
        logger.info("Configuration loaded successfully")
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'bot': {
                'name': 'BOB-Narsum',
                'number': '6289611155155',
                'description': 'AI Assistant for KPPN Budget Analysis'
            },
            'ai': {
                'api_key': None,
                'model_name': 'deepseek-chat',
                'max_tokens': 2048,
                'temperature': 0.7,
                'base_url': 'https://api.deepseek.com/v1'
            },
            'whatsapp': {
                'session_path': './session',
                'headless': False,
                'timeout': 30
            },
            'files': {
                'devfile_path': './devfile',
                'upload_folder': './uploads',
                'max_file_size': '50MB',
                'allowed_extensions': ['xlsx', 'xls', 'csv']
            },
            'monitoring': {
                'check_interval': 5,
                'max_processed_messages': 1000,
                'cache_cleanup_interval': 3600
            },
            'logging': {
                'level': 'INFO',
                'file': './logs/bot.log',
                'rotation': '1 day',
                'retention': '30 days'
            },
            'database': {
                'url': 'sqlite:///bob_narsum.db'
            }
        }
    
    def _load_config_file(self, config_path: str):
        """Load configuration from JSON file"""
        try:
            config_file = Path(config_path)
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                
                # Merge with default config
                self._deep_update(self.config, file_config)
                logger.info(f"Configuration loaded from {config_path}")
            else:
                logger.warning(f"Configuration file not found: {config_path}")
                
        except Exception as e:
            logger.error(f"Error loading configuration file: {e}")
    
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        env_mappings = {
            'DEEPSEEK_API_KEY': 'ai.api_key',
            'WHATSAPP_NUMBER': 'bot.number',
            'BOT_NAME': 'bot.name',
            'MODEL_NAME': 'ai.model_name',
            'MAX_TOKENS': 'ai.max_tokens',
            'TEMPERATURE': 'ai.temperature',
            'WHATSAPP_SESSION_PATH': 'whatsapp.session_path',
            'UPLOAD_FOLDER': 'files.upload_folder',
            'MAX_FILE_SIZE': 'files.max_file_size',
            'LOG_LEVEL': 'logging.level',
            'LOG_FILE': 'logging.file',
            'DATABASE_URL': 'database.url',
            'DEBUG': 'monitoring.debug',
            'DEVELOPMENT': 'monitoring.development'
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                # Convert type if necessary
                if env_var in ['MAX_TOKENS']:
                    env_value = int(env_value)
                elif env_var in ['TEMPERATURE']:
                    env_value = float(env_value)
                elif env_var in ['DEBUG', 'DEVELOPMENT']:
                    env_value = env_value.lower() in ['true', '1', 'yes', 'on']
                
                self._set_nested_value(self.config, config_path, env_value)
        
        logger.info("Environment variables loaded into configuration")
    
    def _deep_update(self, dict1: Dict, dict2: Dict):
        """Deep update dictionary"""
        for key, value in dict2.items():
            if key in dict1 and isinstance(dict1[key], dict) and isinstance(value, dict):
                self._deep_update(dict1[key], value)
            else:
                dict1[key] = value
    
    def _set_nested_value(self, config: Dict, path: str, value: Any):
        """Set nested configuration value using dot notation"""
        keys = path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def get(self, path: str, default: Any = None) -> Any:
        """Get configuration value using dot notation"""
        try:
            keys = path.split('.')
            current = self.config
            
            for key in keys:
                current = current[key]
            
            return current
            
        except (KeyError, TypeError):
            return default
    
    def set(self, path: str, value: Any):
        """Set configuration value using dot notation"""
        self._set_nested_value(self.config, path, value)
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration"""
        return self.config.copy()
    
    def validate_config(self) -> Dict[str, List[str]]:
        """Validate configuration and return any issues"""
        issues = {
            'errors': [],
            'warnings': []
        }
        
        # Check required settings
        required_settings = [
            'ai.api_key',
            'bot.number',
            'whatsapp.session_path',
            'files.devfile_path'
        ]
        
        for setting in required_settings:
            value = self.get(setting)
            if not value:
                issues['errors'].append(f"Required setting missing: {setting}")
        
        # Check API key format
        api_key = self.get('ai.api_key')
        if api_key and not api_key.startswith('sk-'):
            issues['warnings'].append("API key format may be incorrect")
        
        # Check paths exist
        paths_to_check = [
            'whatsapp.session_path',
            'files.devfile_path',
            'files.upload_folder'
        ]
        
        for path_config in paths_to_check:
            path = self.get(path_config)
            if path:
                path_obj = Path(path)
                if not path_obj.exists():
                    try:
                        path_obj.mkdir(parents=True, exist_ok=True)
                        logger.info(f"Created directory: {path}")
                    except Exception as e:
                        issues['warnings'].append(f"Cannot create directory {path}: {e}")
        
        # Check numeric values
        numeric_checks = {
            'ai.max_tokens': (1, 8192),
            'ai.temperature': (0.0, 2.0),
            'monitoring.check_interval': (1, 300)
        }
        
        for setting, (min_val, max_val) in numeric_checks.items():
            value = self.get(setting)
            if value is not None:
                try:
                    num_value = float(value)
                    if not (min_val <= num_value <= max_val):
                        issues['warnings'].append(
                            f"{setting} value {num_value} is outside recommended range [{min_val}, {max_val}]"
                        )
                except (ValueError, TypeError):
                    issues['errors'].append(f"{setting} must be a number")
        
        return issues
    
    def save_config(self, output_path: str):
        """Save current configuration to file"""
        try:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Configuration saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
    
    def get_summary(self) -> str:
        """Get configuration summary for logging"""
        summary_lines = [
            "BOB-Narsum Configuration Summary:",
            f"  Bot Name: {self.get('bot.name')}",
            f"  Bot Number: {self.get('bot.number')}",
            f"  AI Model: {self.get('ai.model_name')}",
            f"  Session Path: {self.get('whatsapp.session_path')}",
            f"  Data Path: {self.get('files.devfile_path')}",
            f"  Log Level: {self.get('logging.level')}",
            f"  Check Interval: {self.get('monitoring.check_interval')}s"
        ]
        
        return "\n".join(summary_lines)


# Test function
def test_config_manager():
    """Test configuration manager functionality"""
    config = ConfigManager()
    
    print("=== Configuration Test ===")
    print(config.get_summary())
    print()
    
    # Test getting values
    print("Bot name:", config.get('bot.name'))
    print("AI model:", config.get('ai.model_name'))
    print("Non-existent key:", config.get('non.existent.key', 'default_value'))
    print()
    
    # Test setting values
    config.set('test.value', 'test_data')
    print("Test value:", config.get('test.value'))
    print()
    
    # Test validation
    issues = config.validate_config()
    print("Validation issues:")
    print(f"  Errors: {len(issues['errors'])}")
    print(f"  Warnings: {len(issues['warnings'])}")
    
    for error in issues['errors']:
        print(f"    ERROR: {error}")
    for warning in issues['warnings']:
        print(f"    WARNING: {warning}")


if __name__ == "__main__":
    test_config_manager()
