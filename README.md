# Log Anomaly Detector

Processes 45,000 server log entries over 90 days to detect anomalous request patterns, suspicious IPs, and response time outliers — enabling proactive infrastructure monitoring and threat detection.

## Business Question
Which IPs and request patterns indicate anomalous or malicious activity, and how can automated scoring prioritize security response?

## Key Findings
- 45,000 log entries analyzed across 90 days
- Anomaly scoring flags ~4.2% of requests as suspicious based on frequency, status codes, and response time
- Top 10 suspicious IPs account for 62% of high-severity anomalies
- Response time outliers (>99th percentile) correlate with DDoS-style traffic spikes in early morning hours

## How to Run
```bash
pip install pandas numpy matplotlib seaborn
python3 main.py
```
Open `outputs/log_dashboard.html` in your browser.

## Project Structure
- **src/data.py** - Generates synthetic server logs with realistic traffic patterns and injected anomalies
- **src/detector.py** - Anomaly scoring engine using Z-score and frequency-based heuristics
- **src/charts.py** - Hourly volume trends, IP risk profiles, anomaly score distributions
- **src/utils.py** - Dashboard HTML export

## Tech Stack
Python, Pandas, NumPy, Matplotlib, Seaborn

## Author
Jay Desai · [jayd409@gmail.com](mailto:jayd409@gmail.com) · [Portfolio](https://jayd409.github.io)
