import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_sample_data(output_path="data/sample_bars.csv"):
    np.random.seed(42)
    
    symbols = ['AAPL', 'GOOGL', 'MSFT']
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    date_range = pd.date_range(start=start_date, end=end_date, freq='B')
    
    data = []
    
    for symbol in symbols:
        price = 100.0
        for date in date_range:
            change = np.random.normal(0, 1)
            price += change
            
            open_p = price + np.random.normal(0, 0.2)
            high_p = max(open_p, price) + abs(np.random.normal(0, 0.2))
            low_p = min(open_p, price) - abs(np.random.normal(0, 0.2))
            close_p = price
            volume = int(np.random.normal(1000000, 200000))
            
            data.append({
                'date': date,
                'symbol': symbol,
                'open': round(open_p, 2),
                'high': round(high_p, 2),
                'low': round(low_p, 2),
                'close': round(close_p, 2),
                'volume': abs(volume)
            })
            
    df = pd.DataFrame(data)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated sample data at {output_path}")

if __name__ == "__main__":
    generate_sample_data()
