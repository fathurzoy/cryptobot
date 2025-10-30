import requests
import time
import random
from datetime import datetime

class FixedCryptoData:
    def __init__(self):
        self.api_urls = [
            "https://api.coingecko.com/api/v3",
            "https://api.binance.com/api/v3",  # Backup 1
            "https://api.coincap.io/v2"        # Backup 2
        ]
        self.current_api_index = 0
        self.last_request_time = 0
        self.request_delay = 5  # Increase delay
        
    def get_price_data(self, symbol):
        """Dengan multiple API fallbacks"""
        current_time = time.time()
        if current_time - self.last_request_time < self.request_delay:
            time.sleep(self.request_delay - (current_time - self.last_request_time))
        
        # Coba semua APIs secara bergantian
        for attempt in range(len(self.api_urls)):
            try:
                api_url = self.api_urls[self.current_api_index]
                price_data = None
                
                if "coingecko" in api_url:
                    price_data = self._get_coingecko_data(symbol, api_url)
                elif "binance" in api_url:
                    price_data = self._get_binance_data(symbol, api_url)
                elif "coincap" in api_url:
                    price_data = self._get_coincap_data(symbol, api_url)
                
                if price_data:
                    self.last_request_time = time.time()
                    return price_data
                else:
                    # Switch to next API
                    self.current_api_index = (self.current_api_index + 1) % len(self.api_urls)
                    continue
                    
            except Exception as e:
                print(f"❌ API {api_url} failed: {e}")
                self.current_api_index = (self.current_api_index + 1) % len(self.api_urls)
                continue
        
        print(f"❌ All APIs failed for {symbol}")
        return None
    
    def _get_coingecko_data(self, symbol, api_url):
        """CoinGecko API dengan better rate limiting"""
        symbol_to_id = {
            'BTCUSDT': 'bitcoin',
            'ETHUSDT': 'ethereum',
            'SOLUSDT': 'solana',
            'BNBUSDT': 'binancecoin',
            'ADAUSDT': 'cardano',
            'DOTUSDT': 'polkadot',
            'XRPUSDT': 'ripple',
            'DOGEUSDT': 'dogecoin'
        }
        
        coin_id = symbol_to_id.get(symbol)
        if not coin_id:
            return None
        
        # Gunakan endpoint yang lebih simple
        url = f"{api_url}/simple/price?ids={coin_id}&vs_currencies=usd&include_24hr_change=true"
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 429:
            print(f"⏳ CoinGecko rate limit, switching API...")
            return None
            
        response.raise_for_status()
        data = response.json()
        
        coin_data = data[coin_id]
        current_price = coin_data['usd']
        
        price_info = {
            'symbol': symbol,
            'close': current_price,
            'high': current_price * 1.02,
            'low': current_price * 0.98,
            'volume': 1000000,
            'market_cap': 0,
            'change_24h': coin_data.get('usd_24h_change', 0),
            'sma_20': current_price,
            'sma_50': current_price,
            'timestamp': datetime.now()
        }
        
        print(f"✅ CoinGecko data for {symbol}: ${current_price:,.2f}")
        return price_info
    
    def _get_binance_data(self, symbol, api_url):
        """Binance API sebagai fallback"""
        try:
            # Convert symbol format: BTCUSDT -> BTCUSDT
            binance_symbol = symbol.replace('USDT', 'USDT')
            
            # Get 24hr ticker
            url = f"{api_url}/ticker/24hr?symbol={binance_symbol}"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                return None
                
            data = response.json()
            
            price_info = {
                'symbol': symbol,
                'close': float(data['lastPrice']),
                'high': float(data['highPrice']),
                'low': float(data['lowPrice']),
                'volume': float(data['volume']),
                'market_cap': 0,
                'change_24h': float(data['priceChangePercent']),
                'sma_20': float(data['lastPrice']),
                'sma_50': float(data['lastPrice']),
                'timestamp': datetime.now()
            }
            
            print(f"✅ Binance data for {symbol}: ${price_info['close']:,.2f}")
            return price_info
            
        except Exception as e:
            print(f"❌ Binance API error: {e}")
            return None
    
    def _get_coincap_data(self, symbol, api_url):
        """CoinCap API sebagai fallback kedua"""
        symbol_to_id = {
            'BTCUSDT': 'bitcoin',
            'ETHUSDT': 'ethereum', 
            'SOLUSDT': 'solana',
            'BNBUSDT': 'binance-coin',
            'ADAUSDT': 'cardano',
            'DOTUSDT': 'polkadot',
            'XRPUSDT': 'ripple',
            'DOGEUSDT': 'dogecoin'
        }
        
        coin_id = symbol_to_id.get(symbol)
        if not coin_id:
            return None
        
        try:
            url = f"{api_url}/assets/{coin_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                return None
                
            data = response.json()
            asset_data = data['data']
            
            price_info = {
                'symbol': symbol,
                'close': float(asset_data['priceUsd']),
                'high': float(asset_data['priceUsd']) * 1.02,
                'low': float(asset_data['priceUsd']) * 0.98,
                'volume': float(asset_data['volumeUsd24Hr']),
                'market_cap': float(asset_data['marketCapUsd']),
                'change_24h': float(asset_data['changePercent24Hr']),
                'sma_20': float(asset_data['priceUsd']),
                'sma_50': float(asset_data['priceUsd']),
                'timestamp': datetime.now()
            }
            
            print(f"✅ CoinCap data for {symbol}: ${price_info['close']:,.2f}")
            return price_info
            
        except Exception as e:
            print(f"❌ CoinCap API error: {e}")
            return None