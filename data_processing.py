
import yfinance as yf
import pandas as pd

stocks = ["RELIANCE.NS", "TCS.NS", "AAPL", "NVDA"]

all_data = []

for symbol in stocks:
    print(f"Processing {symbol}...")

    data = yf.download(
        symbol,
        period="1d",
        interval="5m",
        progress=False
    )

    if not data.empty:
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        data = data.reset_index()
        data["Stock"] = symbol

        all_data.append(data)

if all_data:
    df = pd.concat(all_data, ignore_index=True)

    df = df.drop_duplicates()
    df = df.dropna(subset=["Close"])

    df["Price_Change"] = df.groupby("Stock")["Close"].diff()

    df["Percentage_Change"] = (
        df.groupby("Stock")["Close"].pct_change() * 100
    )

    df.to_csv("processed_stock_data.csv", index=False)

    print("\nProcessed Stock Data:")
    print(df.tail(10))

    print("\nData saved successfully!")
else:
    print("No stock data available.")
