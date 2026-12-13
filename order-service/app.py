import os, socket
import jwt, psycopg2, requests
from psycopg2.extras import Json
from flask import Flask, request, jsonify

app = Flask(__name__)


def secret(name, default=None):
    path = os.environ.get(name + "_FILE")
    if path and os.path.exists(path):
        with open(path) as f:
            return f.read().strip()
    return os.environ.get(name, default)


def db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "postgres"),
        dbname=os.environ.get("DB_NAME", "shopsphere"),
        user=os.environ.get("DB_USER", "shop"),
        password=secret("DB_PASSWORD"),
    )


def current_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        return jwt.decode(header[7:], secret("JWT_SECRET"), algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


@app.get("/health")
def health():
    return jsonify(status="ok", service="order")


@app.post("/orders")
def create_order():
    user = current_user()
    if not user:
        return jsonify(error="login required"), 401
    items = (request.get_json(silent=True) or {}).get("items", [])
    if not items:
        return jsonify(error="items are required"), 400

    conn = db()
    try:
        with conn, conn.cursor() as cur:
            total, lines = 0, []
            for it in items:
                cur.execute("SELECT name, price FROM products WHERE id = %s", (it["product_id"],))
                row = cur.fetchone()
                if not row:
                    return jsonify(error=f"product {it['product_id']} not found"), 404
                qty = int(it.get("quantity", 1))
                total += float(row[1]) * qty
                lines.append({"product_id": it["product_id"], "name": row[0], "quantity": qty})
            cur.execute(
                "INSERT INTO orders (user_id, total, items, status) VALUES (%s, %s, %s, 'placed') RETURNING id",
                (int(user["sub"]), total, Json(lines)),
            )
            order_id = cur.fetchone()[0]
            cur.execute("SELECT email FROM users WHERE id = %s", (int(user["sub"]),))
            email = cur.fetchone()[0]
    finally:
        conn.close()

    # tell the notification service (order is already saved even if this fails)
    try:
        requests.post(
            os.environ.get("NOTIFY_URL", "http://notification-service:5000/notify"),
            json={"email": email, "order_id": order_id, "total": total, "items": lines},
            timeout=3,
        )
    except requests.RequestException:
        pass

    return jsonify(order_id=order_id, total=total, served_by=socket.gethostname()), 201


@app.get("/orders")
def my_orders():
    user = current_user()
    if not user:
        return jsonify(error="login required"), 401
    conn = db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, total, status, created_at FROM orders WHERE user_id = %s ORDER BY id DESC",
                (int(user["sub"]),),
            )
            rows = [
                {"id": r[0], "total": float(r[1]), "status": r[2], "created_at": r[3].isoformat()}
                for r in cur.fetchall()
            ]
    finally:
        conn.close()
    return jsonify(orders=rows)
