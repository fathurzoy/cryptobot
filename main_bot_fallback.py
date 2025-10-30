import time
import schedule
from datetime import datetime
from config import Config
from groq_handler import GroqAI
from data_collector_fixed import FixedCryptoData
from telegram_bot import TelegramNotifier

class FallbackTradingBot:
    def __init__(self):
        self.ai_handler = GroqAI()
        self.data_collector = FixedCryptoData()
        self.telegram = TelegramNotifier()
        self.symbols = Config.SYMBOLS
        
    def validate_signal_data(self, signal_data):
        """Validasi dan clean signal data"""
        required_fields = ['signal', 'confidence', 'reason', 'target_price', 'stop_loss']
        
        for field in required_fields:
            if field not in signal_data or signal_data[field] is None:
                signal_data[field] = ''
        
        # Ensure confidence is string
        signal_data['confidence'] = str(signal_data.get('confidence', '50'))
        
        return signal_data
        
    def analyze_and_signal(self):
        """Analisis dengan fallback systems"""
        print(f"\n🚀 Starting analysis at {datetime.now()}")
        
        signals_sent = 0
        
        # TEST: Force send one signal untuk verify Telegram
        print("🧪 Sending test signal to verify Telegram...")
        test_price_data = {
            'close': 110782.00,
            'high': 112000.00, 
            'low': 109500.00,
            'volume': 25000000000,
            'market_cap': 2180000000000,
            'change_24h': 2.5,
            'sma_20': 109000.00,
            'sma_50': 105000.00,
            'timestamp': datetime.now()
        }
        test_signal = {
            "signal": "BUY",
            "confidence": "95",
            "reason": "TEST SIGNAL - Bot verification and functionality test",
            "target_price": "120000",
            "stop_loss": "100000"
        }
        
        if self.telegram.send_signal_sync("BTCUSDT-TEST", test_signal, test_price_data):
            print("✅ Test signal sent successfully!")
            signals_sent += 1
        else:
            print("❌ Failed to send test signal!")
        
        for symbol in self.symbols:
            try:
                print(f"📊 Analyzing {symbol}...")
                
                # Get price data
                price_data = self.data_collector.get_price_data(symbol)
                if not price_data:
                    print(f"❌ Skipping {symbol} - no price data")
                    continue
                
                # Ensure timestamp is datetime object
                if not hasattr(price_data['timestamp'], 'strftime'):
                    price_data['timestamp'] = datetime.now()
                
                # Get AI signal
                signal_data = self.ai_handler.get_trading_signal(symbol, price_data)
                if not signal_data:
                    print(f"🤖 Using fallback logic for {symbol}")
                    signal_data = self.get_fallback_signal(price_data)
                
                # Validate signal data
                signal_data = self.validate_signal_data(signal_data)
                
                print(f"🎯 Signal for {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                # Kirim SEMUA sinyal untuk testing (temporary)
                if signal_data['signal'] in ['BUY', 'SELL', 'HOLD']:
                    print(f"📢 Sending to Telegram: {symbol} - {signal_data['signal']}")
                    if self.telegram.send_signal_sync(symbol, signal_data, price_data):
                        signals_sent += 1
                        print(f"✅ Successfully sent signal for {symbol}")
                    else:
                        print(f"❌ Failed to send signal for {symbol}")
                
                time.sleep(3)
                
            except Exception as e:
                print(f"❌ Error processing {symbol}: {e}")
                continue
                
        print(f"✅ Analysis completed. Signals sent: {signals_sent}")
        
    def get_fallback_signal(self, price_data):
        """Simple fallback logic ketika AI down"""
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
        
    def run(self):
        print("🤖 Fallback Trading Bot Started!")
        print(f"📊 Monitoring {len(self.symbols)} coins: {', '.join(self.symbols)}")
        print("💰 Using FREE Groq API + Fallback Logic")
        print("⏰ Analysis interval: Every 2 hours")
        
        # Schedule analysis every 2 hours
        schedule.every(2).hours.do(self.analyze_and_signal)
        
        # Run immediately first time
        self.analyze_and_signal()
        
        # Keep running
        while True:
            try:
                schedule.run_pending()
                time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Bot stopped by user")
                break
            except Exception as e:
                print(f"❌ Scheduler error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    bot = FallbackTradingBot()
    bot.run()