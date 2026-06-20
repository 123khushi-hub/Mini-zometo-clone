from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/register_user", methods=["POST"])
def register_user():

    fullname = request.form.get("fullname")
    email = request.form.get("email")
    password = request.form.get("password")
    role = request.form.get("role")

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        email TEXT,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute(
        "INSERT INTO users(fullname,email,password,role) VALUES(?,?,?,?)",
        (fullname, email, password, role)
    )

    conn.commit()
    conn.close()

    if role == "owner":
        return render_template("owner.html")
    else:
        return render_template("customer.html")

@app.route("/show")
def show():

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")

    data = cursor.fetchall()

    conn.close()

    return str(data)

app.run(debug=True)