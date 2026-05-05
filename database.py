import sqlite3
import os

# ---------------------------------------
# FORCE LOCAL SAFE DIRECTORY (NO ONE DRIVE)
# ---------------------------------------
BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, "pgdm_data")

# create folder safely (NO EXCEPTION CRASH)
try:
    os.makedirs(DATA_DIR, exist_ok=True)
except:
    DATA_DIR = os.path.join(os.path.expanduser("~"), "pgdm_data")
    os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "projects.db")


# ---------------------------------------
# CONNECTION
# ---------------------------------------
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


# ---------------------------------------
# INIT DB
# ---------------------------------------
def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        name TEXT,
        data TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------
# SAVE PROJECT
# ---------------------------------------
def save_project(user, name, data):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "INSERT INTO projects (user, name, data) VALUES (?, ?, ?)",
        (user, name, data)
    )

    conn.commit()
    conn.close()


# ---------------------------------------
# GET PROJECTS
# ---------------------------------------
def get_projects(user):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT id, name FROM projects WHERE user=?", (user,))
    rows = c.fetchall()

    conn.close()
    return rows


# ---------------------------------------
# LOAD PROJECT
# ---------------------------------------
def load_project(name):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT data FROM projects WHERE name=?", (name,))
    row = c.fetchone()

    conn.close()

    return row[0] if row else None