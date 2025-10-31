import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.widgets import RadioButtons

# === Step 1: Load ETH Daily Close Price ===
df = pd.read_csv("bitstamp_ethusd_full_daily.csv")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df.set_index('timestamp', inplace=True)
df = df.sort_index()

# === Step 2: Resample daily data to weekly (Sunday close) ===
weekly_df = df['close'].resample('W-SUN').last().dropna().to_frame()

# === Step 3: Calculate 200-week EMA on weekly data ===
weekly_df['200w_ema'] = weekly_df['close'].ewm(span=200, adjust=False).mean()

# === Step 4: Calculate log ratio of price to 200w EMA ===
weekly_df['price_ema_ratio'] = weekly_df['close'] / weekly_df['200w_ema']
weekly_df['log_ratio'] = np.log10(weekly_df['price_ema_ratio'])

# === Step 5: Define min/max log ratio bounds for risk normalization ===
min_log = -0.155   # ~0.7x EMA (low risk)
max_log = 0.7      # ~5x EMA (high risk)

def clamp_risk(log_val):
    risk = (log_val - min_log) / (max_log - min_log)
    return np.clip(risk, 0, 1)

weekly_df['ema_risk'] = weekly_df['log_ratio'].apply(clamp_risk)

# === Step 6: Calculate RSI (14-week) on weekly data ===
delta = weekly_df['close'].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
avg_gain = gain.rolling(window=14, min_periods=14).mean()
avg_loss = loss.rolling(window=14, min_periods=14).mean()
rs = avg_gain / avg_loss
rsi = 100 - (100 / (1 + rs))
weekly_df['rsi'] = rsi.fillna(50)  # Fill initial NaNs with neutral 50

# Normalize RSI from 0-100 to 0-1 scale and invert so high RSI = high risk
weekly_df['rsi_norm'] = ((weekly_df['rsi'] - 50) / 50).clip(0, 1)

# === Step 7: Combine EMA risk and RSI into final risk metric ===
weight_ema_risk = 0.7
weight_rsi = 0.3
weekly_df['final_risk'] = weight_ema_risk * weekly_df['ema_risk'] + weight_rsi * weekly_df['rsi_norm']

# === Step 8: Define discrete 10-color colormap with intervals ===
colors = [
    '#00008B',  # Dark Blue
    '#00FFFF',  # Cyan
    '#00FF99',  # Aqua Green
    '#008000',  # Green
    '#FFFF00',  # Yellow
    '#FFD700',  # Gold
    '#FFA500',  # Orange
    '#FF0000',  # Red
    '#800080',  # Purple
    '#4B0082',  # Dark Purple (Indigo)
]

# Boundaries define intervals for colors (length = len(colors)+1)
bounds = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]

# Create ListedColormap and BoundaryNorm for discrete colors
cmap = ListedColormap(colors)
norm = BoundaryNorm(bounds, cmap.N)

# === Step 9: Plot setup ===
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(14, 7))
plt.subplots_adjust(left=0.1, right=0.85)  # Leave space on right for buttons

# Plot all data initially using final risk with discrete colormap
scatter = ax.scatter(
    weekly_df.index,
    weekly_df['close'],
    c=weekly_df['final_risk'],
    cmap=cmap,
    norm=norm,
    s=30,
    edgecolors='none',
)
ax.set_yscale('log')

ax.set_title('ETH Risk Metric (Weekly Data, Dark Theme)', color='white')
ax.set_ylabel('ETH Price (USD, Log Scale)', color='white')
ax.set_xlabel('Date', color='white')
ax.tick_params(colors='white')
for spine in ax.spines.values():
    spine.set_color('white')

# Colorbar with discrete intervals
cbar = plt.colorbar(scatter, boundaries=bounds, ticks=bounds, label='Risk Level (0 = Low Risk, 1 = High Risk)')
cbar.ax.yaxis.set_tick_params(color='white')
plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='white')

# === Step 10: Add interactive radio buttons for risk filtering ===
risk_ranges = [
    ('All', (0.0, 1.0)),
    ('0.0 - 0.1', (0.0, 0.1)),
    ('0.1 - 0.2', (0.1, 0.2)),
    ('0.2 - 0.3', (0.2, 0.3)),
    ('0.3 - 0.4', (0.3, 0.4)),
    ('0.4 - 0.5', (0.4, 0.5)),
    ('0.5 - 0.6', (0.5, 0.6)),
    ('0.6 - 0.7', (0.6, 0.7)),
    ('0.7 - 0.8', (0.7, 0.8)),
    ('0.8 - 0.9', (0.8, 0.9)),
    ('0.9 - 1.0', (0.9, 1.0)),
]

rax = plt.axes([0.86, 0.2, 0.12, 0.65], facecolor='black')
labels = [label for label, _ in risk_ranges]
radio = RadioButtons(rax, labels, active=0)

def update(selected_label):
    for label, (low, high) in risk_ranges:
        if label == selected_label:
            break

    if label == 'All':
        mask = weekly_df.index == weekly_df.index  # all True
    else:
        mask = (weekly_df['final_risk'] >= low) & (weekly_df['final_risk'] < high)

    x = mdates.date2num(weekly_df.index[mask])
    y = weekly_df['close'][mask].values
    colors_filtered = weekly_df['final_risk'][mask].values

    scatter.set_offsets(np.c_[x, y])
    scatter.set_array(colors_filtered)
    ax.relim()
    ax.autoscale_view()

    fig.canvas.draw_idle()

radio.on_clicked(update)

plt.show()
