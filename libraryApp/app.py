from flask import Flask ,render_template, request,redirect, session
import datetime

#import pymysql
#pymysql.install_as_MySQLdb()

from flask_mysqldb import MySQL

app=Flask(__name__)
app.secret_key = 'librarykey'

#mysql connection with flask

app.config["MYSQL_USER"]='root'
app.config["MYSQL_PASSWORD"]='root'
app.config["MYSQL_HOST"]='localhost'
app.config["MYSQL_PORT"]=3306
app.config["MYSQL_DB"]='library'

mysql=MySQL(app)

#Display Index page


@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admin WHERE username=%s AND password=%s",(user,pwd))
        admin = cur.fetchone()

        if admin:
            session['admin'] = user
            return redirect('/dashboard')
    return render_template('login.html')
    

@app.route('/dashboard')
def dashboard():
    return render_template('admin_dashboard.html')

# ---------------- ADD BOOK ----------------
@app.route('/addbook', methods=['GET','POST'])
def add_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        qty = request.form['quantity']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO books(title,author,quantity) VALUES(%s,%s,%s)",
                    (title,author,qty))
        mysql.connection.commit()
        return redirect('/viewbooks')

    return render_template('addbook.html')

# ---------------- VIEW BOOKS ----------------
@app.route('/viewbooks')
def view_books():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM books")
    books = cur.fetchall()
    return render_template('viewbook.html', books=books)

# ---------------- ISSUE BOOK ----------------
@app.route('/issuebook', methods=['GET','POST'])
def issue_book():
    if request.method == 'POST':
        student_id = request.form['student_id']
        book_id = request.form['book_id']

        issue_date = datetime.date.today()
        due_date = issue_date + datetime.timedelta(days=7)

        cur = mysql.connection.cursor()
        cur.execute("""INSERT INTO issue_books(student_id,book_id,issue_date,due_date)
                       VALUES(%s,%s,%s,%s)""",
                    (student_id,book_id,issue_date,due_date))
        mysql.connection.commit()
        return redirect('/dashboard')

    return render_template('issuebook.html')

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)