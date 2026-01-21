import streamlit as st
import yfinance as yf
import pandas as pd

# --- APP CONFIG ---
st.set_page_config(page_title="2035 Wealth Agent", layout="wide")
st.title("🚀 My 2035 Portfolio AI Agent")

# --- THE FINAL 31 STOCK LIST ---
stocks = {
    "Core Compounders": ["ICICIBANK.NS", "HDFCBANK.NS", "SBIN.NS", "RELIANCE.NS", "LT.NS", "BHARTIARTL.NS", "TITAN.NS", "SUNPHARMA.NS", "TATACONSUM.NS", "MARUTI.NS", "M&M.NS"],
    "Hyper Growth": ["ZOMATO.NS", "ANGELONE.NS", "DIXON.NS", "TRENT.NS", "VBL.NS", "COFORGE.NS", "RADICO.NS", "SWIGGY.NS"],
    "Structural Moats": ["CDSL.NS", "INDIGO.NS", "BEL.NS", "INDHOTEL.NS", "CUMMINSIND.NS", "ASTRAL.NS"],
    "Cyclical & Thematic": ["DLF.NS", "TATAPOWER.NS", "ASHOKLEY.NS", "HINDALCO.NS"],
    "Turnaround & Value": ["LAURUSLABS.NS", "APOLLOHOSP.NS"]
}

flat_list = [s for cat in stocks.values() for s in cat]

# --- THE SIGNAL ENGINE ---
def get_signal(category, price, dma50, dma200, rsi):
    if category == "Core Compounders":
        if price < dma200 * 1.05: return "🟢 BUY", "Value Zone (Near 200 DMA)"
        if rsi < 35: return "🟢 BUY", "Oversold RSI"
    elif category == "Hyper Growth":
        if abs(price - dma50) < (dma50 * 0.05): return "🔵 ADD", "Near 50 DMA Support"
    elif category == "Structural Moats":
        if rsi < 42: return "🟢 ACCUMULATE", "Strategic Entry Zone"
    return "⚪ HOLD", "No Trigger"

# --- DATA FETCHING ---
data = yf.download(flat_list, period="1y", group_by='ticker', progress=False)

# --- DISPLAY CARDS ---
for category, symbols in stocks.items():
    st.header(f"📌 {category}")
    cols = st.columns(3)
    for i, ticker in enumerate(symbols):
        with cols[i % 3]:
            try:
                df = data[ticker]
                price = df['Close'].iloc[-1]
                dma50 = df['Close'].rolling(50).mean().iloc[-1]
                dma200 = df['Close'].rolling(200).mean().iloc[-1]
                
                # RSI Calculation
                delta = df['Close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                rsi = 100 - (100 / (1 + (gain / loss))).iloc[-1]

                signal, reason = get_signal(category, price, dma50, dma200, rsi)
                
                with st.container(border=True):
                    st.subheader(ticker.replace(".NS",""))
                    st.write(f"**Price: ₹{price:.1f}**")
                    if "BUY" in signal or "ACCUMULATE" in signal:
                        st.success(f"{signal}\n\n{reason}")
                    elif "ADD" in signal:
                        st.info(f"{signal}\n\n{reason}")
                    else:
                        st.text(f"{signal}")
                    st.caption(f"RSI: {rsi:.0f} | 200DMA: {dma200:.0f}")
            except:
                st.error(f"Error loading {ticker}")
    st.divider()
