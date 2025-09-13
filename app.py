from flask import Flask, render_template, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db_connection():
    con = sqlite3.connect("restaurant.db")
    con.row_factory = sqlite3.Row
    return con

@app.route("/menu")
def menu():
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SELECT * FROM menu_items")
    items = cur.fetchall()
    con.close()
    return render_template("menu.html", items=items)

@app.route("/add_to_cart/<int:item_id>")
def add_to_cart(item_id):
    cart = session.get("cart", {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    session["cart"] = cart
    return redirect(url_for("menu"))

@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    if not cart:
        return "<h3>Your cart is empty.</h3><a href='/menu'>Go to Menu</a>"

    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SELECT * FROM menu_items")
    items = cur.fetchall()
    con.close()

    selected_items = []
    total = 0
    for item in items:
        if str(item["id"]) in cart:
            selected_items.append(item)
            total += item["price"] * cart[str(item["id"])]

    return render_template("cart.html", items=selected_items, cart=cart, total=total)

@app.route("/place_order")
def place_order():
    cart = session.get("cart", {})
    if not cart:
        return "<h3>No items in cart.</h3><a href='/menu'>Go to Menu</a>"

    con = get_db_connection()
    cur = con.cursor()

    # calculate total
    total = 0
    for item_id, qty in cart.items():
        cur.execute("SELECT price FROM menu_items WHERE id=?", (item_id,))
        price = cur.fetchone()["price"]
        total += price * qty

    # insert into orders table
    cur.execute("INSERT INTO orders (total) VALUES (?)", (total,))
    order_id = cur.lastrowid

    # insert order items
    for item_id, qty in cart.items():
        cur.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (?, ?, ?)",
                    (order_id, item_id, qty))

    con.commit()
    con.close()

    session.pop("cart", None)
    return f"<h3>✅ Order #{order_id} Placed! Total = ₹{total}</h3><a href='/menu'>Back to Menu</a> | <a href='/orders'>View Orders</a>"

@app.route("/orders")
def orders():
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SELECT * FROM orders ORDER BY created_at DESC")
    orders = cur.fetchall()
    con.close()
    return render_template("orders.html", orders=orders)

if __name__ == "__main__":
    app.run(debug=True)
