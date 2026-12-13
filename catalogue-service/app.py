import os, json, socket
import psycopg2, redis
from flask import Flask, request, jsonify

app = Flask(__name__)
cache = redis.Redis(host=os.environ.get("REDIS_HOST", "redis"), port=6379, decode_responses=True)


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


def query_products(sql, params=()):
    conn = db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return [
                {"id": r[0], "name": r[1], "description": r[2], "price": float(r[3]), "stock": r[4]}
                for r in cur.fetchall()
            ]
    finally:
        conn.close()


@app.get("/health")
def health():
    return jsonify(status="ok", service="catalogue")


@app.get("/products")
def products():
    q = request.args.get("q")
    served_by = socket.gethostname()  # shows which replica answered (for load-balancing test)
    if q:
        items = query_products(
            "SELECT id, name, description, price, stock FROM products WHERE name ILIKE %s ORDER BY id",
            (f"%{q}%",),
        )
        return jsonify(items=items, cache="skip", served_by=served_by)
    try:
        cached = cache.get("products:all")
        if cached:
            return jsonify(items=json.loads(cached), cache="hit", served_by=served_by)
    except redis.RedisError:
        pass
    items = query_products("SELECT id, name, description, price, stock FROM products ORDER BY id")
    try:
        cache.setex("products:all", 60, json.dumps(items))
    except redis.RedisError:
        pass
    return jsonify(items=items, cache="miss", served_by=served_by)


@app.get("/products/<int:pid>")
def product(pid):
    items = query_products(
        "SELECT id, name, description, price, stock FROM products WHERE id = %s", (pid,)
    )
    if not items:
        return jsonify(error="not found"), 404
    return jsonify(items[0])
