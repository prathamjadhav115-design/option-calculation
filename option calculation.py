import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time

st.set_page_config(page_title="Non-Liquid Option Simulation", layout="wide")

st.title("💹 Non-Liquid Option Market Simulation")

st.markdown("""
This Streamlit app simulates how an **algorithmic trader (algo)** can control both sides of an 
illiquid options market, making it appear active while trapping human traders.
""")

# --- Parameters ---
fair_price = st.number_input("Fair Price of Option", min_value=1, value=40)
start_bid = st.number_input("Algo Start Bid", min_value=1, value=20)
start_ask = st.number_input("Algo Start Ask", min_value=fair_price, value=80)
human_start_order = st.number_input("Human Starting Buy Order", min_value=1, value=21)
markup_percent = st.slider("Percent above Fair Value where Algo Sells", 5, 50, 20)
simulate = st.button("▶️ Run Simulation")

if simulate:
    # Initialize
    algo_bid = start_bid
    algo_ask = start_ask
    human_order = human_start_order

    history = []
    fair_limit = fair_price * (1 + markup_percent / 100)

    st.write(f"**Fair Value:** {fair_price}, Algo initially Bid={algo_bid}, Ask={algo_ask}")
    progress = st.progress(0)
    
    # Simulation loop
    for step in range(int(fair_limit - algo_bid)):
        algo_bid += 1
        human_order = algo_bid + 1
        algo_ask = max(algo_ask, human_order + 10)
        history.append((step, algo_bid, algo_ask, human_order))
        progress.progress(min((step + 1) / (fair_limit - start_bid), 1.0))
        time.sleep(0.05)

        if human_order >= fair_limit:
            algo_ask = round(fair_limit, 2)
            history.append((step + 1, algo_bid, algo_ask, human_order))
            st.success(f"💰 Algo sells to human at inflated price {algo_ask}")
            break

    # Reset algo
    algo_bid = start_bid
    algo_ask = start_ask

    st.info(f"🔁 Algo resets: Bid={algo_bid}, Ask={algo_ask}")

    # Convert to DataFrame
    df = pd.DataFrame(history, columns=["Step", "Algo_Bid", "Algo_Ask", "Human_Order"])

    # Plot
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["Step"], df["Algo_Bid"], label="Algo Bid", color="green")
    ax.plot(df["Step"], df["Algo_Ask"], label="Algo Ask", color="red")
    ax.plot(df["Step"], df["Human_Order"], label="Human Buy Order", color="blue", linestyle="--")
    ax.axhline(y=fair_price, color="orange", linestyle=":", label="Fair Price")
    ax.axhline(y=fair_limit, color="purple", linestyle="--", label=f"20% Above Fair Value ({fair_limit:.2f})")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Price")
    ax.legend()
    ax.set_title("Non-Liquid Option Manipulation Simulation")

    st.pyplot(fig)

    # Human’s loss
    human_buy_price = fair_limit
    human_loss = human_buy_price - fair_price
    st.error(f"📉 Human bought at {human_buy_price:.2f}, fair value {fair_price:.2f} → Loss = {human_loss:.2f}")

st.caption("© 2025 Simulation Example — Educational Purpose Only")
