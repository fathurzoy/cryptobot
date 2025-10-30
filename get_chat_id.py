import requests
import time
from config import Config

def get_chat_id():
    bot_token = "7986496686:AAGBCa4M-NE2GbaJdtm2EntD0JC4GmVYWvE"
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    print("📱 Silakan kirim pesan ke bot Anda...")
    print("👉 https://t.me/CryptoDeepseekFathurBot")
    print("⏳ Menunggu pesan...")
    
    while True:
        try:
            response = requests.get(url)
            data = response.json()
            
            if data["ok"] and data["result"]:
                latest_message = data["result"][-1]
                chat_id = latest_message["message"]["chat"]["id"]
                first_name = latest_message["message"]["chat"]["first_name"]
                
                print(f"\n🎉 CHAT_ID Ditemukan!")
                print(f"👤 Nama: {first_name}")
                print(f"🆔 CHAT_ID: {chat_id}")
                print(f"\n📝 Tambahkan ini ke file .env:")
                print(f"TELEGRAM_CHAT_ID={chat_id}")
                break
            else:
                print(".", end="", flush=True)
                
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(2)

if __name__ == "__main__":
    get_chat_id()