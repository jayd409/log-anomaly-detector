import sys
sys.path.insert(0, 'src')

from data import generate_logs
from detector import detect, ip_summary
from charts import (hourly_volume, status_distribution, top_suspicious_ips,
                    anomaly_score_distribution, response_time_outliers, severity_breakdown)
from utils import save_html
from database import save_to_db, query

df = generate_logs(45000, 90)
df_anomalies = detect(df)

save_to_db(df_anomalies, 'logs')

ip_summary_df = ip_summary(df_anomalies)

charts = [
    ('Hourly Request Volume', hourly_volume(df_anomalies)),
    ('Status Code Distribution', status_distribution(df_anomalies)),
    ('Top Suspicious IPs', top_suspicious_ips(ip_summary_df)),
    ('Anomaly Score Distribution', anomaly_score_distribution(df_anomalies)),
    ('Response Time Outliers', response_time_outliers(df_anomalies)),
    ('Severity Breakdown', severity_breakdown(df_anomalies))
]

total_logs = len(df_anomalies)
anomalies = (df_anomalies['anomaly_score'] > 0).sum()
critical_ips = (ip_summary_df['severity'] == 'High').sum()

kpis = [
    ('Total Logs', str(total_logs)),
    ('Anomalies Detected', str(anomalies)),
    ('Critical IPs', str(int(critical_ips))),
]

save_html(charts, 'Security & Anomaly Detection', kpis, 'outputs/security_dashboard.html')

# --- SQL Analytics (SQLite) ---
print("\n--- SQL Analytics (SQLite) ---")

# Anomalies by hour of day
hourly_anomalies = query("""
    SELECT hour, COUNT(*) as anomalies, AVG(anomaly_score) as avg_score
    FROM logs WHERE anomaly_score > 0
    GROUP BY hour ORDER BY anomalies DESC
""")
print("\nAnomalies by Hour of Day:")
print(hourly_anomalies.to_string(index=False))

# Status code distribution
status_dist = query("""
    SELECT status, COUNT(*) as count, ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM logs), 2) as percentage
    FROM logs
    GROUP BY status ORDER BY count DESC
""")
print("\nStatus Code Distribution:")
print(status_dist.to_string(index=False))

# Top IPs by request count
top_ips = query("""
    SELECT ip, COUNT(*) as request_count, MAX(anomaly_score) as max_anomaly_score, severity
    FROM logs GROUP BY ip ORDER BY request_count DESC LIMIT 10
""")
print("\nTop 10 IPs by Request Count:")
print(top_ips.to_string(index=False))

print(f"\nTotal logs: {total_logs} | Anomalies: {anomalies} | Critical IPs: {critical_ips}")
