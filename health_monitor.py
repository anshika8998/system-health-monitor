import psutil #read CPU,memory, disk info
import smtplib #send emails
import logging # writes to log file
from datetime import datetime #current date and time
from email.mime.text import MIMEText #formats email as text
from email.mime.multipart import MIMEMultipart #builds email with subject + body

#-----CONFIGURATION------------------
THRESHOLD = 85   # alert at 85% usage
ALERT_EMAIL = "you@example.com" # who receives the alert
SMTP_SERVER = "smtp.example.com" # Gmail's mail server address
SMTP_PORT = 587 # door numb to coonect to gmail
SMTP_USER = "you@gmail.com" # your gmail address
SMTP_PASSWORD = "your_app_password" # password for gmail
LOG_FILE = "system_health.log" # log saved in your project folder
HOSTNAME = "Anshika-laptop" # your machine name
#------------------------------------

#----------LOGGING SETUP-------------
#Every time your script runs it should write a record of what happened- like a diary.

logging.basicConfig( 
    level=logging.INFO, # record info, warning, error, critical
    format='%(asctime)s - %(levelname)s - %(message)s', # date/time , info or warning , msg
    handlers=[ # decides where the log goes
        logging.FileHandler(LOG_FILE), # save to system_health.log file
        logging.StreamHandler() # print to terminal
    ]
)
logger = logging.getLogger(__name__) # holds script name 
#----------------------------------------------

#---------- SEND ALERT ------------------------
def send_alert(subject,message): # define fun
    try: 
        # Build the email
        email = MIMEMultipart() # create new empty email object
        email['From'] = SMTP_USER 
        email['To'] = ALERT_EMAIL
        email['Subject'] = f"[ALERT] {HOSTNAME} - {subject}" # Fills in email headers
        body = f"""
System Health Alert
===================
Host      : {HOSTNAME}
Time      : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  

{message}

-- System Health Monitor
        """
        email.attach(MIMEText(body, 'plain')) # attach the body text to the email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server: # opens a connection to Gmail's server
            server.starttls() # enables encryption on the connection
            server.login(SMTP_USER, SMTP_PASSWORD) # logs into gmail with your details
            server.sendmail(SMTP_USER, ALERT_EMAIL, email.as_string()) # sends the email

        logger.info(f"Alert email sent to {ALERT_EMAIL}")
    except Exception as e:
        logger.warning(f"Email failed: {e}")
# ----------------------------

# -------- CHECK CPU --------
def check_cpu(): # define fun
    cpu_usage = psutil.cpu_percent(interval=1) # read cpu usage for 1 sec
    logger.info(f"CPU Usage: {cpu_usage}%") # logs the result every time
    if cpu_usage >= THRESHOLD:
        # Get top 5 processes by CPU
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']): #loops through every process on your comp
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        # Sort by CPU usage, get top 5
        top_procs = sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:5]

        # Format process list
        proc_list = "\n".join([
            f"  PID: {p['pid']:<6} CPU: {p['cpu_percent']:<6}% Name: {p['name']}"
            for p in top_procs
        ])

        logger.warning(f"ALERT: High CPU Usage: {cpu_usage}%")
        send_alert(
            f"High CPU Usage: {cpu_usage}%",
            f"CPU usage is at {cpu_usage}% which is above threshold of {THRESHOLD}%\n\nTop CPU consuming processes:\n{proc_list}"
        )
# ---------------------------

# -------- CHECK MEMORY --------

def check_memory():
    memory = psutil.virtual_memory()
    mem_usage = memory.percent
    mem_used = round(memory.used / (1024 * 1024), 1)
    mem_total = round(memory.total / (1024 * 1024), 1)

    logger.info(f"Memory Usage: {mem_usage}% ({mem_used}MB / {mem_total}MB)")

    if mem_usage >= THRESHOLD:
        # Get top 5 processes by memory
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        top_procs = sorted(processes, key=lambda x: x['memory_percent'], reverse=True)[:5]

        proc_list = "\n".join([
            f"  PID: {p['pid']:<6} MEM: {p['memory_percent']:<6.1f}% Name: {p['name']}"
            for p in top_procs
        ])

        logger.warning(f"ALERT: High Memory Usage: {mem_usage}%")
        send_alert(
            f"High Memory Usage: {mem_usage}%",
            f"Memory usage is at {mem_usage}% ({mem_used}MB used of {mem_total}MB)\nThreshold is {THRESHOLD}%\n\nTop memory consuming processes:\n{proc_list}"
        )
# ------------------------------
# -------- CHECK DISK --------
def check_disk():
    partitions = psutil.disk_partitions()

    for partition in partitions:
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_usage = usage.percent
            disk_used = round(usage.used / (1024 * 1024 * 1024), 1)
            disk_total = round(usage.total / (1024 * 1024 * 1024), 1)

            logger.info(f"Disk Usage [{partition.mountpoint}]: {disk_usage}% ({disk_used}GB / {disk_total}GB)")

            if disk_usage >= THRESHOLD:
                logger.warning(f"ALERT: High Disk Usage on {partition.mountpoint}: {disk_usage}%")
                send_alert(
                    f"High Disk Usage on {partition.mountpoint}: {disk_usage}%",
                    f"Disk usage on '{partition.mountpoint}' is at {disk_usage}%\n({disk_used}GB used of {disk_total}GB)\nThreshold is {THRESHOLD}%"
                )

        except PermissionError:
            pass
# ----------------------------

# -------- MAIN --------

def main():
    logger.info("--- Health check started ---")
    print("\n===== System Health Summary =====")
    print(f"Host      : {HOSTNAME}")
    print(f"Date      : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Threshold : {THRESHOLD}%")
    print("=================================\n")

    check_cpu()
    check_memory()
    check_disk()

    logger.info("--- Health check complete ---")

if __name__ == "__main__":
    main()
# ----------------------