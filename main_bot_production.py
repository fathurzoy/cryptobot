# File: main_bot_production.py
import time
import schedule
import os
from datetime import datetime
from groq_handler import GroqAI
from data_collector_fixed import FixedCryptoData
from telegram_bot import TelegramNotifier

class ProductionTradingBot:
    def __init__(self):
        self.ai_handler = GroqAI()
        self.data_collector = FixedCryptoData()
        self.telegram = TelegramNotifier()
        self.symbols = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT']
        
    def analyze_and_signal(self):
        """Analisis untuk production"""
        print(f"\n🚀 Starting analysis at {datetime.now()}")
        
        try:
            for symbol in self.symbols:
                print(f"📊 Analyzing {symbol}...")
                
                price_data = self.data_collector.get_price_data(symbol)
                if not price_data:
                    continue
                
                signal_data = self.ai_handler.get_trading_signal(symbol, price_data)
                if not signal_data:
                    signal_data = self.get_fallback_signal(price_data)
                
                print(f"🎯 {symbol}: {signal_data['signal']} ({signal_data['confidence']}%)")
                
                if signal_data['signal'] in ['BUY', 'SELL'] and float(signal_data['confidence']) > 70:
                    print(f"📢 Sending signal: {symbol}")
                    self.telegram.send_signal_sync(symbol, signal_data, price_data)
                
                time.sleep(3)  # Rate limiting
                
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            
    def get_fallback_signal(self, price_data):
        """Fallback logic"""
        change_24h = price_data['change_24h']
        current_price = price_data['close']
        
        if change_24h > 5:
            signal, confidence = "BUY", 75
        elif change_24h < -5:
            signal, confidence = "SELL", 75
        else:
            signal, confidence = "HOLD", 60
            
        return {
            "signal": signal,
            "confidence": str(confidence),
            "reason": f"24h change: {change_24h:.2f}%",
            "target_price": str(round(current_price * 1.05, 2)),
            "stop_loss": str(round(current_price * 0.95, 2))
        }
        
    def run(self):
        print("🤖 Production Trading Bot Started!")
        print("🌐 Running on Railway/Cloud")
        
        # Schedule setiap 2 jam untuk hemat resources
        schedule.every(2).hours.do(self.analyze_and_signal)
        
        # Run immediately
        self.analyze_and_signal()
        
        # Keep alive
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                print(f"❌ Scheduler error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    bot = ProductionTradingBot()
    bot.run()