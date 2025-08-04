import sqlite3

conn = sqlite3.connect("anonymous_chat.db", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute('''CREATE TABLE IF NOT EXISTS waiting_users (user_id INTEGER PRIMARY KEY)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS active_chats (
                        user_id INTEGER PRIMARY KEY,
                        partner_id INTEGER)''')
    conn.commit()

def add_to_waiting(user_id):
    cursor.execute("INSERT OR IGNORE INTO waiting_users (user_id) VALUES (?)", (user_id,))
    conn.commit()

def remove_from_waiting(user_id):
    cursor.execute("DELETE FROM waiting_users WHERE user_id = ?", (user_id,))
    conn.commit()

def get_waiting_user(exclude_id):
    cursor.execute("SELECT user_id FROM waiting_users WHERE user_id != ? LIMIT 1", (exclude_id,))
    row = cursor.fetchone()
    return row[0] if row else None

def create_chat(user1, user2):
    cursor.execute("INSERT OR REPLACE INTO active_chats (user_id, partner_id) VALUES (?, ?)", (user1, user2))
    cursor.execute("INSERT OR REPLACE INTO active_chats (user_id, partner_id) VALUES (?, ?)", (user2, user1))
    conn.commit()

def end_chat(user_id):
    partner = get_partner(user_id)
    cursor.execute("DELETE FROM active_chats WHERE user_id = ?", (user_id,))
    if partner:
        cursor.execute("DELETE FROM active_chats WHERE user_id = ?", (partner,))
    conn.commit()
    return partner

def get_partner(user_id):
    cursor.execute("SELECT partner_id FROM active_chats WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    return row[0] if row else None
