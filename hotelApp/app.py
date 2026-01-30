from flask import Flask, render_template, request, redirect, url_for, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'secretkey'

# ---------------- DATABASE CONFIG ----------------
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "root"
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_PORT"] = 3306
app.config["MYSQL_DB"] = "hoteldb"

mysql = MySQL(app)

# ---------------- USER REGISTRATION ----------------
@app.route('/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for('login'))

    return render_template('registration.html')


# ---------------- USER LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )
        user = cur.fetchone()
        cur.close()

        if user:
            session['user_id'] = user[0]
            return redirect(url_for('rooms'))

    return render_template('login.html')


# ---------------- VIEW AVAILABLE ROOMS ----------------
@app.route('/rooms')
def rooms():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM rooms WHERE status='Available'")
    data = cur.fetchall()
    cur.close()

    return render_template('room.html', rooms=data)


# ---------------- BOOK ROOM ----------------
@app.route('/book/<int:room_id>', methods=['POST'])
def book(room_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    check_in = request.form['check_in']
    check_out = request.form['check_out']

    cur = mysql.connection.cursor()

    # Insert booking
    cur.execute(
        """INSERT INTO bookings 
           (user_id, room_id, check_in, check_out, status)
           VALUES (%s, %s, %s, %s, 'Booked')""",
        (user_id, room_id, check_in, check_out)
    )

    # Update room status
    cur.execute(
        "UPDATE rooms SET status='Booked' WHERE id=%s",
        (room_id,)
    )

    mysql.connection.commit()
    cur.close()

    return redirect(url_for('rooms'))


# ---------------- ADMIN LOGIN ----------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == 'admin' and request.form['password'] == 'admin':
            return redirect(url_for('admin_dashboard'))

    return render_template('adminlogin.html')


# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admindashboard')
def admin_dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM bookings")
    bookings = cur.fetchall()
    cur.close()

    return render_template('admindashboard.html', bookings=bookings)


# ---------------- ADD ROOM (ADMIN) ----------------
@app.route('/add_room', methods=['GET', 'POST'])
def add_room():
    if request.method == 'POST':
        room_type = request.form['room_type']
        price = request.form['price']
        status = request.form['status']

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO rooms (room_type, price, status) VALUES (%s, %s, %s)",
            (room_type, price, status)
        )
        mysql.connection.commit()
        cur.close()

        return redirect(url_for('admin_dashboard'))

    return render_template('admin_addroom.html')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(debug=True)
