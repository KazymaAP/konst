#!/usr/bin/env python3
"""Initialize SQLite database using the repository schema.

Usage:
  python backend/init_db.py
"""
import os
import sqlite3
from pathlib import Path


SCHEMA_PATH = Path(__file__).resolve().parent.parent / 'backend' / 'schema.sql'
DB_PATH = os.environ.get('DATABASE_PATH', 'db.sqlite3')

def main():
    print(f"Initializing SQLite DB at {DB_PATH} using schema from {SCHEMA_PATH}")
    if not SCHEMA_PATH.exists():
        print("Schema file not found. Aborting.")
        return 1
    conn = sqlite3.connect(DB_PATH)
    try:
        with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()
        print("Schema applied successfully.")
    except Exception as e:
        print(f"Error applying schema: {e}")
        return 2
    finally:
        conn.close()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
