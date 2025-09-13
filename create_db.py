import sqlite3

con = sqlite3.connect("restaurant.db")
cur = con.cursor()

# Menu table
cur.execute("""
CREATE TABLE IF NOT EXISTS menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    price REAL
)
""")

# Orders table
cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Order items table (links orders with menu items)
cur.execute("""
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    item_id INTEGER,
    quantity INTEGER,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(item_id) REFERENCES menu_items(id)
)
""")

# Insert sample menu items
items = [("Pizza", 200), ("Burger", 120), ("Coke", 50)]
cur.executemany("INSERT OR IGNORE INTO menu_items (name, price) VALUES (?, ?)", items)

con.commit()
con.close()

print("✅ Database ready with orders support")
