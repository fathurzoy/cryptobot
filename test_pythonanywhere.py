import requests

def test_apis():
    print("Testing APIs on PythonAnywhere...")
    
    apis = [
        "https://api.binance.com/api/v3/ping",
        "https://api-pub.bitfinex.com/v2/platform/status",
        "https://api.kraken.com/0/public/SystemStatus"
    ]
    
    for api in apis:
        try:
            response = requests.get(api, timeout=10)
            print(f"✅ {api}: {response.status_code}")
        except Exception as e:
            print(f"❌ {api}: {e}")

if __name__ == "__main__":
    test_apis()