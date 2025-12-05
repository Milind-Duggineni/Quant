import requests

def stage_order():
    print("Staging test order...")
    signal = {
        "symbol": "UI_TEST_TICKER",
        "side": "BUY",
        "qty": 777
    }
    try:
        r = requests.post("http://localhost:8000/trading/signal", json=signal)
        print(f"Response: {r.status_code}")
        print(r.json())
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    stage_order()
