import requests
import json
from config import Config

class DeepSeekAI:
    def __init__(self):
        self.api_key = Config.DEEPSEEK_API_KEY
        self.api_url = Config.DEEPSEEK_API_URL
        
    def get_trading_signal(self, symbol, price_data):
        """Mendapatkan sinyal trading dari DeepSeek AI"""
        
        prompt = f"""
        ANALISIS CRYPTO - {symbol}
        
        DATA TEKNIKAL:
        - Harga Saat Ini: ${price_data['close']:,.2f}
        - High 24h: ${price_data['high']:,.2f}
        - Low 24h: ${price_data['low']:,.2f}
        - Volume 24h: ${price_data['volume']:,.0f}
        - Market Cap: ${price_data['market_cap']:,.0f}
        - Perubahan 24h: {price_data['change_24h']:.2f}%
        - Perubahan 7h: {price_data['change_7d']:.2f}%
        - SMA 20: ${price_data['sma_20']:,.2f}
        - SMA 50: ${price_data['sma_50']:,.2f}
        
        INDIKATOR TEKNIKAL:
        - Trend: {"BULLISH" if price_data['sma_20'] > price_data['sma_50'] else "BEARISH"}
        - Momentum: {"POSITIVE" if price_data['change_24h'] > 0 else "NEGATIVE"}
        
        Berikan sinyal trading dalam format JSON TANPA formatting:
        {{"signal": "BUY/SELL/HOLD", "confidence": "0-100", "reason": "analisis teknis singkat", "target_price": "harga target", "stop_loss": "harga stop loss"}}
        
        Hanya kembalikan JSON, tanpa penjelasan tambahan.
        """
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 500
        }
        
        try:
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            signal_text = result['choices'][0]['message']['content'].strip()
            
            # Clean response dan parse JSON
            signal_text = signal_text.replace('```json', '').replace('```', '').strip()
            signal_data = json.loads(signal_text)
            
            print(f"✅ AI Signal for {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
            return signal_data
            
        except Exception as e:
            print(f"❌ Error getting signal from DeepSeek: {e}")
            return None