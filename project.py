import json
from db import get_connection


def save_project(name, data):
    conn = get_connection()
    c = conn.cursor()

    c.execute(
        "INSERT INTO projects (name, data) VALUES (?, ?)",
        (name, json.dumps(data))
    )

    conn.commit()
    conn.close()


def get_projects():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT id, name, data FROM projects")
    rows = c.fetchall()

    conn.close()
    return rows