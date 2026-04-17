import streamlit as st
import hashlib
from database import db

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def login_user(username: str, password: str):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users WHERE username = ? AND password_hash = ?", 
                  (username, hash_password(password)))
    user = cursor.fetchone()
    
    if user:
        st.session_state.logged_in = True
        st.session_state.username = user[1]
        st.session_state.user_role = user[2]
        st.session_state.user_id = user[0]
        return True
    return False

def logout_user():
    for key in list(st.session_state.keys()):
        if key not in ["data_source", "file_name", "file_bytes"]:
            del st.session_state[key]
    st.rerun()

def check_permission(required_role: str = "viewer") -> bool:
    role_hierarchy = {"admin": 3, "analyst": 2, "viewer": 1}
    user_level = role_hierarchy.get(st.session_state.get("user_role"), 0)
    return user_level >= role_hierarchy.get(required_role, 1)

from datetime import datetime   # ← Ajoute cet import en haut du fichier

def create_default_user():
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO users (username, password_hash, role, created_at) 
            VALUES (?, ?, ?, ?)
        """, ("admin", hash_password("admin123"), "admin", datetime.now().isoformat()))
        conn.commit()