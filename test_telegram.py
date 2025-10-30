import os
import asyncio
from telegram import Bot
from dotenv import load_dotenv

load_dotenv()

async def test_telegram_async():
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    print(f"Bot Token: {bot_token}")
    print(f"Chat ID: {chat_id}")
    
    try:
        bot = Bot(token=bot_token)
        
        # Test 1: Simple message
        await bot.send_message(
            chat_id=chat_id,
            text="✅ Test connection successful! Bot is working."
        )
        print("✅ Test message sent successfully!")
        
        # Test 2: Get bot info
        me = await bot.get_me()
        print(f"✅ Bot info: {me.first_name} (@{me.username})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def test_signal_format():
    """Test mengirim format sinyal"""
    from telegram_bot import TelegramNotifier
    
    try:
        telegram = TelegramNotifier()
        
        test_signal = {
            "signal": "BUY",
            "confidence": "95",
            "reason": "TEST SIGNAL - Bot verification and connection test",
            "target_price": "120000",
            "stop_loss": "100000"
        }
        
        test_price_data = {
            'close': 110782.00,
            'high': 112000.00,
            'low': 109500.00,
            'volume': 25000000000,
            'market_cap': 2180000000000,
            'change_24h': 2.5,
            'sma_20': 109000.00,
            'sma_50': 105000.00,
            'timestamp': '2025-10-30 10:17:02'  # String timestamp untuk test
        }
        
        success = await telegram.send_signal_async("BTCUSDT", test_signal, test_price_data)
        if success:
            print("✅ Test signal sent successfully!")
        else:
            print("❌ Failed to send test signal")
            
        return success
        
    except Exception as e:
        print(f"❌ Signal test error: {e}")
        return False

async def main():
    print("🧪 Starting Telegram tests...")
    
    # Test basic connection
    basic_test = await test_telegram_async()
    
    # Test signal format
    signal_test = await test_signal_format()
    
    if basic_test and signal_test:
        print("\n🎉 ALL TESTS PASSED! Telegram bot is working correctly.")
    else:
        print("\n❌ SOME TESTS FAILED! Check the errors above.")

if __name__ == "__main__":
    asyncio.run(main())