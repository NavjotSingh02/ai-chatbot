import sqlite3
from datetime import datetime

DB_NAME = "chatbot.db"


# ================= CONNECTION =================

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # allows dict-like access
    return conn


# ================= INIT DATABASE =================

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Chats table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT
        )
    """)

    # Messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            role TEXT,
            content TEXT,
            timestamp TEXT,
            FOREIGN KEY(chat_id) REFERENCES chats(id)
        )
    """)

    conn.commit()
    conn.close()


# ================= CREATE CHAT =================

def create_chat():
    conn = get_connection()
    cursor = conn.cursor()

    created_at = datetime.now().isoformat()

    cursor.execute(
        "INSERT INTO chats (created_at) VALUES (?)",
        (created_at,)
    )

    conn.commit()
    chat_id = cursor.lastrowid
    conn.close()

    return chat_id


# ================= GET ALL CHATS =================

def get_all_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM chats ORDER BY id DESC")
    chats = cursor.fetchall()

    conn.close()

    return [
        {
            "id": chat["id"],
            "created_at": chat["created_at"]
        }
        for chat in chats
    ]


# ================= SAVE MESSAGE =================

def save_message(chat_id, role, content):
    conn = get_connection()
    cursor = conn.cursor()

    timestamp = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO messages (chat_id, role, content, timestamp)
        VALUES (?, ?, ?, ?)
    """, (chat_id, role, content, timestamp))

    conn.commit()
    conn.close()


# ================= GET MESSAGES =================

def get_messages(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content, timestamp
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,))

    messages = cursor.fetchall()
    conn.close()

    return [
        {
            "role": message["role"],
            "content": message["content"],
            "timestamp": message["timestamp"]
        }
        for message in messages
    ]