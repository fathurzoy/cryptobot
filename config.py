import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram Config
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
    
    # AI APIs (gunakan salah satu)
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    
    # API URLs
    DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
    GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
    
    # CoinGecko Config
    COINGECKO_API_URL = "https://api.coingecko.com/api/v3"
    
    # Trading Parameters
    SYMBOLS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT']
    TIME_INTERVAL = '1h'
    MIN_CONFIDENCE = 70