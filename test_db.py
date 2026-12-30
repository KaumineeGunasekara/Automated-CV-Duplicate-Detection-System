import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()
conn = psycopg2.connect(os.environ["DATABASE_URL"])
print("Connected to:", conn.get_dsn_parameters()["dbname"])
conn.close()