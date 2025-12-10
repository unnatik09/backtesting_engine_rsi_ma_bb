import pandas as pd
import yfinance as yf

tran_cost = 0.0003  # 0.03% per trade


def load_data(start, end, symbols):
    df = pd.DataFrame()
    for s in symbols:
        data = yf.download(s, start=start, end=end, auto_adjust=False)
        df[s] = data["Close"]
    return df.dropna()


def calculate_rsi(prices, period):
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(0)


def generate_signals(strategy, prices, fast=10, slow=30, period=2, bb=20):
    # -------- MA Strategy --------
    if strategy == "MA":
        fast_ma = prices.rolling(fast).mean()
        slow_ma = prices.rolling(slow).mean()
        sig = (fast_ma > slow_ma).astype(int) - (fast_ma < slow_ma).astype(int)
        return sig.fillna(0)

    # -------- RSI Strategy --------
    elif strategy == "RSI":
        rsi = calculate_rsi(prices, period)
        ma200 = prices.rolling(200).mean()
        signals, pos = [], 0

        for i in range(len(prices)):
            if i < 200:
                signals.append(0)
                continue

            price = prices.iloc[i]
            r = rsi.iloc[i]

            if price > ma200.iloc[i]:
                if r < 5 and pos == 0:
                    pos = 1
                elif r > 60 and pos == 1:
                    pos = 0
            else:
                pos = 0

            signals.append(pos)

        return pd.Series(signals, index=prices.index)

    # -------- Bollinger Bands Strategy --------
    elif strategy == "BB":
        ma = prices.rolling(bb).mean()
        std = prices.rolling(bb).std()
        lower = ma - 2 * std
        ma200 = prices.rolling(200).mean()

        signals, pos = [], 0

        for i in range(len(prices)):
            if i < 200:
                signals.append(0)
                continue

            p = prices.iloc[i]

            if p > ma200.iloc[i]:
                if pos == 0 and p <= lower.iloc[i]:
                    pos = 1
                elif pos == 1 and p >= ma.iloc[i]:
                    pos = 0
            else:
                pos = 0

            signals.append(pos)

        return pd.Series(signals, index=prices.index)

    else:
        raise ValueError("Unknown strategy type.")


def back_test(prices, signals, cost=tran_cost, start_capital=100000):
    position = 0  # +1 long, -1 short, 0 flat
    entry_price = None
    realized = 0.0
    equity_curve = []
    trades = 0

    # 🔥 Position sizing: FULL CAPITAL allocation
    position_size = start_capital / prices.iloc[0]

    for i in range(len(prices)):
        sig = signals.iloc[i]
        price = prices.iloc[i]

        # -------- Enter Position --------
        if position == 0 and sig != 0:
            position = sig
            entry_price = price
            realized -= cost * price * position_size
            trades += 1

        # -------- Exit Position --------
        elif position != 0 and sig == 0:
            realized += position * position_size * (price - entry_price)
            realized -= cost * price * position_size
            position = 0
            entry_price = None

        # -------- Reverse Position (1 → -1 or -1 → 1) --------
        elif position != 0 and sig != 0 and sig != position:
            # close old
            realized += position * position_size * (price - entry_price)
            realized -= cost * price * position_size

            # open new
            position = sig
            entry_price = price
            realized -= cost * price * position_size
            trades += 1

        # -------- Mark-to-Market Equity --------
        if position == 1:
            equity = start_capital + realized + position_size * (price - entry_price)
        elif position == -1:
            equity = start_capital + realized + position_size * (entry_price - price)
        else:
            equity = start_capital + realized

        equity_curve.append(equity)

    return {
        "realized_pnl": realized,
        "equity": equity_curve,
        "trades": trades
    }


def multi_back_test(prices_df, signals_df, cost=tran_cost, start_capital=100000):
    all_equities = pd.DataFrame(index=prices_df.index)
    stock_results = {}
    total_realized = 0
    total_trades = 0

    for sym in prices_df.columns:
        res = back_test(prices_df[sym], signals_df[sym], cost, start_capital)

        stock_results[sym] = res
        total_realized += res["realized_pnl"]
        total_trades += res["trades"]
        all_equities[sym] = res["equity"]

    portfolio_equity = all_equities.sum(axis=1) - (len(all_equities.columns) - 1) * start_capital

    return {
        "stocks": stock_results,
        "portfolio_realized_pnl": total_realized,
        "portfolio_equity": portfolio_equity.tolist(),
        "portfolio_trades": total_trades
    }