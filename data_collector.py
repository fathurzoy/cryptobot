import requests
import pandas as pd
from datetime import datetime
from config import Config

class CryptoData:
    def __init__(self):
        self.api_url = Config.COINGECKO_API_URL
        
    def get_price_data(self, symbol):
        """Mendapatkan data harga dari CoinGecko"""
        try:
            # Mapping symbol to CoinGecko ID
            symbol_to_id = {
                'BTCUSDT': 'bitcoin',
                'ETHUSDT': 'ethereum',
                'SOLUSDT': 'solana',
                'BNBUSDT': 'binancecoin',
                'XRPUSDT': 'ripple',
                'DOGEUSDT': 'dogecoin',
                'LTCUSDT': 'litecoin',
                'LINKUSDT': 'chainlink',
                'MATICUSDT': 'matic-network',
                'AVAXUSDT': 'avalanche-2'
            }
            
            coin_id = symbol_to_id.get(symbol)
            if not coin_id:
                print(f"❌ Symbol {symbol} tidak didukung")
                return None
            
            # Get detailed coin data
            url = f"{self.api_url}/coins/{coin_id}?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false&sparkline=false"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            market_data = data['market_data']
            
            # Calculate simple technical indicators from historical data
            price_history = self.get_price_history(coin_id)
            sma_20, sma_50 = self.calculate_technical_indicators(price_history)
            
            price_info = {
                'symbol': symbol,
                'coin_id': coin_id,
                'close': market_data['current_price']['usd'],
                'high': market_data['high_24h']['usd'],
                'low': market_data['low_24h']['usd'],
                'volume': market_data['total_volume']['usd'],
                'market_cap': market_data['market_cap']['usd'],
                'change_24h': market_data['price_change_percentage_24h'],
                'change_7d': market_data['price_change_percentage_7d'],
                'sma_20': sma_20,
                'sma_50': sma_50,
                'timestamp': datetime.now()
            }
            
            print(f"✅ Data retrieved for {symbol}: ${price_info['close']:,.2f}")
            return price_info
            
        except Exception as e:
            print(f"❌ Error getting data for {symbol}: {e}")
            return None
    
    def get_price_history(self, coin_id, days=30):
        """Get historical price data untuk technical analysis"""
        try:
            url = f"{self.api_url}/coins/{coin_id}/market_chart?vs_currency=usd&days={days}&interval=daily"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Extract closing prices
            prices = [price[1] for price in data['prices']]
            return prices
            
        except Exception as e:
            print(f"Error getting price history for {coin_id}: {e}")
            return []
    
    def calculate_technical_indicators(self, prices):
        """Calculate SMA 20 dan SMA 50"""
        if len(prices) < 50:
            # Jika data tidak cukup, return current price
            current_price = prices[-1] if prices else 0
            return current_price, current_price
        
        sma_20 = sum(prices[-20:]) / 20
        sma_50 = sum(prices[-50:]) / 50
        
        return sma_20, sma_50