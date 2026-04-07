import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

def generate_logs(n=45000, days=90):
    """Generate 45k realistic server log entries over 90 days with real-world anomalies."""
    logs = []

    # Realistic endpoints for SaaS platform
    endpoints = ['/api/login', '/api/products', '/api/checkout', '/api/users',
                 '/api/search', '/admin/dashboard', '/api/orders', '/api/payments', '/health']

    methods = ['GET', 'POST', 'PUT', 'DELETE']

    # Real-world status distribution: 200 ~80%, 404 ~8%, 500 ~3%, 301 ~5%, 403 ~4%
    statuses = [200, 301, 403, 404, 500]
    status_probs = [0.80, 0.05, 0.04, 0.08, 0.03]

    # Realistic customer IPs (not just local networks)
    customer_ips = [f'203.0.{np.random.randint(0,256)}.{np.random.randint(1,256)}'
                   for _ in range(200)]
    admin_ips = ['10.0.1.50', '10.0.1.51', '10.0.1.52']

    for i in range(n):
        ts = datetime(2024, 1, 1) + timedelta(
            seconds=np.random.randint(0, days * 86400))

        # 98% customer IPs, 2% admin
        if np.random.rand() < 0.98:
            ip = np.random.choice(customer_ips)
        else:
            ip = np.random.choice(admin_ips)

        endpoint = np.random.choice(endpoints)
        method = np.random.choice(methods)
        status = np.random.choice(statuses, p=status_probs)

        # Normal response time: 50-300ms (lognormal distribution)
        response_ms = int(np.random.lognormal(4, 0.8))
        response_ms = np.clip(response_ms, 50, 300)

        # Normal bytes sent
        bytes_sent = int(np.random.lognormal(9, 1.0))

        # ANOMALY 1: Spike in 500 errors (server issue) - ~2% of logs in specific time window
        if 10000 <= i < 10500:
            if np.random.rand() < 0.15:
                status = 500
                response_ms = int(np.random.uniform(1500, 3000))

        # ANOMALY 2: Unusual IP with 50+ requests/min pattern (bot/scanner)
        # This IP appears roughly every 900 entries
        if i % 900 < 50:
            ip = '185.220.101.45'  # Tor exit node-like IP
            endpoint = '/api/users'
            status = 403 if np.random.rand() < 0.8 else 200

        # ANOMALY 3: Slow responses >2000ms (DB issue) - ~1% of logs
        if np.random.rand() < 0.01:
            response_ms = int(np.random.uniform(2000, 5000))
            status = 200  # Still succeeds but slowly

        # ANOMALY 4: Many 403s from one IP (scanner detecting admin paths)
        if i % 1200 < 80:
            ip = '192.0.2.100'  # Dedicated scanner IP
            endpoint = '/admin/dashboard'
            status = 403

        logs.append({
            'timestamp': ts.strftime('%Y-%m-%d %H:%M:%S'),
            'ip': ip,
            'endpoint': endpoint,
            'method': method,
            'status': status,
            'response_ms': response_ms,
            'bytes_sent': bytes_sent
        })

    return pd.DataFrame(logs)
