import json
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_NAME = "campus_food.db"
ADMIN_PIN = "1234"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Menu items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            available INTEGER DEFAULT 1
        )
    """)

    # Orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            drop_point TEXT NOT NULL,
            items_json TEXT NOT NULL,
            subtotal INTEGER DEFAULT 0,
            discount INTEGER DEFAULT 0,
            total_amount INTEGER NOT NULL,
            payment_method TEXT DEFAULT 'Pay on Delivery',
            status TEXT DEFAULT 'Order Placed',
            created_at TEXT NOT NULL
        )
    """)

    # Purane database mein naye columns safely add karne ke liye
    migrations = [
        "ALTER TABLE menu_items ADD COLUMN available INTEGER DEFAULT 1",
        "ALTER TABLE orders ADD COLUMN subtotal INTEGER DEFAULT 0",
        "ALTER TABLE orders ADD COLUMN discount INTEGER DEFAULT 0",
        "ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'Pay on Delivery'",
    ]
    for query in migrations:
        try:
            cursor.execute(query)
        except sqlite3.OperationalError:
            pass

    # Sample menu items (agar table khali ho)
    cursor.execute("SELECT COUNT(*) FROM menu_items")
    if cursor.fetchone()[0] == 0:
        sample_items = [
            ("Aloo Samosa (2 pcs)", "Snacks", 30, 1),
            ("Paneer Kathi Roll", "Snacks", 70, 1),
            ("Masala Dosa", "Meals", 80, 1),
            ("Veg Dum Biryani", "Meals", 110, 1),
            ("Cold Coffee", "Beverages", 60, 1),
            ("Adrak Chai", "Beverages", 20, 1),
        ]
        cursor.executemany(
            "INSERT INTO menu_items (name, category, price, available) VALUES (?, ?, ?, ?)",
            sample_items,
        )

    conn.commit()
    conn.close()


# --- Web Pages ---
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/admin")
def admin_panel():
    return render_template("admin.html")


# --- Admin Auth API ---
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json()
    if str(data.get("pin", "")).strip() == ADMIN_PIN:
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Galat PIN! Default PIN 1234 hai."}), 401


# --- Menu APIs ---
@app.route("/api/menu", methods=["GET"])
def get_menu():
    conn = get_db()
    items = conn.execute("SELECT * FROM menu_items ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in items])


@app.route("/api/menu", methods=["POST"])
def add_menu_item():
    data = request.get_json()
    name = data.get("name", "").strip()
    category = data.get("category", "").strip()
    price = data.get("price")

    if not name or not category or not price:
        return jsonify({"error": "Saari details bharna zaroori hai"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO menu_items (name, category, price, available) VALUES (?, ?, ?, 1)",
        (name, category, int(price)),
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Item add ho gaya!"}), 201


@app.route("/api/menu/<int:item_id>/toggle", methods=["PUT"])
def toggle_menu_item(item_id):
    conn = get_db()
    item = conn.execute("SELECT available FROM menu_items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        return jsonify({"error": "Item nahi mila"}), 404
    new_state = 0 if item["available"] == 1 else 1
    conn.execute("UPDATE menu_items SET available = ? WHERE id = ?", (new_state, item_id))
    conn.commit()
    conn.close()
    return jsonify({"available": new_state})


@app.route("/api/menu/<int:item_id>", methods=["DELETE"])
def delete_menu_item(item_id):
    conn = get_db()
    conn.execute("DELETE FROM menu_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Item delete ho gaya"})


# --- Orders APIs ---
@app.route("/api/orders", methods=["GET"])
def get_orders():
    conn = get_db()
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()

    orders = []
    for row in rows:
        order = dict(row)
        order["items"] = json.loads(order["items_json"])
        del order["items_json"]
        orders.append(order)
    return jsonify(orders)


@app.route("/api/orders", methods=["POST"])
def place_order():
    data = request.get_json()
    student_name = data.get("student_name", "").strip()
    contact = data.get("contact", "").strip()
    drop_point = data.get("drop_point", "").strip()
    items = data.get("items", [])
    subtotal = data.get("subtotal", 0)
    discount = data.get("discount", 0)
    total_amount = data.get("total_amount", 0)
    payment_method = data.get("payment_method", "Pay on Delivery")

    if not student_name or not contact or not drop_point or not items:
        return jsonify({"error": "Order details incomplete hain"}), 400

    created_at = datetime.now().strftime("%d %b, %I:%M %p")
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO orders (student_name, contact, drop_point, items_json, subtotal, discount, total_amount, payment_method, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (student_name, contact, drop_point, json.dumps(items), subtotal, discount, total_amount, payment_method, created_at),
    )
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({"message": "Order place ho gaya!", "order_id": order_id}), 201


@app.route("/api/orders/<int:order_id>/status", methods=["PUT"])
def update_order_status(order_id):
    data = request.get_json()
    new_status = data.get("status")
    conn = get_db()
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Status update ho gaya!"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)