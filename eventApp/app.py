from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "event123"

# ---------- MYSQL CONFIG ----------
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "root"
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_PORT"] = 3306
app.config["MYSQL_DB"] = "eventdb"

mysql = MySQL(app)

# ---------- USER SIDE ----------

@app.route("/")
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM event")
    events = cur.fetchall()
    cur.close()
    return render_template("index.html", events=events)


@app.route("/register/<int:event_id>", methods=["GET", "POST"])
def register(event_id):
    cur = mysql.connection.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        mobile = request.form["mobile"]

        # Count registrations
        cur.execute(
            "SELECT COUNT(*) FROM registration WHERE event_id = %s",
            (event_id,)
        )
        count = cur.fetchone()[0]

        # Get capacity
        cur.execute(
            "SELECT capacity FROM event WHERE id = %s",
            (event_id,)
        )
        capacity = cur.fetchone()[0]

        if count < capacity:
            cur.execute(
                "INSERT INTO registration (event_id, name, email, mobile) VALUES (%s, %s, %s, %s)",
                (event_id, name, email, mobile)
            )
            mysql.connection.commit()
            cur.close()
            return "<h2>Registration Successful!</h2><a href='/'>Go Back</a>"
        else:
            cur.close()
            return "<h2>Event Full!</h2><a href='/'>Go Back</a>"

    cur.close()
    return render_template("register.html")


# ---------- ADMIN SIDE ----------

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT * FROM admin WHERE username = %s AND password = %s",
            (user, pwd)
        )
        admin_data = cur.fetchone()
        cur.close()

        if admin_data:
            session["admin"] = True
            return redirect(url_for("dashboard"))

    return render_template("admin_login.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin"))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM event")
    events = cur.fetchall()
    cur.close()
    return render_template("admin_dashboard.html", events=events)


@app.route("/add_event", methods=["GET", "POST"])
def add_event():
    if not session.get("admin"):
        return redirect(url_for("admin"))

    if request.method == "POST":
        name = request.form["name"]
        date = request.form["date"]
        venue = request.form["venue"]
        capacity = request.form["capacity"]

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO event (name, date, venue, capacity) VALUES (%s, %s, %s, %s)",
            (name, date, venue, capacity)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for("dashboard"))

    return render_template("add_event.html")


@app.route("/participants/<int:event_id>")
def participants(event_id):
    if not session.get("admin"):
        return redirect(url_for("admin"))

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT * FROM registration WHERE event_id = %s",
        (event_id,)
    )
    data = cur.fetchall()
    cur.close()
    return render_template("participants.html", data=data)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(debug=True)
