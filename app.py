from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

DATABASE = "users.db"

# -------------------------------
# DATABASE SETUP
# -------------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# -------------------------------
# HOME
# -------------------------------
@app.route('/')
def home():
    if "user" in session:
        return redirect(url_for('home_page'))
    return redirect(url_for('login'))

# -------------------------------
# LOGIN
# -------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session['user'] = user[1]
            flash("Login successful!", "success")
            return redirect(url_for('home_page'))
        else:
            flash("Invalid email or password", "error")

    return render_template('login.html')

# -------------------------------
# SIGNUP
# -------------------------------
@app.route('/signup', methods=['POST'])
def signup():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')

    hashed_password = generate_password_hash(password)

    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password)
        )

        conn.commit()
        conn.close()

        flash("Account created successfully!", "success")
    except sqlite3.IntegrityError:
        flash("Email already exists!", "error")

    return redirect(url_for('login'))

# -------------------------------
# SHOP HOMEPAGE (MAIN)
# -------------------------------
@app.route('/home page')
def home_page():
    if "user" not in session:
        return redirect(url_for('login'))
    return render_template("home.html")

# -------------------------------
# LOGOUT
# -------------------------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully", "info")
    return redirect(url_for('login'))

# -------------------------------
# RUN
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)