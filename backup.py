import pyodbc
import threading
import time
from datetime import datetime
import hashlib

from dotenv import load_dotenv
import os

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

job_running = False
last_finished_time = None

# Подключение к серверу
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=10.7.6.57;"
    "DATABASE=msdb;"
    f"UID={DB_USER};"
    f"PWD={DB_PASSWORD};"
    "MARS_Connection=yes;"
)

def start_job():
    global job_running
    job_running = True
    try:
        conn = pyodbc.connect(conn_str, autocommit=True)
        cursor = conn.cursor()

        cursor.execute("""
            EXEC msdb.dbo.sp_start_job @job_name = ?
        """, ('CapitalDB Full backup',))

        
        #time.sleep(600)

    except Exception as e:
        print(f"Ошибка при запуске Job: {e}")
    #finally:
        #job_running = False

def start_job_threaded():
    thread = threading.Thread(target=start_job)
    thread.start()

def reset_progress():
    global job_running, last_finished_time
    job_running = False
    last_finished_time = None

def get_progress():
    global last_finished_time, job_running

    if not job_running:
        if last_finished_time:
            return 100, f'Бекап завершен. {last_finished_time.strftime("%Y-%m-%d %H:%M:%S")}'
        else:
            return 0, 'Еще не запущен бекап'

    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT percent_complete
            FROM sys.dm_exec_requests
            WHERE command IN ('BACKUP DATABASE', 'RESTORE DATABASE')
        """)
        row = cursor.fetchone()
        if row:
            return int(row.percent_complete), 'В процессе'
        else:
            last_finished_time = datetime.now()
            threading.Timer(300, reset_progress).start()  # сброс через 5 минуты
            return 100, f'Бекап завершен. {last_finished_time.strftime("%Y-%m-%d %H:%M:%S")}'
    except Exception as e:
        return 0, f'Ошибка: {e}'

#Получение пользователя из АБС
def encode_password(password):
    sha1 = hashlib.sha1()
    sha1.update(password.encode('ascii'))
    return sha1.hexdigest()

def check_user(username, password):
    hashed = encode_password(password)

    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=10.7.6.57;"
            "DATABASE=CapitalDB;"
            f"UID={DB_USER};"
            f"PWD={DB_PASSWORD};"
        )
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1 FROM Users 
            WHERE UserName = ? AND Password = ?
        """, username, hashed)

        result = cursor.fetchone()
        conn.close()

        return result is not None

    except Exception as e:
        print(f"Ошибка при проверке пользователя: {e}")
        return False