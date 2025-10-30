from telegram import Bot
from telegram.error import TelegramError
import asyncio
from config import Config

class TelegramNotifier:
    def __init__(self):
        self.bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
        self.chat_id = Config.TELEGRAM_CHAT_ID
        
    def safe_float_convert(self, value):
        """Convert value to float safely"""
        try:
            if value is None or value == '':
                return 0.0
            # Remove any currency symbols and commas
            cleaned = str(value).replace('$', '').replace(',', '').replace(' ', '').strip()
            return float(cleaned) if cleaned else 0.0
        except (ValueError, TypeError):
            return 0.0
        
    async def send_signal_async(self, symbol, signal_data, price_data):
        """Mengirim sinyal trading ke Telegram (async)"""
        
        emoji = "🟢" if signal_data['signal'] == 'BUY' else "🔴" if signal_data['signal'] == 'SELL' else "🟡"
        
        # Format timestamp properly
        if hasattr(price_data['timestamp'], 'strftime'):
            timestamp_str = price_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        else:
            timestamp_str = str(price_data['timestamp'])
        
        # Safe convert semua numeric values
        current_price = self.safe_float_convert(price_data['close'])
        target_price = self.safe_float_convert(signal_data['target_price'])
        stop_loss = self.safe_float_convert(signal_data['stop_loss'])
        sma_20 = self.safe_float_convert(price_data['sma_20'])
        sma_50 = self.safe_float_convert(price_data['sma_50'])
        volume = self.safe_float_convert(price_data['volume'])
        market_cap = self.safe_float_convert(price_data['market_cap'])
        change_24h = self.safe_float_convert(price_data['change_24h'])
        
        message = f"""
{emoji} **SINYAL TRADING** {emoji}

💰 **Pair**: {symbol}
🎯 **Signal**: {signal_data['signal']}
📊 **Confidence**: {signal_data['confidence']}%

💵 **Current Price**: ${current_price:,.2f}
🎯 **Target Price**: ${target_price:,.2f}
🛑 **Stop Loss**: ${stop_loss:,.2f}

📈 **Analisis**:
{signal_data['reason']}

📊 **Technical Data**:
- SMA 20: ${sma_20:,.2f}
- SMA 50: ${sma_50:,.2f}
- Volume 24h: ${volume:,.0f}
- Change 24h: {change_24h:.2f}%
- Market Cap: ${market_cap:,.0f}

⏰ **Time**: {timestamp_str}

⚠️ **Disclaimer**: Ini bukan financial advice. Lakukan riset sendiri!
        """
        
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown'
            )
            print(f"✅ Signal sent to Telegram for {symbol}")
            return True
        except TelegramError as e:
            print(f"❌ Error sending Telegram message: {e}")
            return False
            
    def send_signal_sync(self, symbol, signal_data, price_data):
        """Wrapper synchronous untuk mengirim sinyal"""
        try:
            return asyncio.run(self.send_signal_async(symbol, signal_data, price_data))
        except Exception as e:
            print(f"❌ Async error: {e}")
            return False