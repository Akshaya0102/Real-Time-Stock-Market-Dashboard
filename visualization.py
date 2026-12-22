
import pandas as pd
import plotly.express as px

df = pd.read_csv("processed_stock_data.csv")

df["Datetime"] = pd.to_datetime(df["Datetime"])

print("\nAvailable Stocks:")
print(df["Stock"].unique())

stock = df["Stock"].iloc[0]

stock_data = df[df["Stock"] == stock]

fig = px.line(
    stock_data,
    x="Datetime",
    y="Close",
    title=f"{stock} Stock Price Movement",
    labels={"Close": "Stock Price", "Datetime": "Time"}
)

fig.show()

volume_chart = px.bar(
    stock_data,
    x="Datetime",
    y="Volume",
    title=f"{stock} Trading Volume"
)

volume_chart.show()

print("\nCharts generated successfully!")
