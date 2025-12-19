from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
import mysql.connector

app = Flask(__name__)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("welcome.html")

# ---------------- ACCOUNT PAGE ----------------
@app.route("/account", methods=["GET", "POST"])
def account_page():
    if request.method == "POST":
        username = request.form["user"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        if password!=confirm :
            return render_template("act.html",message="password doesn't match")
        con = mysql.connector.connect(host="localhost",
                                      user="root",
                                      password="rupika@123",
                                      database="account")
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ac(
                username CHAR(20),
                email_id VARCHAR(50),
                password VARCHAR(255),
                confirm_password VARCHAR(255)
            )
        """)
        cur.execute("INSERT INTO ac (username,email_id,password,confirm_password) VALUES (%s,%s,%s,%s)",
                    (request.form["user"], request.form["email"], request.form["password"], request.form["confirm"]))
        con.commit()

        return redirect("/predict")

    return render_template("act.html")

@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        con = mysql.connector.connect(host="localhost",
                                      user="root",
                                      password="rupika@123",
                                      database="heart")
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS heart_dis(
                email VARCHAR(50),
                password VARCHAR(255)
            )
        """)
        cur.execute("INSERT INTO heart_dis (email,password) VALUES (%s,%s)",
                    (request.form["email"], request.form["password"]))
        
        con.commit()

        return redirect("/predict")

    return render_template("home.html")

@app.route("/predict", methods=["GET", "POST"])
def predict_heart():

    if request.method == "GET":
        
        return render_template("front.html")

    df = pd.read_csv(r"E:\hreat disease\Heart_Disease_Prediction.csv")
    x = df.drop("Heart Disease", axis=1)
    y = df["Heart Disease"]

    scale = ["Age", "BP", "Cholesterol", "Max HR", "ST depression"]
    encode = ["Sex", "Chest pain type", "FBS over 120", "EKG results",
              "Exercise angina", "Slope of ST", "Number of vessels fluro", "Thallium"]

    scaler = StandardScaler()
    x_scale = scaler.fit_transform(x[scale])

    x[encode] = x[encode].astype(str)
    en = OneHotEncoder(handle_unknown="ignore")
    x_scale1 = en.fit_transform(x[encode]).toarray()

    h = np.hstack([x_scale, x_scale1])

    L = LogisticRegression()
    L.fit(h, y)
    Age = request.form["age"]
    sex = request.form["sex"]
    BP = request.form["bp"]
    Ch = request.form["ch"]
    Max = request.form["m"]
    S = request.form["s"]
    chest = request.form["cht"]
    Fb = request.form["fb"]
    EKg = request.form["ek"]
    exercise = request.form["ex"]
    Slope = request.form["sl"]
    vessels_fluro = request.form["v"]
    th = request.form["th"]   

    if Fb.lower() == "yes":
        Fbs = 1
    else:
        Fbs = 0

    a = [[Age, BP, Ch, Max, S]]
    b = np.array([[sex, chest, Fbs, EKg, exercise, Slope, vessels_fluro, th]]).astype(str)

    c = scaler.transform(a)
    d = en.transform(b).toarray()
    n = np.hstack([c, d])

    p = L.predict(n)

    if p[0] == "Presence":
        msg1 = "Presence 🥺"
        msg2 = "Please consult a doctor immediately."
    else:
        msg1 = "Absence 😄"
        msg2 = "Your heart is healthy! Keep it up!"

    return render_template("front.html", message=[msg1, msg2])
if __name__ == "__main__":
    app.run(debug=True)
