"""Quick check that config.ini MySQL credentials work."""

import configparser
import sys
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config.ini"


def main() -> int:
    if not CONFIG.exists():
        print(f"Missing {CONFIG}")
        print("Copy config.ini.example to config.ini and set your password.")
        return 1

    parser = configparser.ConfigParser()
    parser.read(CONFIG)
    if "mysql" not in parser:
        print("config.ini has no [mysql] section")
        return 1

    cfg = parser["mysql"]
    host = cfg.get("host", "localhost")
    user = cfg.get("user", "root")
    password = cfg.get("password", "")
    database = cfg.get("database", "")

    print(f"Trying {user}@{host} / database={database!r} ...")
    try:
        conn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=database or None,
            connect_timeout=5,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        conn.close()
        print("OK — MySQL login works. Restart the API: python main.py")
        return 0
    except Exception as exc:
        print("FAILED:", exc)
        print()
        print("Fix: edit config.ini password (and user/database if needed).")
        print("Then run this script again until you see OK.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
