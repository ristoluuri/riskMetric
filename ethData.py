import requests
import pandas as pd
import time

def get_bitstamp_ohlc(pair='ethusd', interval='86400', limit=1000, end=None):
    url = f'https://www.bitstamp.net/api/v2/ohlc/{pair}/'
    params = {
        'step': interval,
        'limit': limit,
    }
    if end:
        params['end'] = end
    response = requests.get(url, params=params)
    data = response.json()['data']['ohlc']
    df = pd.DataFrame(data)
    if df.empty:
        return None
    df['timestamp'] = pd.to_datetime(df['timestamp'].astype(int), unit='s')
    df['close'] = df['close'].astype(float)
    return df[['timestamp', 'close']]

# Fetch all data loop
all_data = pd.DataFrame()
end_time = int(time.time())  # current time in seconds

while True:
    df = get_bitstamp_ohlc(pair='ethusd', end=end_time)
    if df is None or df.empty:
        break
    all_data = pd.concat([df, all_data], ignore_index=True)
    earliest_ts = int(df['timestamp'].min().timestamp())
    if earliest_ts == end_time:
        break
    end_time = earliest_ts - 1  # move back in time
    print(f"Downloaded data up to: {df['timestamp'].min().date()}")

# Clean up and save
all_data.drop_duplicates(subset='timestamp', inplace=True)
all_data.sort_values(by='timestamp', inplace=True)
all_data.to_csv("bitstamp_ethusd_full_daily.csv", index=False)
print(f"Done! Total ETH/USD days downloaded: {len(all_data)}")
