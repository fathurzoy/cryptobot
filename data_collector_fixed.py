import requests
import time
from datetime import datetime

class FixedCryptoData:
    def __init__(self):
        self.api_url = "https://api.coingecko.com/api/v3"
        self.last_request_time = 0
        self.request_delay = 2  # 2 detik antara request
        
    def get_price_data(self, symbol):
        """Dengan rate limiting"""
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        
        try:
            symbol_to_id = {
                'BTCUSDT': 'bitcoin',
                'ETHUSDT': 'ethereum',
                'ADAUSDT': 'cardano',
                'DOTUSDT': 'polkadot', 
                'SOLUSDT': 'solana',
                'BNBUSDT': 'binancecoin',
                'XRPUSDT': 'ripple',
                'DOGEUSDT': 'dogecoin'
            }
            
            coin_id = symbol_to_id.get(symbol)
            if not coin_id:
                print(f"❌ Symbol {symbol} tidak didukung")
                return None
            
            # Simple price data saja (kurang request)
            url = f"{self.api_url}/simple/price?ids={coin_id}&vs_currencies=usd&include_24hr_change=true&include_last_updated_at=true&include_market_cap=true&include_24hr_vol=true"
            
            response = requests.get(url, timeout=10)
            
            if response.status_code == 429:
                print(f"⏳ Rate limit hit, waiting 10 seconds...")
                time.sleep(10)
                response = requests.get(url, timeout=10)
                
            response.raise_for_status()
            data = response.json()
            
            coin_data = data[coin_id]
            
            # Data yang lebih akurat
            price_info = {
                'symbol': symbol,
                'close': coin_data['usd'],
                'high': coin_data['usd'] * 1.02,  # Estimasi
                'low': coin_data['usd'] * 0.98,   # Estimasi
                'volume': coin_data.get('usd_24h_vol', 1000000),
                'market_cap': coin_data.get('usd_market_cap', 0),
                'change_24h': coin_data.get('usd_24h_change', 0),
                'sma_20': coin_data['usd'],  # Untuk simplicity
                'sma_50': coin_data['usd'],  # Untuk simplicity
                'timestamp': datetime.now()
            }
            
            self.last_request_time = time.time()
            print(f"✅ Data retrieved for {symbol}: ${price_info['close']:,.2f}")
            return price_info
            
        except Exception as e:
            print(f"❌ Error getting data for {symbol}: {e}")
            return None