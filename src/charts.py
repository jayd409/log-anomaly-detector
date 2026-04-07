import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from detector import detect, ip_summary

def hourly_volume(df):
    """Chart 1: Hourly request volume with anomalies highlighted."""
    hourly = df.groupby('hour').size()
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ['red' if h in df[df['anomaly_score'] > 5]['hour'].values else 'steelblue'
              for h in hourly.index]
    ax.bar(hourly.index, hourly.values, color=colors)
    ax.set_title('Hourly Request Volume', fontsize=12, fontweight='bold')
    ax.set_xlabel('Hour of Day')
    ax.set_ylabel('Requests')
    return fig

def status_distribution(df):
    """Chart 2: Status code distribution."""
    status_counts = df['status'].value_counts()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%',
           colors=['green', 'orange', 'red', 'gray', 'purple', 'brown', 'pink'])
    ax.set_title('Status Code Distribution', fontsize=12, fontweight='bold')
    return fig

def top_suspicious_ips(ip_summary_df):
    """Chart 3: Top suspicious IPs colored by severity."""
    severity_colors = {'Low': 'yellow', 'Medium': 'orange', 'High': 'red', 'Normal': 'green'}
    colors = [severity_colors.get(s, 'gray') for s in ip_summary_df['severity']]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(ip_summary_df['ip'], ip_summary_df['max_score'], color=colors)
    ax.set_title('Top 15 Suspicious IPs', fontsize=12, fontweight='bold')
    ax.set_xlabel('Max Anomaly Score')
    return fig

def anomaly_score_distribution(df):
    """Chart 4: Anomaly score distribution."""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df[df['anomaly_score'] > 0]['anomaly_score'], bins=40, color='coral', edgecolor='black')
    ax.set_title('Anomaly Score Distribution', fontsize=12, fontweight='bold')
    ax.set_xlabel('Anomaly Score')
    ax.set_ylabel('Frequency')
    return fig

def response_time_outliers(df):
    """Chart 5: Response time outliers (flagged in red)."""
    fig, ax = plt.subplots(figsize=(10, 5))
    normal = df[df['slow_flag'] == False]
    flagged = df[df['slow_flag'] == True]
    ax.scatter(range(len(normal)), normal['response_ms'], alpha=0.5, s=10, label='Normal', color='blue')
    if len(flagged) > 0:
        flagged_idx = [i for i, x in enumerate(df['slow_flag']) if x]
        ax.scatter(flagged_idx[:1000], flagged['response_ms'].head(1000), alpha=0.7, s=20,
                   label='Outlier', color='red')
    ax.set_title('Response Time Outliers', fontsize=12, fontweight='bold')
    ax.set_xlabel('Log Index')
    ax.set_ylabel('Response Time (ms)')
    ax.legend()
    return fig

def severity_breakdown(df):
    """Chart 6: Severity breakdown (donut)."""
    severity_counts = df['severity'].value_counts()
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = ['green', 'yellow', 'orange', 'red']
    wedges, texts, autotexts = ax.pie(severity_counts.values, labels=severity_counts.index,
                                        autopct='%1.1f%%', colors=colors[:len(severity_counts)],
                                        pctdistance=0.85)
    centre_circle = plt.Circle((0, 0), 0.70, fc='white')
    ax.add_artist(centre_circle)
    ax.set_title('Severity Breakdown', fontsize=12, fontweight='bold')
    return fig
