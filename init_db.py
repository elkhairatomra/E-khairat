"""Create the SQLite database file with the schema. Safe to run repeatedly."""
from common.config import default_db_path
from common.db import init_db

if __name__ == "__main__":
    path = default_db_path()
    init_db(path)
    print(f"Database ready: {path}")
