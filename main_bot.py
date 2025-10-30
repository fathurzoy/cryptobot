import time
import schedule
from datetime import datetime
from config import Config
from deepseek_handler import DeepSeekAI
from data_collector import CryptoData
from telegram_bot import TelegramNotifier

class CryptoTradingBot:
    def __init__(self):
        self.deepseek = DeepSeekAI()
        self.data_collector = CryptoData()
        self.telegram = TelegramNotifier()
        self.symbols = Config.SYMBOLS
        
    def analyze_and_signal(self):
        """Analisis semua simbol dan kirim sinyal"""
        print(f"\n🚀 Starting analysis at {datetime.now()}")
        print("=" * 50)
        
        signals_sent = 0
        
        for symbol in self.symbols:
            try:
                print(f"\n📊 Analyzing {symbol}...")
                
                # Get price data
                price_data = self.data_collector.get_price_data(symbol)
                if not price_data:
                    print(f"❌ Skipping {symbol} - no price data")
                    continue
                    
                # Get AI signal
                signal_data = self.deepseek.get_trading_signal(symbol, price_data)
                if not signal_data:
                    print(f"❌ Skipping {symbol} - no AI signal")
                    continue
                
                # Filter hanya sinyal BUY/SELL dengan confidence tinggi
                if signal_data['signal'] in ['BUY', 'SELL'] and float(signal_data['confidence']) > Config.MIN_CONFIDENCE:
                    print(f"🎯 STRONG SIGNAL: {symbol} - {signal_data['signal']} ({signal_data['confidence']}%)")
                    self.telegram.send_signal_sync(symbol, signal_data, price_data)
                    signals_sent += 1
                else:
                    print(f"⏸️  Weak signal for {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                # Tunggu sebentar antara request untuk avoid rate limit
                time.sleep(3)
                
            except Exception as e:
                print(f"❌ Error processing {symbol}: {e}")
                continue
                
        print(f"\n✅ Analysis completed at {datetime.now()}")
        print(f"📨 Signals sent: {signals_sent}/{len(self.symbols)}")
        print("=" * 50)
        
    def run(self):
        """Jalankan bot secara terus menerus"""
        print("🤖 Crypto Trading Bot Started! (Using CoinGecko API)")
        print(f"📊 Monitoring {len(self.symbols)} coins: {', '.join(self.symbols)}")
        print(f"⏰ Analysis interval: Every 1 hour")
        print(f"🎯 Minimum confidence: {Config.MIN_CONFIDENCE}%")
        
        # Schedule analysis every hour
        schedule.every(1).hours.do(self.analyze_and_signal)
        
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
    bot = CryptoTradingBot()
    bot.run()