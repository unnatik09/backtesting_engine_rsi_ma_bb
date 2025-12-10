## 📈 Backtesting Engine — Multi-Asset Strategy Simulator

A fully featured Python + Streamlit backtesting engine supporting MA, RSI-2 and Bollinger Bands strategies with LLM-powered performance analysis (including transaction costs).

### 🚀 Features

🔹 **Strategy Support**
	•	Moving Average Crossover (MA)
	•	RSI-2 Mean Reversion Strategy
	•	Bollinger Bands (BB)

🔹 **Portfolio Backtesting**
	•	Single-stock and multi-stock modes
	•	Trade execution simulation with transaction costs
	•	Portfolio-level equity curve
	•	Per-stock PnL & trade stats

🔹 **Performance Metrics**

Automatically computes:
	•	CAGR
	•	Sharpe Ratio
	•	Max Drawdown
	•	Rolling Sharpe (252-day window)
	•	Daily PnL Curve

🔹 **Visualization (Plotly)**
	•	Equity Curve
	•	Rolling Sharpe Curve
	•	Daily PnL Curve
	•	Responsive UI with Streamlit

🔹 **LLM-Based Strategy Summary (Groq API)**
	•	Automatic professional analysis of:
	•	Strategy behavior
	•	Drawdowns
	•	Sharpe performance
	•	Market regime sensitivity
	•	Strengths & weaknesses
	•	Suggestions for improvement

Uses llama-3.3-70b-versatile.

### Following are the images of the streamlit app
<img width="578" height="1292" alt="image" src="https://github.com/user-attachments/assets/6fd5927f-de3b-4378-a409-931e968534d1" /> <br>
input bar

<img width="1536" height="1134" alt="image" src="https://github.com/user-attachments/assets/96f771c9-c293-4adb-8e66-c16c79f5876e" /> <br>
Metrics + LLM summary

<img width="1536" height="1102" alt="image" src="https://github.com/user-attachments/assets/5e51a981-706b-449e-960c-882fa9c043bf" /> <br>
Equity curve

<img width="1536" height="1076" alt="image" src="https://github.com/user-attachments/assets/8c61ee5f-cd8e-44e8-9ccc-daa0d5503694" /> <br>
rolling sharpe curve
