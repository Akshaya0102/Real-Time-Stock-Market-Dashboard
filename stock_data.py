
import yfinance as yf
import pandas as pd

stocks = ["RELIANCE.NS", "TCS.NS", "AAPL", "NVDA"]

for symbol in stocks:
    print(f"\nFetching data for: {symbol}")

    data = yf.download(
        symbol,
        period="1d",
        interval="5m",
        progress=False
    )

    if not data.empty:
        print(data.tail(5))
    else:
        print("No data available for", symbol)
