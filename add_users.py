#!/usr/bin/env python3
"""
Helper script to manage users in the Inventory Server
"""

import sqlite3
import json

DB_PATH = "users_inventory.db"

def init_database():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            hardware_inventory TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()

def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def add_user(username, email, hardware_inventory=""):
    """Add a user to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, email, hardware_inventory) VALUES (?, ?, ?)",
        (username, email, hardware_inventory)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    print(f'✅ User added successfully!')
    print(f'User ID: {user_id}')
    print(f'Username: {username}')
    print(f'Email: {email}')
    print(f'Hardware: {hardware_inventory}\n')
    return user_id

def list_users():
    """List all users."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    if len(users) == 0:
        print('No users found in database.')
        return
    
    print(f'Total users: {len(users)}\n')
    for user in users:
        print(json.dumps(user, indent=2))
        print('-'*60)

# Initialize database
init_database()

# Add sample users
print('Adding users...\n')
add_user('sasha_the_great', 'sasha@test.com', 'Lenovo 16", 64GB RAM, 1TB SSD')
add_user('princess_peach', 'her_highness@test.com', 'MacBook Pro M4 14", 32GB RAM, 512GB SSD')

print('\n📋 Users in Inventory Server:')
print('='*60)
list_users()
