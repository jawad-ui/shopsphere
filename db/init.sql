CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    email TEXT NOT NULL,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    price NUMERIC(10,2) NOT NULL,
    stock INT NOT NULL DEFAULT 100
);

CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    total NUMERIC(10,2) NOT NULL,
    items JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'placed',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO products (name, description, price, stock) VALUES
 ('Wireless Mouse', 'Compact 2.4GHz mouse', 1499.00, 50),
 ('Mechanical Keyboard', 'Blue switch, full size', 5999.00, 30),
 ('USB-C Hub', '7-in-1 hub with HDMI', 3499.00, 40),
 ('Laptop Stand', 'Adjustable aluminium stand', 2499.00, 25),
 ('Headphones', 'Over-ear, noise reducing', 7999.00, 20),
 ('Webcam HD', '1080p with microphone', 4499.00, 35);
