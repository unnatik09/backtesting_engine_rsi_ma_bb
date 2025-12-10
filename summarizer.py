from groq import Groq
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Read API key
api_key = os.getenv("GROQ_API_KEY")

if api_key is None:
    raise ValueError("❌ GROQ_API_KEY not found. Make sure it's set in your .env file.")

client = Groq(api_key=api_key)


def summarize_results(strategy, symbols, metrics, per_stock=None):
    """
    strategy: "MA", "RSI", or "BB"
    symbols: list of tickers
    metrics: dict { 'pnl': ..., 'cagr': ..., 'sharpe': ..., 'max_dd': ... }
    per_stock: list of dicts from multi-backtest
    """

    prompt = f"""
You are a quantitative trading analyst. Summarize the following backtest results.

STRATEGY: {strategy}
SYMBOLS: {symbols}

PORTFOLIO METRICS:
- Realized PnL: {metrics['pnl']:.2f}
- CAGR: {metrics['cagr']:.4f}
- Sharpe Ratio: {metrics['sharpe']:.4f}
- Max Drawdown: {metrics['max_dd']:.4f}

"""

    if per_stock is not None:
        prompt += "PER-STOCK BREAKDOWN:\n"
        for s in per_stock:
            prompt += f"- {s['Symbol']}: PnL={s['PnL']:.2f}, Trades={s['Trades']}\n"

    prompt += """
Generate a clear professional analysis covering:
1. Why the strategy performed the way it did.
2. What caused high or low Sharpe ratio.
3. Explanation of drawdowns.
4. Strengths and weaknesses of the strategy.
5. Situations where this strategy works best.
6. Recommendations for improving performance.
Keep the analysis concise and insightful.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return response.choices[0].message.content