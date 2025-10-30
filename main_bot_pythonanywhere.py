import os
import sys
import time
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from groq_handler import GroqAI
from data_collector_pythonanywhere import PythonAnywhereCryptoData  # Gunakan yang baru
from telegram_bot import TelegramNotifier

class PythonAnywhereBot:
    def __init__(self):
        self.ai_handler = GroqAI()
        self.data_collector = PythonAnywhereCryptoData()  # Gunakan data collector baru
        self.telegram = TelegramNotifier()
        self.symbols = ['BTCUSDT', 'ETHUSDT']  # Hanya 2 coins
        self.analysis_count = 0
        
    def run_single_analysis(self):
        """Run analisis yang optimized untuk PythonAnywhere"""
        print(f"\n🚀 Analysis #{self.analysis_count} at {datetime.now()}")
        self.analysis_count += 1
        
        signals_sent = 0
        
        # Test signal hanya di run pertama
        if self.analysis_count == 1:
            print("🧪 Sending test signal...")
            test_success = self.send_test_signal()
            if test_success:
                signals_sent += 1
        
        try:
            for symbol in self.symbols:
                print(f"📊 Analyzing {symbol}...")
                
                price_data = self.data_collector.get_price_data(symbol)
                if not price_data:
                    print(f"❌ Skipping {symbol} - no price data")
                    continue
                
                # Dapatkan sinyal AI
                signal_data = self.ai_handler.get_trading_signal(symbol, price_data)
                if not signal_data:
                    signal_data = self.get_fallback_signal(price_data)
                
                print(f"🎯 {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                # Hanya kirim sinyal kuat
                if signal_data['signal'] in ['BUY', 'SELL'] and float(signal_data['confidence']) > 70:
                    print(f"📢 Sending signal: {symbol}")
                    if self.telegram.send_signal_sync(symbol, signal_data, price_data):
                        signals_sent += 1
                        print(f"✅ Signal sent for {symbol}")
                    else:
                        print(f"❌ Failed to send signal for {symbol}")
                else:
                    print(f"⏸️  Signal too weak: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                time.sleep(8)  # Delay lebih lama
                
            print(f"✅ Analysis completed. Signals sent: {signals_sent}")
            
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            self.send_error_notification(str(e))
    
    def send_test_signal(self):
        """Kirim test signal"""
        try:
            test_price_data = {
                'close': 65000.00,
                'high': 67000.00, 
                'low': 63000.00,
                'volume': 25000000000,
                'market_cap': 1280000000000,
                'change_24h': 2.5,
                'sma_20': 64000.00,
                'sma_50': 62000.00,
                'timestamp': datetime.now()
            }
            test_signal = {
                "signal": "BUY",
                "confidence": "95",
                "reason": "🤖 PythonAnywhere Bot Activated - System Test",
                "target_price": "70000",
                "stop_loss": "60000"
            }
            
            success = self.telegram.send_signal_sync("BOT-ACTIVATED", test_signal, test_price_data)
            if success:
                print("✅ Test signal sent!")
            else:
                print("❌ Failed to send test signal!")
            return success
            
        except Exception as e:
            print(f"❌ Test signal error: {e}")
            return False
            
    def send_error_notification(self, error_msg):
        """Kirim notifikasi error"""
        try:
            self.telegram.bot.send_message(
                chat_id=self.telegram.chat_id,
                text=f"🤖 PythonAnywhere Bot Error:\n{error_msg}"
            )
        except:
            pass
            
    def get_fallback_signal(self, price_data):
        """Fallback signal logic"""
        change_24h = price_data['change_24h']
        current_price = price_data['close']
        
        if change_24h > 7:
            signal, confidence = "BUY", 75
            reason = f"Strong bullish momentum (+{change_24h:.2f}%)"
        elif change_24h < -7:
            signal, confidence = "SELL", 75
            reason = f"Strong bearish momentum ({change_24h:.2f}%)"
        else:
            signal, confidence = "HOLD", 55
            reason = f"Sideways movement ({change_24h:.2f}%)"
            
        return {
            "signal": signal,
            "confidence": str(confidence),
            "reason": reason,
            "target_price": str(round(current_price * 1.07, 2)),
            "stop_loss": str(round(current_price * 0.93, 2))
        }

if __name__ == "__main__":
    bot = PythonAnywhereBot()
    bot.run_single_analysis()