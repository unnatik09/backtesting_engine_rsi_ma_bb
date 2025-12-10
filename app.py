import streamlit as st
import pandas as pd
import plotly.graph_objs as go

from engine import load_data, generate_signals, back_test, multi_back_test
from metrics import (
    calculate_cagr, calculate_sharpe, calculate_max_drawdown,
    rolling_sharpe, daily_pnl
)


from summarizer import summarize_results

st.set_page_config(page_title="Backtesting Engine", layout="wide")

st.title("📈 Strategy Backtesting Engine")
st.markdown("Run MA, RSI-2, and Bollinger Bands strategies on single or multiple stocks.")


st.sidebar.header("Backtest Settings")

mode = st.sidebar.selectbox("Mode", ["Single Stock", "Multi Stock"])
symbols_input = st.sidebar.text_input("Symbols (comma-separated)", "AAPL, MSFT, AMZN")
symbols = [s.strip().upper() for s in symbols_input.split(",")]

start = st.sidebar.date_input("Start Date", pd.to_datetime("2010-01-01"))
end = st.sidebar.date_input("End Date", pd.to_datetime("2020-01-01"))

strategy = st.sidebar.selectbox("Strategy", ["MA", "RSI", "BB"])

run = st.sidebar.button("Run Backtest 🚀")


if run:

    with st.spinner("Fetching price data..."):
        data = load_data(start, end, symbols)

    st.success("Data Loaded Successfully!")

    if mode == "Single Stock":

        prices = data[symbols[0]]
        signals = generate_signals(strategy, prices)
        result = back_test(prices, signals)
        equity = result["equity"]

        st.subheader(f"📌 Single Stock Result: **{symbols[0]}**")

        cagr_val = calculate_cagr(equity)
        sharpe_val = calculate_sharpe(equity)
        maxdd_val = calculate_max_drawdown(equity)

        metrics_df = pd.DataFrame({
            "Metric": ["Realized PnL", "Trades", "CAGR", "Sharpe", "Max Drawdown"],
            "Value": [
                result["realized_pnl"],
                result["trades"],
                cagr_val,
                sharpe_val,
                maxdd_val
            ]
        })

        st.table(metrics_df)

        with st.spinner("Generating LLM performance summary..."):
            summary = summarize_results(
                strategy=strategy,
                symbols=[symbols[0]],
                metrics={
                    "pnl": result["realized_pnl"],
                    "cagr": cagr_val,
                    "sharpe": sharpe_val,
                    "max_dd": maxdd_val
                }
            )

        st.subheader("🧠 LLM Summary")
        st.write(summary)

        # -------- Equity Curve --------
        st.subheader("📉 Equity Curve")
        fig = go.Figure()
        fig.add_trace(go.Scatter(y=equity, mode="lines", name="Equity Curve"))
        fig.update_layout(xaxis_title="Days", yaxis_title="Equity", height=450)
        st.plotly_chart(fig, use_container_width=True)

        # -------- Rolling Sharpe --------
        st.subheader("📈 Rolling Sharpe Ratio (252-day window)")
        roll_sharpe = rolling_sharpe(equity)
        fig_rs = go.Figure()
        fig_rs.add_trace(go.Scatter(y=roll_sharpe, mode="lines", name="Rolling Sharpe"))
        fig_rs.update_layout(xaxis_title="Days", yaxis_title="Sharpe", height=450)
        st.plotly_chart(fig_rs, use_container_width=True)

        # -------- Daily PnL --------
        st.subheader("💰 Daily PnL Curve")
        pnl = daily_pnl(equity)
        fig_pnl = go.Figure()
        fig_pnl.add_trace(go.Scatter(y=pnl, mode="lines", name="Daily PnL"))
        fig_pnl.update_layout(xaxis_title="Days", yaxis_title="PnL", height=450)
        st.plotly_chart(fig_pnl, use_container_width=True)

    else:
        signals_df = pd.DataFrame()
        for symbol in data.columns:
            signals_df[symbol] = generate_signals(strategy, data[symbol])

        result = multi_back_test(data, signals_df)
        portfolio_equity = result["portfolio_equity"]

        st.subheader("📌 Portfolio Backtest Result")

        # -------- Metrics --------
        cagr_val = calculate_cagr(portfolio_equity)
        sharpe_val = calculate_sharpe(portfolio_equity)
        maxdd_val = calculate_max_drawdown(portfolio_equity)

        portfolio_metrics_df = pd.DataFrame({
            "Metric": ["Realized PnL", "Trades", "CAGR", "Sharpe", "Max Drawdown"],
            "Value": [
                result["portfolio_realized_pnl"],
                result["portfolio_trades"],
                cagr_val,
                sharpe_val,
                maxdd_val
            ]
        })

        st.table(portfolio_metrics_df)

        # -------- Per Stock Breakdown --------
        per_stock_list = [
            {"Symbol": sym, "PnL": res["realized_pnl"], "Trades": res["trades"]}
            for sym, res in result["stocks"].items()
        ]

        # ⭐ AUTO LLM PORTFOLIO SUMMARY
        with st.spinner("Generating portfolio summary using Groq..."):
            summary = summarize_results(
                strategy=strategy,
                symbols=symbols,
                metrics={
                    "pnl": result["portfolio_realized_pnl"],
                    "cagr": cagr_val,
                    "sharpe": sharpe_val,
                    "max_dd": maxdd_val
                },
                per_stock=per_stock_list
            )

        st.subheader("🧠 LLM Portfolio Summary")
        st.write(summary)

        st.subheader("📉 Portfolio Equity Curve")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            y=portfolio_equity,
            mode="lines",
            name="Portfolio Equity"
        ))
        fig.update_layout(xaxis_title="Days", yaxis_title="Equity", height=450)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📈 Portfolio Rolling Sharpe Ratio (252-day window)")

        portfolio_roll_sharpe = rolling_sharpe(portfolio_equity)

        fig_rs = go.Figure()
        fig_rs.add_trace(go.Scatter(
            y=portfolio_roll_sharpe,
            mode="lines",
            name="Rolling Sharpe"
        ))
        fig_rs.update_layout(xaxis_title="Days", yaxis_title="Sharpe", height=450)
        st.plotly_chart(fig_rs, use_container_width=True)

        st.subheader("💰 Portfolio Daily PnL Curve")

        portfolio_pnl = daily_pnl(portfolio_equity)

        fig_pnl = go.Figure()
        fig_pnl.add_trace(go.Scatter(
            y=portfolio_pnl,
            mode="lines",
            name="Daily PnL"
        ))
        fig_pnl.update_layout(xaxis_title="Days", yaxis_title="PnL", height=450)
        st.plotly_chart(fig_pnl, use_container_width=True)

        # -------- Per-stock Table --------
        st.subheader("📊 Per Stock Breakdown")
        st.table(pd.DataFrame(per_stock_list))