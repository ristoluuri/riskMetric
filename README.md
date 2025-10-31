# Risk Metric — ETH Weekly Risk Indicator

This project analyzes **Ethereum (ETH) weekly price data** and produces a **risk metric visualization** based on EMA deviation and RSI.  
It also includes a data-fetching script for Bitstamp candlestick data.

---

## Project Structure
```bash
├─ ethData.py # Fetches daily ETH candlestick data from Bitstamp
├─ risk_metric_plot.py # Calculates weekly EMA/RSI-based risk and visualizes it
├─ bitstamp_ethusd_full_daily.csv # Saved historical ETH daily data (ignored in Git)
├─ README.md
└─ .gitignore
```
---

## 🛠 Features

### ethData.py
- Fetches **daily OHLCV data** for ETH/USD from Bitstamp API  
- Saves data to CSV for later analysis  

### risk_metric_plot.py
- Loads daily ETH price CSV  
- Resamples to weekly prices (Sunday close)  
- Calculates **200-week EMA** and log ratio of price/EMA  
- Calculates **14-week RSI**  
- Combines EMA deviation and RSI into a single **risk metric**  
- Visualizes ETH price with **discrete 10-color risk map**  
- Interactive radio buttons to filter by risk levels  

---

## Tech Stack

- Python 3.x  
- Pandas & NumPy (data manipulation)  
- Matplotlib (plotting, interactive visualization)  

---

## Getting Started

1. Clone the repo:

```bash
git clone https://github.com/ristoluuri/riskMetric.git
cd riskMetric
```

# Install dependencies:
```bash
pip install pandas numpy matplotlib
```

# Install dependencies:
```bash
python ethData.py
```

# Install dependencies:
```bash
python ethRiskMetric.py
```

# Usage Notes

Scripts are intended for educational and research purposes

Data fetched from Bitstamp public API

Risk metric is for illustrative purposes only, not financial advice

# About Me

Self-taught developer exploring crypto data analysis, technical indicators, and Python automation.
Focus on practical tools for market research, visualization, and decision-making.