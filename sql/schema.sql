-- Management Information Systems (MIS) — Enterprise Analytics Schema (3NF)
-- Relational model supporting sales analytics, inventory ABC classification, and financial KPIs.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS regions (
    region_id INTEGER PRIMARY KEY,
    region_name TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE,
    target_margin_pct REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    product_name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    unit_cost REAL NOT NULL CHECK (unit_cost > 0),
    unit_price REAL NOT NULL CHECK (unit_price > unit_cost),
    stock_on_hand INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL,
    segment TEXT NOT NULL CHECK (segment IN ('Enterprise', 'SMB', 'Public Sector')),
    region_id INTEGER NOT NULL,
    acquired_month TEXT NOT NULL,
    FOREIGN KEY (region_id) REFERENCES regions(region_id)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    order_month TEXT NOT NULL,
    channel TEXT NOT NULL CHECK (channel IN ('Direct B2B', 'Partner', 'Digital Portal')),
    status TEXT NOT NULL CHECK (status IN ('Completed', 'Refunded')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL,
    unit_cost REAL NOT NULL,
    discount_pct REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS operating_expenses (
    expense_id INTEGER PRIMARY KEY,
    expense_month TEXT NOT NULL,
    department TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 0)
);

CREATE INDEX IF NOT EXISTS idx_orders_month ON orders(order_month);
CREATE INDEX IF NOT EXISTS idx_order_items_order ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_order_items_product ON order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_expenses_month ON operating_expenses(expense_month);
