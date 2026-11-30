import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("smartreco.db")

PRODUCTS = [
    ("Wireless Headphones", "Electronics", "Bluetooth noise-cancelling headphones with long battery life", 79.99, "🎧"),
    ("Smart Watch", "Electronics", "Fitness tracking smartwatch with heart rate and sleep monitoring", 119.00, "⌚"),
    ("Bluetooth Speaker", "Electronics", "Portable wireless speaker with deep bass and waterproof design", 45.50, "🔊"),
    ("Python Programming", "Books", "Beginner friendly book to learn Python programming and software development", 29.99, "📘"),
    ("Machine Learning Guide", "Books", "Practical introduction to machine learning algorithms and AI projects", 39.99, "🤖"),
    ("Running Shoes", "Fashion", "Lightweight comfortable running shoes for jogging and fitness", 64.00, "👟"),
    ("Travel Backpack", "Fashion", "Durable laptop backpack for college travel and everyday use", 38.00, "🎒"),
    ("Yoga Mat", "Fitness", "Non-slip exercise yoga mat for stretching and home workouts", 22.00, "🧘"),
    ("Protein Shaker", "Fitness", "Leak-proof shaker bottle for gym and workout drinks", 12.50, "🥤"),
    ("Desk Lamp", "Home", "LED adjustable desk lamp for reading and study workspace", 26.00, "💡"),
    ("Coffee Maker", "Home", "Compact coffee maker for home and office use", 54.00, "☕"),
    ("Drawing Tablet", "Electronics", "Digital drawing tablet for creative design and illustration", 89.00, "🖊️"),
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, category TEXT NOT NULL, description TEXT NOT NULL,
        price REAL NOT NULL, emoji TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS interactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL, product_id INTEGER NOT NULL,
        action TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """)
    db.commit()
    db.close()

def seed_products():
    db = get_db()
    count = db.execute("SELECT COUNT(*) n FROM products").fetchone()["n"]
    if count == 0:
        db.executemany("INSERT INTO products(name,category,description,price,emoji) VALUES (?,?,?,?,?)", PRODUCTS)
        db.commit()
    db.close()
