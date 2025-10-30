import os
import sys
import time
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from groq_handler import GroqAI
from data_collector_fixed import FixedCryptoData
from telegram_bot import TelegramNotifier

class PythonAnywhereBot:
    def __init__(self):
        self.ai_handler = GroqAI()
        self.data_collector = FixedCryptoData()
        self.telegram = TelegramNotifier()
        self.symbols = ['BTCUSDT', 'ETHUSDT']  # Hanya 2 coins utama
        self.analysis_count = 0  # ✅ INI YANG DITAMBAHIN!
        
    def run_single_analysis(self):
        """Run analisis dengan rate limit protection"""
        print(f"\n🚀 Analysis #{self.analysis_count} at {datetime.now()}")
        self.analysis_count += 1
        
        signals_sent = 0
        
        # TEST: Send test signal only first time
        if self.analysis_count == 1:
            print("🧪 Sending test signal...")
            test_price_data = {
                'close': 50000.00,
                'high': 51000.00, 
                'low': 49000.00,
                'volume': 25000000000,
                'market_cap': 1000000000000,
                'change_24h': 2.5,
                'sma_20': 49500.00,
                'sma_50': 48000.00,
                'timestamp': datetime.now()
            }
            test_signal = {
                "signal": "BUY",
                "confidence": "95",
                "reason": "TEST - Bot is running on PythonAnywhere",
                "target_price": "55000",
                "stop_loss": "45000"
            }
            
            if self.telegram.send_signal_sync("BOT-TEST", test_signal, test_price_data):
                print("✅ Test signal sent!")
                signals_sent += 1
            else:
                print("❌ Failed to send test signal!")
        
        try:
            for symbol in self.symbols:
                print(f"📊 Analyzing {symbol}...")
                
                price_data = self.data_collector.get_price_data(symbol)
                if not price_data:
                    print(f"❌ Skipping {symbol} - no price data")
                    continue
                
                signal_data = self.ai_handler.get_trading_signal(symbol, price_data)
                if not signal_data:
                    signal_data = self.get_fallback_signal(price_data)
                
                print(f"🎯 {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                # Hanya kirim sinyal kuat untuk hemat API calls
                if signal_data['signal'] in ['BUY', 'SELL'] and float(signal_data['confidence']) > 75:
                    print(f"📢 Sending strong signal: {symbol}")
                    if self.telegram.send_signal_sync(symbol, signal_data, price_data):
                        signals_sent += 1
                        print(f"✅ Signal sent for {symbol}")
                    else:
                        print(f"❌ Failed to send signal for {symbol}")
                else:
                    print(f"⏸️  Signal too weak, skipping Telegram: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                # Delay lebih lama antara coins
                time.sleep(5)
                
            print(f"✅ Analysis completed. Signals sent: {signals_sent}")
            
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            self.send_error_notification(str(e))
            
    def send_error_notification(self, error_msg):
        """Kirim notifikasi error ke Telegram"""
        try:
            self.telegram.bot.send_message(
                chat_id=self.telegram.chat_id,
                text=f"🤖 Bot Error:\n{error_msg}"
            )
        except:
            pass
            
    def get_fallback_signal(self, price_data):
        """Fallback logic"""
        change_24h = price_data['change_24h']
        current_price = price_data['close']
        
        if change_24h > 8:  # Higher threshold
            signal, confidence = "BUY", 80
        elif change_24h < -8:
            signal, confidence = "SELL", 80
        else:
            signal, confidence = "HOLD", 50  # Lower confidence for holds
            
        return {
            "signal": signal,
            "confidence": str(confidence),
            "reason": f"24h change: {change_24h:.2f}%",
            "target_price": str(round(current_price * 1.08, 2)),
            "stop_loss": str(round(current_price * 0.92, 2))
        }

if __name__ == "__main__":
    bot = PythonAnywhereBot()
    bot.run_single_analysis()