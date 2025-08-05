"""
WhatsApp Web Handler
Handles WhatsApp Web integration using Selenium
"""

import os
import time
import qrcode
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from loguru import logger
import json
from pathlib import Path


class WhatsAppHandler:
    def __init__(self, session_path="./session"):
        self.session_path = Path(session_path)
        self.session_path.mkdir(exist_ok=True)
        self.driver = None
        self.is_logged_in = False
        
    def setup_driver(self):
        """Setup Chrome driver with appropriate options"""
        chrome_options = Options()
        chrome_options.add_argument(f"--user-data-dir={self.session_path}")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Uncomment for headless mode (production)
        # chrome_options.add_argument("--headless")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def login(self):
        """Login to WhatsApp Web"""
        try:
            logger.info("[LOGIN] Setting up Chrome driver...")
            self.setup_driver()
            logger.info("[LOGIN] Opening WhatsApp Web...")
            self.driver.get("https://web.whatsapp.com")

            # Wait for login or QR code
            try:
                logger.info("[LOGIN] Checking if already logged in...")
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//div[@data-testid='chat-list']"))
                )
                logger.info("[LOGIN] Already logged in to WhatsApp Web")
                self.is_logged_in = True
                return True

            except TimeoutException:
                logger.info("[LOGIN] QR Code scan required. Waiting for scan...")
                qr_code_element = WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.XPATH, "//canvas"))
                )
                logger.info("[LOGIN] QR code displayed. Please scan with your phone.")

                # Wait for login after QR scan
                WebDriverWait(self.driver, 60).until(
                    EC.presence_of_element_located((By.XPATH, "//div[@data-testid='chat-list']"))
                )
                logger.info("[LOGIN] Successfully logged in to WhatsApp Web")
                self.is_logged_in = True
                return True

        except Exception as e:
            logger.error(f"[LOGIN] Login failed: {e}")
            return False
    
    def send_message(self, phone_number, message):
        """Send message to a specific phone number"""
        try:
            if not self.is_logged_in:
                logger.error("Not logged in to WhatsApp")
                return False
                
            # Format phone number (remove + and spaces)
            phone = phone_number.replace("+", "").replace(" ", "")
            
            # Open chat with the number
            chat_url = f"https://web.whatsapp.com/send?phone={phone}"
            self.driver.get(chat_url)
            
            # Wait for chat to load
            time.sleep(3)
            
            # Find and click message input
            message_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@data-testid='conversation-compose-box-input']"))
            )
            
            message_input.send_keys(message)
            
            # Send message
            send_button = self.driver.find_element(By.XPATH, "//span[@data-testid='send']")
            send_button.click()
            
            logger.info(f"Message sent to {phone_number}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            return False
    
    def get_new_messages(self):
        """Get recent messages from all visible chats (not just unread)"""
        try:
            if not self.is_logged_in:
                return []

            # Go to main chat list
            self.driver.get("https://web.whatsapp.com")
            time.sleep(2)

            new_messages = []

            # Find all visible chats in the chat list
            chat_list = self.driver.find_elements(By.XPATH, "//div[@data-testid='cell-frame-container']")

            for chat in chat_list[:10]:  # Limit to first 10 chats for performance
                try:
                    chat.click()
                    time.sleep(1)

                    # Get contact name/number
                    contact_element = self.driver.find_element(By.XPATH, "//header//span[@title]")
                    contact = contact_element.get_attribute("title")

                    # Get messages
                    messages = self.driver.find_elements(By.XPATH, "//div[@data-testid='msg-container']")

                    for msg in messages[-3:]:  # Get last 3 messages per chat
                        try:
                            message_text = msg.find_element(By.XPATH, ".//span[contains(@class, 'copyable-text')]").text
                            new_messages.append({
                                'contact': contact,
                                'message': message_text,
                                'timestamp': time.time()
                            })
                        except Exception:
                            continue

                except Exception as e:
                    logger.error(f"Error processing chat: {e}")
                    continue

            return new_messages

        except Exception as e:
            logger.error(f"Failed to get new messages: {e}")
            return []
    
    def close(self):
        """Close the WhatsApp session"""
        if self.driver:
            self.driver.quit()
            logger.info("WhatsApp session closed")


# Test function
def test_whatsapp():
    """Test WhatsApp functionality"""
    wa = WhatsAppHandler()
    
    if wa.login():
        # Test sending message
        test_message = "Hello! This is BOB-Narsum test message."
        wa.send_message("6289508592525", test_message)
        
        # Test getting messages
        messages = wa.get_new_messages()
        logger.info(f"Found {len(messages)} new messages")
        
    wa.close()


if __name__ == "__main__":
    test_whatsapp()
