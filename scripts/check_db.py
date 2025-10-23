import os
import time
from dotenv import load_dotenv

load_dotenv()

host = os.getenv("MYSQL_HOST", "127.0.0.1")
port = int(os.getenv("MYSQL_PORT", "3306"))
user = os.getenv("MYSQL_USER", "root")
password = os.getenv("MYSQL_PASSWORD", "root")
db = os.getenv("MYSQL_DB", "busca_aluguel")

print(f"Checking MySQL connection to {host}:{port}, db={db} ...")

def try_connect():
    import pymysql
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db,
        connect_timeout=10,
        read_timeout=20,
        write_timeout=20,
    )
    with conn.cursor() as cur:
        cur.execute("SELECT 1")
        cur.fetchone()
    conn.close()

attempts = 8
delay = 0.5
for i in range(1, attempts+1):
    try:
        try_connect()
        print("DB OK")
        break
    except Exception as e:
        print(f"Attempt {i}/{attempts} failed: {e}")
        if i == attempts:
            raise
        time.sleep(delay)
        delay = min(delay * 2, 5)

