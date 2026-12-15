#!/usr/bin/env bash
set -e

echo "Waiting for MySQL at ${MYSQL_HOST:-db}:${MYSQL_PORT:-3306}..."
python - <<'PY'
import os, time, pymysql
host = os.environ.get("MYSQL_HOST", "db")
port = int(os.environ.get("MYSQL_PORT", "3306"))
user = os.environ.get("MYSQL_USER", "hotel_user")
password = os.environ.get("MYSQL_PASSWORD", "")
db = os.environ.get("MYSQL_DATABASE", "hotel_concierge")

for attempt in range(30):
    try:
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db)
        conn.close()
        print("MySQL is ready.")
        break
    except Exception as exc:
        print(f"Attempt {attempt + 1}/30 waiting for MySQL: {exc}")
        time.sleep(2)
else:
    raise SystemExit("Timed out waiting for MySQL.")
PY

python manage.py migrate --noinput
python manage.py seed_hotel_data
python manage.py collectstatic --noinput

exec "$@"
