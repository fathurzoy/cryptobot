import requests
import json
import re
from config import Config

class GroqAI:
    def __init__(self):
        self.api_key = Config.GROQ_API_KEY  # Ganti dengan Groq API key Anda
        self.api_url = Config.GROQ_API_URL
        
    def clean_currency_value(self, value):
        """Bersihkan nilai currency dari simbol $ dan koma"""
        if not value or value == '':
            return "0"
        
        # Hapus simbol $, koma, dan spasi
        cleaned = str(value).replace('$', '').replace(',', '').replace(' ', '').strip()
        
        # Jika kosong setelah dibersihkan, return "0"
        if cleaned == '':
            return "0"
            
        return cleaned
        
    def get_trading_signal(self, symbol, price_data):
        """Mendapatkan sinyal trading dari Groq AI dengan parsing yang lebih robust"""
        
        prompt = f"""
        ANALISIS CRYPTO - {symbol}
        
        DATA TEKNIKAL:
        - Harga Saat Ini: ${price_data['close']:,.2f}
        - High 24h: ${price_data['high']:,.2f}
        - Low 24h: ${price_data['low']:,.2f}
        - Volume 24h: ${price_data['volume']:,.0f}
        - Market Cap: ${price_data['market_cap']:,.0f}
        - Perubahan 24h: {price_data['change_24h']:.2f}%
        - SMA 20: ${price_data['sma_20']:,.2f}
        - SMA 50: ${price_data['sma_50']:,.2f}
        
        INSTRUKSI:
        1. Berikan sinyal: BUY/SELL/HOLD
        2. Confidence: 0-100 (angka saja)
        3. Reason: analisis teknis singkat
        4. Target Price: angka saja tanpa simbol $ (contoh: 120000 bukan $120,000)
        5. Stop Loss: angka saja tanpa simbol $ (contoh: 100000 bukan $100,000)
        
        Format response HARUS JSON saja:
        {{"signal": "BUY/SELL/HOLD", "confidence": "80", "reason": "analisis teknis", "target_price": "120000", "stop_loss": "100000"}}
        
        Hanya kembalikan JSON, tanpa teks lain.
        """
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": "llama-3.1-8b-instant",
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
            
            print(f"📝 Raw AI Response: {signal_text}")
            
            # Clean response dan parse JSON
            signal_text = signal_text.replace('```json', '').replace('```', '').strip()
            
            # Extract JSON dari text jika ada teks lain
            json_match = re.search(r'\{.*\}', signal_text)
            if json_match:
                signal_text = json_match.group()
            
            signal_data = json.loads(signal_text)
            
            # Clean dan validate semua values
            signal_data['target_price'] = self.clean_currency_value(signal_data.get('target_price', '0'))
            signal_data['stop_loss'] = self.clean_currency_value(signal_data.get('stop_loss', '0'))
            signal_data['confidence'] = str(signal_data.get('confidence', '50'))
            
            # Default values jika kosong
            if not signal_data.get('reason') or signal_data['reason'] == '':
                signal_data['reason'] = "Technical analysis based on price movement and indicators"
            
            print(f"✅ Groq AI Signal for {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
            return signal_data
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"📝 Problematic response: {signal_text}")
            return self.get_fallback_signal(price_data)
        except Exception as e:
            print(f"❌ Error getting signal from Groq: {e}")
            return self.get_fallback_signal(price_data)
    
    def get_fallback_signal(self, price_data):
        """Fallback signal jika AI error"""
        change_24h = price_data['change_24h']
        current_price = price_data['close']
        
        if change_24h > 5:
            signal = "BUY"
            confidence = 75
            reason = "Strong upward momentum (24h change +{:.2f}%)".format(change_24h)
        elif change_24h < -5:
            signal = "SELL" 
            confidence = 75
            reason = "Strong downward momentum (24h change {:.2f}%)".format(change_24h)
        else:
            signal = "HOLD"
            confidence = 60
            reason = "Sideways movement (24h change {:.2f}%)".format(change_24h)
            
        return {
            "signal": signal,
            "confidence": str(confidence),
            "reason": reason,
            "target_price": str(round(current_price * 1.05, 2)),
            "stop_loss": str(round(current_price * 0.95, 2))
        }
