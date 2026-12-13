import os, datetime, socket
import jwt, psycopg2
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)


def secret(name, default=None):
    """Read a secret from a file (Docker secret) or from an environment variable."""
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


@app.get("/health")
def health():
    return jsonify(status="ok", service="auth")


@app.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username, email, password = data.get("username"), data.get("email"), data.get("password")
    if not (username and email and password):
        return jsonify(error="username, email and password are required"), 400
    conn = db()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
                (username, email, generate_password_hash(password)),
            )
            user_id = cur.fetchone()[0]
        return jsonify(message="registered", user_id=user_id), 201
    except psycopg2.errors.UniqueViolation:
        return jsonify(error="username already exists"), 409
    finally:
        conn.close()


@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username, password = data.get("username"), data.get("password")
    conn = db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, password_hash FROM users WHERE username = %s", (username,))
            row = cur.fetchone()
    finally:
        conn.close()
    if not row or not check_password_hash(row[1], password or ""):
        return jsonify(error="invalid username or password"), 401
    token = jwt.encode(
        {
            "sub": str(row[0]),
            "username": username,
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2),
        },
        secret("JWT_SECRET"),
        algorithm="HS256",
    )
    return jsonify(token=token)
