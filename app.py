

import streamlit as st
import pandas as pd
import plotly.express as px
import yfinance as yf
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Stock Market Dashboard", layout="wide")

st.title("📈 Global Stock Market Dashboard")
st.caption("Market data is provided by Yahoo Finance and may be delayed.")

st_autorefresh(interval=60000, key="refresh")

market = st.sidebar.selectbox(
    "Select Market",
    ["Indian Market", "US Market"]
)

if market == "Indian Market":
    stocks = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS"]
else:
    stocks = ["AAPL", "NVDA", "MSFT", "GOOGL"]

selected_stock = st.sidebar.selectbox("Select Stock", stocks)

data = yf.download(
    selected_stock,
    period="1d",
    interval="5m",
    progress=False
)

if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)


if not data.empty:
    data = data.reset_index()

    data["SMA_20"] = data["Close"].rolling(window=20).mean()

    delta = data["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()

    rs = avg_gain / avg_loss
    data["RSI"] = 100 - (100 / (1 + rs))

    latest_price = data["Close"].iloc[-1]
    previous_price = data["Close"].iloc[-2] if len(data) > 1 else latest_price

    change = latest_price - previous_price
    percentage = (change / previous_price * 100) if previous_price else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Latest Price", f"{latest_price:.2f}")
    col2.metric("Price Change", f"{change:.2f}")
    col3.metric("Percentage Change", f"{percentage:.2f}%")

    time_column = "Datetime" if "Datetime" in data.columns else "Date"

    st.subheader("Stock Price and SMA")

    fig = px.line(
        data,
        x=time_column,
        y=["Close", "SMA_20"],
        title="Stock Price vs 20-Period Moving Average"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Relative Strength Index (RSI)")

    rsi_fig = px.line(
        data,
        x=time_column,
        y="RSI",
        title="RSI Indicator"
    )

    rsi_fig.add_hline(y=70, line_dash="dash")
    rsi_fig.add_hline(y=30, line_dash="dash")

    st.plotly_chart(rsi_fig, use_container_width=True)

    st.subheader("Trading Volume")

    volume_fig = px.bar(
        data,
        x=time_column,
        y="Volume",
        title="Trading Volume"
    )

    st.plotly_chart(volume_fig, use_container_width=True)

    st.subheader("Latest Stock Records")
    st.dataframe(data.tail(10), use_container_width=True)
    
    st.subheader("📥 Download Stock Data")

    csv = data.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name=f"{selected_stock}_stock_data.csv",
        mime="text/csv"
    )


else:
    st.error("No stock data available. Please try again later.")

st.sidebar.subheader("Stock Comparison")

compare_stocks = st.sidebar.multiselect(
    "Select stocks to compare",
    stocks,
    default=stocks[:2]
)

if compare_stocks:
    comparison_data = []

    for symbol in compare_stocks:
        stock_df = yf.download(
            symbol,
            period="1d",
            interval="5m",
            progress=False
        )

        if not stock_df.empty:
            if isinstance(stock_df.columns, pd.MultiIndex):
                stock_df.columns = stock_df.columns.get_level_values(0)

            stock_df = stock_df.reset_index()

            time_column = "Datetime" if "Datetime" in stock_df.columns else "Date"

            stock_df["Percentage"] = (
                stock_df["Close"] / stock_df["Close"].iloc[0] - 1
            ) * 100

            stock_df["Stock"] = symbol

            comparison_data.append(
                stock_df[[time_column, "Percentage", "Stock"]]
            )

    if comparison_data:
        compare_df = pd.concat(comparison_data, ignore_index=True)

        comparison_chart = px.line(
            compare_df,
            x=time_column,
            y="Percentage",
            color="Stock",
            title="Stock Performance Comparison (%)"
        )

        st.subheader("📊 Compare Stocks")
        st.plotly_chart(comparison_chart, use_container_width=True)
    else:
        st.warning("No comparison data available.")
