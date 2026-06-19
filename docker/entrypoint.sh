#!/bin/bash
set -e

# Only run DB init for the API service (not worker/beat/flower)
if [[ "$1" == "uvicorn"* ]]; then
  echo "API service detected — running DB initialization..."

  # Wait for PostgreSQL using Python (no psql dependency needed)
  python3 -c "
import time, psycopg2
for i in range(30):
    try:
        conn = psycopg2.connect('postgresql://postgres:postgres@db:5432/news_digest')
        conn.close()
        print('PostgreSQL is ready.')
        break
    except Exception:
        time.sleep(2)
else:
    raise Exception('PostgreSQL not ready after 60s')
  "

  # Enable pgvector extension and init DB
  python3 -c "
import psycopg2
conn = psycopg2.connect('postgresql://postgres:postgres@db:5432/news_digest')
conn.autocommit = True
conn.cursor().execute('CREATE EXTENSION IF NOT EXISTS vector')
conn.close()
print('pgvector extension enabled.')
  "

  python scripts/init_db.py
  echo "Initialization complete."
fi

exec "$@"
