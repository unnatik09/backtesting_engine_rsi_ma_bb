from engine import load_data, generate_signals, back_test, multi_back_test
from metrics import calculate_cagr, calculate_sharpe, calculate_max_drawdown
import pandas as pd


def main():
    print("=== BACKTEST ENGINE ===")

    mode = input("Single or Multi (s/m): ").lower()

    symbols = input("Enter symbols (comma separated): ").split(",")
    symbols = [s.strip() for s in symbols]

    start = input("Start date (YYYY-MM-DD): ")
    end = input("End date (YYYY-MM-DD): ")

    strategy = input("Strategy (MA / RSI / BB): ").upper()

    data = load_data(start, end, symbols)

    print("\nData loaded. Generating signals...\n")

    if mode == "s":
        prices = data[symbols[0]]
        signals = generate_signals(strategy, prices)

        result = back_test(prices, signals)

        equity = result["equity"]   # FIXED

        print("========== SINGLE STOCK RESULT ==========")
        print(f"Symbol: {symbols[0]}")
        print(f"Realized PnL: {result['realized_pnl']}")
        print(f"Trades: {result['trades']}")
        print(f"CAGR: {calculate_cagr(equity):.4f}")
        print(f"Sharpe: {calculate_sharpe(equity):.4f}")
        print(f"Max Drawdown: {calculate_max_drawdown(equity):.4f}")

    else:
        signals_df = pd.DataFrame()

        for symbol in data.columns:
            signals_df[symbol] = generate_signals(strategy, data[symbol])

        result = multi_back_test(data, signals_df)

        portfolio_equity = result["portfolio_equity"]   # FIXED

        print("========== PORTFOLIO RESULT ==========")
        print(f"Portfolio Realized PnL: {result['portfolio_realized_pnl']}")
        print(f"Portfolio Trades: {result['portfolio_trades']}")
        print(f"CAGR: {calculate_cagr(portfolio_equity):.4f}")
        print(f"Sharpe: {calculate_sharpe(portfolio_equity):.4f}")
        print(f"Max Drawdown: {calculate_max_drawdown(portfolio_equity):.4f}")

        print("\n--- Per Stock Breakdown ---")
        for sym, res in result["stocks"].items():
            print(f"{sym}:  PnL={res['realized_pnl']}  Trades={res['trades']}")

    print("\nBacktest complete.")


if __name__ == "__main__":
    main()