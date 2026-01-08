from flask import Flask ,render_template, request,jsonify,redirect, url_for

#import pymysql
#pymysql.install_as_MySQLdb()

from flask_mysqldb import MySQL

app=Flask(__name__)
#mysql connection with flask

app.config["MYSQL_USER"]='root'
app.config["MYSQL_PASSWORD"]='root'
app.config["MYSQL_HOST"]='localhost'
app.config["MYSQL_PORT"]=3306
app.config["MYSQL_DB"]='studentdb'

mysql=MySQL(app)

#Display Index page


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/registration")
def registration():
    return render_template("registration.html")

@app.route("/savedata",methods=['GET','POST'])
def dataSave():
    if request.method=='POST':
        srollNO=request.form['srollNO']
        sname=request.form['sname']
        scourse=request.form['scourse']
        sduration=request.form['sduration']
        

        cursor=mysql.connection.cursor()
        cursor.execute("insert into studentb(srollNO,sname,scourse,sduration) values(%s,%s,%s,%s)",(srollNO,sname,scourse,sduration,))
        mysql.connection.commit()

    #return jsonify({"Message":"registered Successfully"})
    return redirect("/view")
    

@app.route("/view")
def sendData():
    cursor=mysql.connection.cursor()
    cursor.execute("select * from studentb")
    s=cursor.fetchall() 
    print(s)
    #mysql.connection.commit()
    
    return render_template("view.html",s=s)

# ---------------- Delete Student ----------------
@app.route("/delete/<int:srollNO>")
def delete_student(srollNO):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM studentb WHERE srollNO=%s", (srollNO,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("sendData"))

# ---------------- Edit Student ----------------
@app.route("/edit/<int:srollNO>")
def edit_student(srollNO):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM studentb WHERE srollNO=%s", (srollNO,))
    s = cur.fetchone()
    cur.close()

    return render_template("edit.html", s=s)

# ---------------- Update Student ----------------
@app.route("/update/<int:srollNO>", methods=["POST"])
def update_student(srollNO):
    sname = request.form['sname']
    scourse = request.form['scourse']
    sduration = request.form['sduration']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE studentb SET sname=%s, scourse=%s, sduration=%s WHERE srollNO=%s",
        (sname, scourse, sduration, srollNO)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("sendData"))




if __name__=='__main__':
    app.run(debug=True)  