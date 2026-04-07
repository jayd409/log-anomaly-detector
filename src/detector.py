import pandas as pd
import numpy as np

def zscore_flag(series, threshold=3.0):
    """Flag values that are more than threshold std devs from mean."""
    m, s = series.mean(), series.std()
    return np.abs((series - m) / (s + 1e-8)) > threshold

def detect(df):
    """Detect anomalies in log data using statistical methods."""
    df = df.copy()
    df['ts'] = pd.to_datetime(df['timestamp'])
    df['hour'] = df['ts'].dt.hour

    # Per-IP request counts
    ip_counts = df.groupby('ip')['timestamp'].transform('count')
    df['ip_volume_z'] = (ip_counts - ip_counts.mean()) / (ip_counts.std() + 1e-8)

    # High response time
    df['slow_flag'] = zscore_flag(df['response_ms'], 2.8)

    # Large data transfer
    df['exfil_flag'] = zscore_flag(df['bytes_sent'], 3.0)

    # Auth failures per IP
    auth_fails = df[df['status'] == 401].groupby('ip').size()
    df['auth_fail_count'] = df['ip'].map(auth_fails).fillna(0)
    df['brute_force_flag'] = df['auth_fail_count'] >= 8

    # 404 volume (port scanning proxy)
    not_found = df[df['status'] == 404].groupby('ip').size()
    df['scan_flag'] = df['ip'].map(not_found).fillna(0) >= 20

    # Composite anomaly score
    df['anomaly_score'] = (
        df['ip_volume_z'].clip(0, 5) * 2
        + df['slow_flag'].astype(int) * 3
        + df['exfil_flag'].astype(int) * 5
        + df['brute_force_flag'].astype(int) * 8
        + df['scan_flag'].astype(int) * 6
    )
    df['severity'] = pd.cut(df['anomaly_score'],
        bins=[-1, 0, 5, 12, 99], labels=['Normal', 'Low', 'Medium', 'High'])
    return df

def ip_summary(df):
    """Summarize top suspicious IPs."""
    flagged = df[df['anomaly_score'] > 0]
    return (flagged.groupby('ip')
            .agg(total_requests=('timestamp', 'count'),
                 max_score=('anomaly_score', 'max'),
                 auth_fails=('auth_fail_count', 'max'),
                 severity=('severity', lambda x: x.value_counts().index[0] if len(x) > 0 else 'Normal'))
            .sort_values('max_score', ascending=False)
            .head(15).reset_index())
