import requests
import time
import json
from datetime import datetime

class PythonAnywhereCryptoData:
    def __init__(self):
        self.api_urls = [
            # APIs yang biasanya diizinkan PythonAnywhere
            "https://api.binance.com/api/v3",
            "https://api-pub.bitfinex.com/v2",
            "https://api.kraken.com/0/public"
        ]
        self.current_api_index = 0
        self.last_request_time = 0
        self.request_delay = 10
        
    def get_price_data(self, symbol):
        """Gunakan APIs yang work di PythonAnywhere"""
        current_time = time.time()
        if current_time - self.last_request_time < self.request_delay:
            time.sleep(self.request_delay - (current_time - self.last_request_time))
        
        for attempt in range(len(self.api_urls)):
            try:
                api_url = self.api_urls[self.current_api_index]
                price_data = None
                
                if "binance" in api_url:
                    price_data = self._get_binance_data(symbol, api_url)
                elif "bitfinex" in api_url:
                    price_data = self._get_bitfinex_data(symbol, api_url)
                elif "kraken" in api_url:
                    price_data = self._get_kraken_data(symbol, api_url)
                
                if price_data:
                    self.last_request_time = time.time()
                    return price_data
                else:
                    self.current_api_index = (self.current_api_index + 1) % len(self.api_urls)
                    print(f"🔄 Switching to next API...")
                    continue
                    
            except Exception as e:
                print(f"❌ API {api_url} failed: {e}")
                self.current_api_index = (self.current_api_index + 1) % len(self.api_urls)
                continue
        
        print(f"❌ All APIs failed for {symbol}")
        return self._get_dummy_data(symbol)  # Fallback to dummy data
    
    def _get_binance_data(self, symbol, api_url):
        """Binance API - biasanya work di PythonAnywhere"""
        try:
            # Convert symbol format
            binance_symbol = symbol.replace('USDT', 'USDT')  # Tetap sama
            
            url = f"{api_url}/ticker/24hr?symbol={binance_symbol}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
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
            else:
                print(f"❌ Binance API returned status: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Binance API error: {e}")
            return None
    
    def _get_bitfinex_data(self, symbol, api_url):
        """Bitfinex API - alternative"""
        try:
            # Convert symbol format: BTCUSDT -> tBTCUSD
            symbol_map = {
                'BTCUSDT': 'tBTCUSD',
                'ETHUSDT': 'tETHUSD', 
                'SOLUSDT': 'tSOLUSD',
                'BNBUSDT': 'tBNBUSD'
            }
            
            bitfinex_symbol = symbol_map.get(symbol)
            if not bitfinex_symbol:
                return None
            
            url = f"{api_url}/ticker/{bitfinex_symbol}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                # Bitfinex response format: [BID, BID_SIZE, ASK, ASK_SIZE, DAILY_CHANGE, DAILY_CHANGE_RELATIVE, LAST_PRICE, VOLUME, HIGH, LOW]
                price_info = {
                    'symbol': symbol,
                    'close': data[6],  # LAST_PRICE
                    'high': data[8],   # HIGH
                    'low': data[9],    # LOW
                    'volume': data[7], # VOLUME
                    'market_cap': 0,
                    'change_24h': data[5] * 100,  # DAILY_CHANGE_RELATIVE * 100
                    'sma_20': data[6],
                    'sma_50': data[6],
                    'timestamp': datetime.now()
                }
                
                print(f"✅ Bitfinex data for {symbol}: ${price_info['close']:,.2f}")
                return price_info
            else:
                return None
                
        except Exception as e:
            print(f"❌ Bitfinex API error: {e}")
            return None
    
    def _get_kraken_data(self, symbol, api_url):
        """Kraken API - alternative"""
        try:
            # Convert symbol format: BTCUSDT -> XBTUSDT
            symbol_map = {
                'BTCUSDT': 'XBTUSDT',
                'ETHUSDT': 'ETHUSDT',
                'SOLUSDT': 'SOLUSDT', 
                'BNBUSDT': 'BNBUSDT'
            }
            
            kraken_symbol = symbol_map.get(symbol)
            if not kraken_symbol:
                return None
            
            url = f"{api_url}/Ticker?pair={kraken_symbol}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                # Find the actual ticker data (Kraken returns object with dynamic keys)
                ticker_key = list(data['result'].keys())[0]
                ticker_data = data['result'][ticker_key]
                
                price_info = {
                    'symbol': symbol,
                    'close': float(ticker_data['c'][0]),      # Last closed price
                    'high': float(ticker_data['h'][1]),       # Today's high
                    'low': float(ticker_data['l'][1]),        # Today's low  
                    'volume': float(ticker_data['v'][1]),     # Today's volume
                    'market_cap': 0,
                    'change_24h': 0,  # Kraken doesn't provide this easily
                    'sma_20': float(ticker_data['c'][0]),
                    'sma_50': float(ticker_data['c'][0]),
                    'timestamp': datetime.now()
                }
                
                print(f"✅ Kraken data for {symbol}: ${price_info['close']:,.2f}")
                return price_info
            else:
                return None
                
        except Exception as e:
            print(f"❌ Kraken API error: {e}")
            return None
    
    def _get_dummy_data(self, symbol):
        """Fallback data jika semua API gagal"""
        print(f"📊 Using dummy data for {symbol}")
        
        base_prices = {
            'BTCUSDT': 65000,
            'ETHUSDT': 3500,
            'SOLUSDT': 150,
            'BNBUSDT': 600
        }
        
        base_price = base_prices.get(symbol, 100)
        
        # Random variation untuk testing
        import random
        variation = random.uniform(-0.02, 0.02)  # ±2%
        current_price = base_price * (1 + variation)
        
        price_info = {
            'symbol': symbol,
            'close': current_price,
            'high': current_price * 1.03,
            'low': current_price * 0.97,
            'volume': 1000000,
            'market_cap': 0,
            'change_24h': variation * 100,
            'sma_20': current_price,
            'sma_50': current_price,
            'timestamp': datetime.now()
        }
        
        print(f"📊 Dummy data for {symbol}: ${current_price:,.2f}")
        return price_info