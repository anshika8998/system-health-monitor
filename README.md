# System Health Monitor

A Python script that monitors CPU, Memory, and Disk usage and sends email alerts when usage crosses 85%.

## Tools Used
- Python 3
- psutil
- smtplib
- logging

## How to Run

1. Install dependency
pip install psutil

2. Update settings in health_monitor.py
ALERT_EMAIL = "you@example.com"
SMTP_USER = "you@gmail.com"
SMTP_PASSWORD = "your_app_password"

3. Run the script
python health_monitor.py

## Sample Output
2026-05-23 00:05:44 - INFO - CPU Usage: 33.8%
2026-05-23 00:05:44 - INFO - Memory Usage: 65.7% (10562.3MB / 16077.7MB)
2026-05-23 00:05:44 - INFO - Disk Usage [C:\]: 32.0% (152.3GB / 475.8GB)

## Author
Anshika
GitHub: https://github.com/anshika8998
