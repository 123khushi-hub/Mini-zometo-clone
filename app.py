from flask import Flask, render_template, request, session, redirect
import sqlite3

app = Flask(__name__)
app.secret_key = "zometo_clone"


# ---------------- DB INIT ----------------
def init_db():
    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resturent(
    id INTEGER PRIMARY KEY autoincrement,
    owner_id INTEGER,
    resturent_name TEXT,
    address TEXT,
    phone TEXT,
    cuisine TEXT,
    email TEXT,
    opening_time TEXT,
    closing_time TEXT,
    logo TEXT,
    banner TEXT,
    description TEXT            
    )
""")
    cursor.execute("""
CREATE TABLE IF NOT EXISTS menu(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resturent_id INTEGER,
    name TEXT,
    price INTEGER,
    description TEXT,
    emoji TEXT
)
""")

    cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    total INTEGER,
    status TEXT DEFAULT 'Preparing',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

    cursor.execute("""
CREATE TABLE IF NOT EXISTS order_items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    item_name TEXT,
    price INTEGER,
    qty INTEGER
)
""")

    conn.commit()
    conn.close()


init_db()



# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email")
    password = request.form.get("password")

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()

    conn.close()

    if not user:
        return "user not found"

    if user[3] != password:
        return "wrong password"

    session["user_id"] = user[0]
    session["name"] = user[1]
    session["role"] = user[4]

    if user[4] == "owner":
        return redirect("/owner")
    else:
        return redirect("/customer")


# ---------------- OWNER ----------------
@app.route("/owner")
def owner():

    if not session.get("user_id"):
        return redirect("/")

    if session.get("role") != "owner":
        return "access denied"

    owner_id = session.get("user_id")

    conn = sqlite3.connect("register_user.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Total Owners
    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE role='owner'"
    )
    total_owners = cursor.fetchone()[0]

    # Total Customers
    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE role='customer'"
    )
    total_customers = cursor.fetchone()[0]

    # Total Restaurants
    cursor.execute(
        "SELECT COUNT(*) FROM resturent"
    )
    total_restaurants = cursor.fetchone()[0]

    # Owner Restaurants
    cursor.execute("""
        SELECT *
        FROM resturent
        WHERE owner_id=?
    """, (owner_id,))

    restaurants = [dict(r) for r in cursor.fetchall()]

    # Restaurant Wise Menu Items
    for r in restaurants:

        cursor.execute("""
            SELECT *
            FROM menu
            WHERE resturent_id=?
        """, (r["id"],))

        r["items"] = [dict(i) for i in cursor.fetchall()]

        print("Restaurant ID=", r["id"])
        print("Items =", r["items"])

    conn.close()

    return render_template(
        "owner.html",
        name=session.get("name"),
        total_owners=total_owners,
        total_customers=total_customers,
        total_restaurants=total_restaurants,
        restaurants=restaurants
    )

@app.route("/update_resturent/<int:id>", methods=["POST"])
def update_resturent(id):

    if not session.get("user_id"):
        return redirect("/")

    if session.get("role") != "owner":
        return "access denied"

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE resturent
    SET
        resturent_name=?,
        address=?,
        phone=?,
        cuisine=?,
        email=?,
        description=?
    WHERE id=?
    """,(
        request.form.get("resturent_name"),
        request.form.get("address"),
        request.form.get("phone"),
        request.form.get("cuisine"),
        request.form.get("email"),
        request.form.get("description"),
        id
    ))

    conn.commit()
    conn.close()

    return redirect("/owner")

@app.route("/delete_resturent/<int:id>")
def delete_resturent(id):

    if not session.get("user_id"):
        return redirect("/")

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM resturent WHERE id=? AND owner_id=?",
        (id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect("/owner")
# ---------------- CUSTOMER ----------------@app.route("/customer")
@app.route("/customer")
def customer():

    if not session.get("user_id"):
        return redirect("/")

    conn = sqlite3.connect("register_user.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM resturent")
    restaurants = cursor.fetchall()

    final = []

    for r in restaurants:

        r = dict(r)

        rid = r["id"]

        cursor.execute(
            "SELECT * FROM menu WHERE resturent_id=?",
            (rid,)
        )

        items = cursor.fetchall()

        r["items"] = [dict(i) for i in items]

        final.append(r)

    for r in final:
        print("Restaurant =", r["resturent_name"])
        print("Items =", r["items"])

    conn.close()

    return render_template(
        "customer.html",
        name=session.get("name"),
        restaurants=final
    )
@app.route("/update_order/<int:id>/<status>")
def update_order(id,status):

    conn=sqlite3.connect(
        "register_user.db"
    )

    cursor=conn.cursor()

    cursor.execute("""
    UPDATE orders
    SET status=?
    WHERE id=?
    """,(status,id))

    conn.commit()
    conn.close()

    return redirect("/owner")
# ---------------- REGISTER ----------------
@app.route("/register_user", methods=["POST"])
def register_user():
    fullname = request.form.get("fullname")
    email = request.form.get("email")
    password = request.form.get("password")
    role = request.form.get("role")

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    existing_user = cursor.fetchone()

    if existing_user:
        conn.close()
        return "Email already registered"

    cursor.execute("""
        INSERT INTO users(fullname,email,password,role)
        VALUES(?,?,?,?)
    """, (fullname,email,password,role))

    conn.commit()
    conn.close()

    return redirect("/")
# ---------------- SHOW USERS (DEBUG ONLY) ----------------
@app.route("/show")
def show():
    conn = sqlite3.connect("register_user.db")
    
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    data = cursor.fetchall()

    conn.close()

    return str(data)


# ---------------- TABLE CHECK ----------------
@app.route("/tablecheck")
def tablecheck():
    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    conn.close()

    return str(tables)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- REGISTER PAGE ----------------
@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/restaurant_register_page")
def restaurant_register_page():
    return render_template("resturent.html")


@app.route("/resturent_register", methods=["POST"])
def resturent_register():

    if not session.get("user_id"):
        return redirect("/")

    if session.get("role") != "owner":
        return "access denied"

    owner_id = session.get("user_id")

    resturent_name = request.form.get("resturent_name")
    address = request.form.get("address")
    phone = request.form.get("phone")
    cuisine = request.form.get("cuisine")
    email = request.form.get("email")
    description = request.form.get("description")
    opening_time = request.form.get("opening_time")
    closing_time = request.form.get("closing_time")
    logo = request.files.get("logo")
    banner = request.files.get("banner")

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO resturent(
        owner_id,
        resturent_name,
        address,
        phone,
        cuisine,
        email,
        opening_time,
        closing_time,
        logo=,
        banner=,
        description
    )
    VALUES(?,?,?,?,?,?,?,?,?,?,?)
    """, (
        owner_id,
        resturent_name,
        address,
        phone,
        cuisine,
        email,
        opening_time,
        closing_time,
        logo,
        banner,
        description
    ))

    conn.commit()
    conn.close()

    return redirect("/owner")

@app.route("/show_restaurants")
def show_restaurants():

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM resturent")
    data = cursor.fetchall()

    conn.close()

    return str(data)

@app.route("/check_resturent")
def check_resturent():
    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(resturent)")
    data = cursor.fetchall()

    conn.close()

    return str(data)

@app.route("/restaurant/<int:rid>/menu")
def restaurant_menu(rid):
    conn = sqlite3.connect("register_user.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM menu WHERE resturent_id=?", (rid,))
    items = cursor.fetchall()

    conn.close()

    return {"menu": [dict(i) for i in items]}

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():

    data = request.get_json()

    cart = session.get("cart", [])

    found = False

    for item in cart:
        if item["name"] == data["name"]:
            item["qty"] += 1
            found = True
            break

    if not found:
        cart.append({
            "name": data["name"],
            "price": data["price"],
            "qty": data["qty"]
        })

    session["cart"] = cart

    return {"success": True}

@app.route("/get_cart")
def get_cart():
    return {"cart": session.get("cart", [])}

@app.route("/checkout", methods=["POST"])
def checkout():
    if not session.get("user_id"):
        return redirect("/")

    cart = request.json.get("cart", [])
    if not cart:
        return {"error": "cart empty"}, 400

    total = sum(item["price"] * item["qty"] for item in cart)

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO orders(user_id, total, status)
        VALUES(?,?,?)
    """, (session["user_id"], total, "Preparing"))

    order_id = cursor.lastrowid

    for item in cart:
        cursor.execute("""
            INSERT INTO order_items(order_id, item_name, price, qty)
            VALUES(?,?,?,?)
        """, (order_id, item["name"], item["price"], item["qty"]))

    conn.commit()
    conn.close()

    session["cart"] = []

    return {"message": "order placed", "order_id": order_id}

@app.route("/my_orders")
def my_orders():
    conn = sqlite3.connect("register_user.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM orders
        WHERE user_id=?
        ORDER BY id DESC
    """, (session["user_id"],))

    orders = cursor.fetchall()

    conn.close()

    return {"orders": [dict(o) for o in orders]}
@app.route("/order/<int:oid>")
def order_status(oid):
    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT status FROM orders WHERE id=?", (oid,))
    status = cursor.fetchone()
    if not status:
     return {"error": "order not found"}, 404

    conn.close()

    return {"status": status[0]}
@app.route("/menu_form/<int:id>")
def menu_form(id):

    conn = sqlite3.connect("register_user.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM resturent WHERE id=?",
        (id,)
    )

    restaurant = cursor.fetchone()

    conn.close()

    return render_template(
        "menu_form.html",
        restaurant=restaurant
    )
@app.route("/add_menu", methods=["POST"])
def add_menu():

    resturent_id = request.form.get("restaurant_id")
    name = request.form.get("item_name")
    price = request.form.get("price")
    description = request.form.get("description")
    emoji = request.form.get("emoji")

    print(resturent_id)
    print(name)
    print(price)

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO menu(
        resturent_id,
        name,
        price,
        description,
        emoji
    )
    VALUES(?,?,?,?,?)
    """, (
        resturent_id,
        name,
        price,
        description,
        emoji
    ))
    print(request.form)
    conn.commit()
    conn.close()

    return redirect("/owner")
   
@app.route("/show_menu")
def show_menu():

    conn = sqlite3.connect("register_user.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM menu")
    data = cursor.fetchall()

    conn.close()

    return str(data)
if __name__ == "__main__":
    app.run(debug=True)