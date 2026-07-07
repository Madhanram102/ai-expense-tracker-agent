import sqlite3
import os

# Ensure database folder exists
os.makedirs("database", exist_ok=True)


# Create Database and Tables
def create_database():
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Expenses Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        date TEXT,
        description TEXT,
        amount REAL,
        category TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# Register New User
def register_user(name, email, password):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users(name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# Login User
def login_user(email, password):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cursor.fetchone()

    conn.close()

    return user
# Add Expense
def add_expense(user_id, date, description, amount, category):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO expenses(user_id, date, description, amount, category)
    VALUES (?, ?, ?, ?, ?)
    """, (user_id, date, description, amount, category))

    conn.commit()
    conn.close()
    # Get All Expenses
def get_expenses(user_id):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT date, description, amount, category
    FROM expenses
    WHERE user_id=?
    ORDER BY id DESC
    """, (user_id,))

    data = cursor.fetchall()

    conn.close()

    return data
# ----------------------------
# Income Table
# ----------------------------
def create_income_table():
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS income(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        month TEXT,
        amount REAL,
        UNIQUE(user_id, month),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# Add or Update Income for a given month (YYYY-MM)
def set_income(user_id, month, amount):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO income(user_id, month, amount)
    VALUES (?, ?, ?)
    ON CONFLICT(user_id, month)
    DO UPDATE SET amount = excluded.amount
    """, (user_id, month, amount))

    conn.commit()
    conn.close()


# Get Income for a given month
def get_income(user_id, month):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT amount FROM income WHERE user_id=? AND month=?
    """, (user_id, month))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0.0
# ----------------------------
# Budget Table
# ----------------------------
def create_budget_table():
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budgets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        month TEXT,
        category TEXT,
        limit_amount REAL,
        UNIQUE(user_id, month, category),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# Set/Update Budget for a category in a given month
def set_budget(user_id, month, category, limit_amount):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO budgets(user_id, month, category, limit_amount)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(user_id, month, category)
    DO UPDATE SET limit_amount = excluded.limit_amount
    """, (user_id, month, category, limit_amount))

    conn.commit()
    conn.close()


# Get all budgets for a user for a given month -> dict {category: limit}
def get_budgets(user_id, month):
    conn = sqlite3.connect("database/expense.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT category, limit_amount FROM budgets WHERE user_id=? AND month=?
    """, (user_id, month))

    result = cursor.fetchall()
    conn.close()

    return {row[0]: row[1] for row in result}