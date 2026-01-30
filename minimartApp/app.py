from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "mart123"

# ---------- MYSQL CONFIG ----------
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "root"
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_PORT"] = 3306
app.config["MYSQL_DB"] = "martdb"

mysql = MySQL(app)

# ---------- HOME (CUSTOMER VIEW) ----------
@app.route("/")
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM product")
    products = cur.fetchall()
    cur.close()
    return render_template("index.html", products=products)

# ---------- ADMIN LOGIN ----------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (user, pwd))
        admin = cur.fetchone()
        cur.close()

        if admin:
            session["admin"] = True
            return redirect(url_for("dashboard"))

    return render_template("admin_login.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin"))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM product")
    products = cur.fetchall()
    cur.close()
    return render_template("dashboard.html", products=products)

# ---------- ADD PRODUCT ----------
@app.route("/add", methods=["GET", "POST"])
def add_product():
    if not session.get("admin"):
        return redirect(url_for("admin"))

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        qty = request.form["qty"]

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO product (name, price, quantity) VALUES (%s, %s, %s)",
            (name, price, qty)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("dashboard"))

    return render_template("add_product.html")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(debug=True)
