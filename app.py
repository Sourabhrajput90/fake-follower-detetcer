from flask import Flask ,render_template ,request ,redirect,session
from flask_sqlalchemy import SQLAlchemy
import bcrypt
import joblib
import pandas as pd
import random
from utils.preprocessing import extract_features_from_dict

app=Flask(__name__)

MODEL_PATH = "model/model.joblib"
model = joblib.load(MODEL_PATH)

app.secret_key = "your_secret_key_here"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
db=SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

    
    def __init__(self,email,password,name):
        self.email=email
        self.name=name
        self.password= bcrypt.hashpw(password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        
    def checkpass(self,password):
        return bcrypt.checkpw(password.encode("utf-8"),self.password.encode("utf-8"))
        
    
with app.app_context():
    db.create_all()
    
    
    
def fetch_followers_features(username, max_followers=50, sleep_sec=0.1):
    followers = []
    for i in range(max_followers):
        followers.append({
            "username": f"user{i}",
            "followers_count": random.randint(0, 5000),
            "following_count": random.randint(0, 1000),
            "posts_count": random.randint(0, 500)
        })
    return followers

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/signup",methods=['GET','POST'])
def signup():
    if request.method == "POST":
        name=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]
        
        new_user=User(name=name , email=email , password=password)
        
        db.session.add(new_user)
        db.session.commit()
        
        return redirect("/login")
        
    return render_template("signup.html" , hide_nav = True)


@app.route("/login" , methods=['GET','POST'])
def login():
    if request.method == "POST":
        name=request.form["name"]
        password=request.form["password"]
        
        user=User.query.filter_by(name=name).first()
        
        if user and user.checkpass(password):
            session["name"]=user.name
            session["email"]=user.email
            
            return redirect("/")
        else:
            return render_template("/login.html" , error="INVALID USER AND PASSWORD")
    return render_template("login.html")

@app.route("/analyze", methods=["GET", "POST"])
def analyze_page():
    result = None
    username = None
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        if not username:
            error = "Please enter a username."
            return render_template("analyze.html", error=error)

        followers = fetch_followers_features(username, max_followers=50)

        fake_count = 0
        total = len(followers)

        for f in followers:
            features = extract_features_from_dict(f)
            try:
                pred = model.predict([features])[0]
            except Exception as e:
                error = f"Model prediction error: {e}"
                return render_template("analyze.html", error=error)

            if int(pred) == 1:
                fake_count += 1

        fake_percentage = round((fake_count / total) * 100, 2)
        real_percentage = round(100 - fake_percentage, 2)

        result = {
            "fake_percentage": fake_percentage,
            "real_percentage": real_percentage,
            "total_followers_checked": total
        }

    return render_template("analyze.html", result=result, username=username, error=error)

@app.route("/help")
def help_page():
    return render_template("help.html")

@app.route("/logout")
def logout():
    session.pop('name',None)
    
    return redirect("/login")
    

if __name__=="__main__":
    app.run(debug=True)