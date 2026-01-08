from flask import Flask
app=Flask(__name__)#flask(__main__) creating a instance for flask class
#

@app.route("/")
def home():
    return "<h1> welcome to flask </h1>"

@app.route("/index")
def index():
    return "<h1> welcome to flask in softtronix it training </h1>"

@app.route("/soft")
def soft():
    return "<marquee><h1> softtronix it training </h1></marquee>"



if __name__ == '__main__':
    app.run(debug=True)
    
    #what is the role of run in flask
    