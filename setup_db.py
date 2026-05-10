import os
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv('DB_HOST'),
    port=int(os.getenv('DB_PORT')),
    dbname=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD'),
)

with conn:
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO analytics.dim_client
                (client_key, client_id, company_name, ico, country, city,
                 contact_person, email, loaded_at)
            VALUES
                ('81f426e01386c542e1f6e46a94b91dd3',
                 '00000000-0000-0000-0000-000000000002',
                 'TestShop s.r.o.', 99999999, 'SK', 'Košice',
                 'Test User', 'test@testshop.sk', %s)
            ON CONFLICT DO NOTHING
        """, (datetime.now(timezone.utc),))
        print("Empty client inserted (or already exists).")

conn.close()
