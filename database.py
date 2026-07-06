import sqlite3

def init_db():
    conn = sqlite3.connect("users.db", check_same_thread=False)
    cursor = conn.cursor()
    # Drops the old table if it exists to clean out duplicate name errors
    cursor.execute("DROP TABLE IF EXISTS progress")
    cursor.execute("""
    CREATE TABLE progress(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        score INTEGER
    )
    """)
    conn.commit()
    conn.close()

def save_score(name, score):
    conn = sqlite3.connect("users.db", check_same_thread=False)
    cursor = conn.cursor()
    cleaned_name = name.strip()
    
    # Insert or replace directly handles avoiding duplicate names
    cursor.execute(
        "INSERT OR REPLACE INTO progress(name, score) VALUES(?, ?)",
        (cleaned_name, score)
    )
    conn.commit()
    conn.close()

def get_scores():
    conn = sqlite3.connect("users.db", check_same_thread=False)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, name, score FROM progress")
        data = cursor.fetchall()
    except sqlite3.OperationalError:
        data = []
    conn.close()
    return data

# Auto-initialize on import
init_db()