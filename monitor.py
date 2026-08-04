import os
import sys
import json
import time
import psutil
import socket
import logging
import smtplib
from email.mime.text import MIMEText

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
LOG_PATH = os.path.join(BASE_DIR, "monitor.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler(sys.stdout)
    ]
)

def load_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception as e:
        logging.critical(f"Failed to load config.json: {e}")
        sys.exit(1)

CONFIG = load_config()
alert_queue = []
alert_states = {"NETWORK": False, "CPU": False, "RAM": False, "DISK": False}

def send_email_alert(alert_type, details):
    msg = MIMEText(f"Incident auto-detected on infrastructure.\n\nDetails:\n{details}")
    msg['From'] = CONFIG["from_email"]
    msg['To'] = CONFIG["to_email"]
    msg['Subject'] = f"🚨 INFRASTRUCTURE ALERT: {alert_type}"
    try:
        # Enforce strict 5 second drop window on Mailtrap connection
        server = smtplib.SMTP(CONFIG["smtp_server"], CONFIG["port"], timeout=5)
        server.starttls()
        server.login(CONFIG["username"], CONFIG["password"])
        server.sendmail(CONFIG["from_email"], CONFIG["to_email"], msg.as_string())
        server.quit()
        logging.info(f"[NOTIFY SUCCESS]: Alert pushed for {alert_type}")
        return True
    except Exception as e:
        logging.error(f"[NOTIFY ERROR]: Cannot connect to Mailtrap: {e}")
        return False

def check_network_connectivity(host="8.8.8.8", port=53, timeout=2):
    """Enforces an immediate socket handshake limit to prevent Windows loop freezes."""
    try:
        # Force strict timeout boundary
        socket.setdefaulttimeout(timeout)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((host, port))
        return True
    except (socket.timeout, OSError):
        return False

def process_alert_queue():
    """Flushes backlogged network outage events cleanly from RAM memory arrays."""
    global alert_queue
    if not alert_queue:
        return

    logging.info(f"[QUEUE]: Processing {len(alert_queue)} backlogged alert tasks...")
    remaining_alerts = []
    
    for alert in alert_queue:
        if not send_email_alert(alert['type'], alert['details']):
            remaining_alerts.append(alert)
            
    alert_queue = remaining_alerts

def monitor_system():
    limits = CONFIG["thresholds"]
    logging.info("=========================================")
    logging.info("   MONITOR ENGINE LAUNCHED (FIXED NET)   ")
    logging.info("=========================================")
    
    try:
        while True:
            cpu_usage = psutil.cpu_percent(interval=1)
            ram_usage = psutil.virtual_memory().percent
            disk_usage = psutil.disk_usage('/').percent
            is_online = check_network_connectivity()
            
            timestamp_str = time.strftime('%Y-%m-%d %H:%M:%S')
            net_symbol = "🟢" if is_online else "🔴"
            
            # Write structured telemetry record out for app.py parser matching
            with open(LOG_PATH, "a", encoding="utf-8") as lf:
                lf.write(f"{timestamp_str} [INFO] STATUS | CPU: {cpu_usage}% | RAM: {ram_usage}% | Disk: {disk_usage}% | Net: {net_symbol}\n")
            
            print(f"⏰ [{time.strftime('%H:%M:%S')}] | CPU: {cpu_usage}% | RAM: {ram_usage}% | Disk: {disk_usage}% | Net: {net_symbol}")
            
            # --- Network State Tracking Machine ---
            if not is_online:
                if not alert_states["NETWORK"]:
                    msg = f"[{timestamp_str}] Hardware interface dropped connectivity to DNS root gateways."
                    logging.warning("Incident Event: NETWORK DOWN. Saving log parameters.")
                    alert_queue.append({"type": "NETWORK FAILURE", "details": msg})
                    alert_states["NETWORK"] = True
            else:
                if alert_states["NETWORK"]:
                    logging.info("Network link interface restored.")
                    alert_states["NETWORK"] = False
                process_alert_queue()

            # --- Hardware Profiler Safety Gates ---
            if cpu_usage > limits["cpu_percent"] and not alert_states["CPU"]:
                msg = f"[{timestamp_str}] CPU core processing spiked to {cpu_usage}%"
                if is_online: send_email_alert("HIGH CPU UTILISED", msg)
                else: alert_queue.append({"type": "HIGH CPU UTILISED", "details": msg})
                alert_states["CPU"] = True
            elif cpu_usage <= limits["cpu_percent"]:
                alert_states["CPU"] = False

            if ram_usage > limits["ram_percent"] and not alert_states["RAM"]:
                msg = f"[{timestamp_str}] Virtual RAM footprint reached {ram_usage}%"
                if is_online: send_email_alert("HIGH RAM UTILISED", msg)
                else: alert_queue.append({"type": "HIGH RAM UTILISED", "details": msg})
                alert_states["RAM"] = True
            elif ram_usage <= limits["ram_percent"]:
                alert_states["RAM"] = False
                
            time.sleep(CONFIG["check_interval_seconds"])
    except KeyboardInterrupt:
        logging.info("Monitor closed down cleanly.")

if __name__ == "__main__":
    monitor_system()