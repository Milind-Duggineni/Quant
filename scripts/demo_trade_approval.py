import requests
import time
import sys

BASE_URL = "http://localhost:8000"

def run_demo():
    print("--- Trade Approval API Demo ---")
    
    # 1. Send a Signal
    print("\n[1] Sending Signal...")
    signal = {
        "symbol": "TSLA",
        "side": "BUY",
        "qty": 50
    }
    try:
        r = requests.post(f"{BASE_URL}/trading/signal", json=signal)
        r.raise_for_status()
        data = r.json()
        print(f"Signal Staged: {data}")
        order_id = data['order_id']
    except Exception as e:
        print(f"Failed to send signal: {e}")
        print("Is the backend running?")
        sys.exit(1)
        
    # 2. Check Pending Orders
    print("\n[2] Checking Pending Orders...")
    time.sleep(1)
    r = requests.get(f"{BASE_URL}/trading/pending")
    orders = r.json()
    print(f"Pending Orders: {len(orders)}")
    for o in orders:
        print(f" - {o['id']}: {o['side']} {o['qty']} {o['symbol']}")
        
    # Verify our order is there
    found = any(o['id'] == order_id for o in orders)
    if not found:
        print("Error: Staged order not found in pending list!")
        sys.exit(1)
        
    # 3. Approve Order
    print(f"\n[3] Approving Order {order_id}...")
    r = requests.post(f"{BASE_URL}/trading/approve/{order_id}")
    if r.status_code == 200:
        print("Order Approved Successfully!")
        print(r.json())
    else:
        print(f"Failed to approve: {r.text}")
        
    # 4. Verify Empty Pending
    print("\n[4] Verifying Pending List is Empty...")
    r = requests.get(f"{BASE_URL}/trading/pending")
    orders = r.json()
    print(f"Pending Orders: {len(orders)}")
    if len(orders) == 0:
        print("Success: Pending list is empty.")
    else:
        print("Warning: Pending list not empty.")

if __name__ == "__main__":
    run_demo()
