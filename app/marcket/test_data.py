
market_data = {
    "AAPL": {
        "type": "trade",
        "data": [
            {
                "s": "AAPL",
                "p": 172.45,   # Apple Price
                "v": 5200,     # Volume
                "t": 1712900000000
            }
        ]
    },

    "MSFT": {
        "type": "trade",
        "data": [
            {
                "s": "MSFT",
                "p": 415.30,   # Microsoft Price
                "v": 3100,
                "t": 1712900000000
            }
        ]
    },

    "GOOGL": {
        "type": "trade",
        "data": [
            {
                "s": "GOOGL",
                "p": 158.20,   # Google Price
                "v": 8450,
                "t": 1712900000000
            }
        ]
    },

    "TSLA": {
        "type": "trade",
        "data": [
            {
                "s": "TSLA",
                "p": 175.90,   # Tesla Price
                "v": 12500,
                "t": 1712900000000
            }
        ]
    }
}

import random
import time
from datetime import datetime


def generate_tick(message):
    # message dict ka reference le rahe hain
    trade = message["data"][0]

    # 1. Price update with 2 decimal rounding & safeguard (price 0 se niche na jaye)
    new_price = trade["p"] + random.uniform(-2, 2)
    trade["p"] = round(max(0.05, new_price), 2)  

    # 2. Volume update
    trade["v"] += random.randint(100, 500)

    # 3. Timestamp update (Milliseconds)
    trade["t"] = int(time.time() * 1000)

    # Note: Kyunki hum dictionary (mutable object) update kar rahe hain, 
    # original market_data bhi update ho jayega (random walk effect).
    return message