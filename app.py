import os
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import date

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- DATABASE CONFIG ----------------

database_url = os.getenv("DATABASE_URL")

if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ---------------- TABLES ----------------

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    department = db.Column(db.String(100))


class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bill_number = db.Column(db.String(50))
    student_name = db.Column(db.String(100))
    department = db.Column(db.String(100))
    amount = db.Column(db.Integer)
    payment_date = db.Column(db.String(20))
    status = db.Column(db.String(20))


# ---------------- LOGIN ----------------

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["user"] = username
            return redirect(url_for("home"))
        else:
            return "Invalid Login"

    return render_template("login.html")


@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# ---------------- STUDENT ----------------

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form["name"]
        department = request.form["department"]

        student = Student(name=name, department=department)
        db.session.add(student)
        db.session.commit()

        return redirect(url_for("home"))

    return render_template("add_student.html")


# ---------------- BILL ----------------

@app.route("/create_bill", methods=["GET", "POST"])
def create_bill():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        bill = Bill(
            bill_number=request.form["bill_number"],
            student_name=request.form["student_name"],
            department=request.form["department"],
            amount=request.form["amount"],
            payment_date=request.form["payment_date"],
            status=request.form["status"]
        )
        db.session.add(bill)
        db.session.commit()

        return redirect(url_for("view_bills"))

    return render_template("create_bill.html")


@app.route("/view_bills")
def view_bills():
    if "user" not in session:
        return redirect(url_for("login"))

    bills = Bill.query.all()
    return render_template("view_bills.html", bills=bills)


@app.route("/bill/<int:id>")
def bill(id):
    if "user" not in session:
        return redirect(url_for("login"))

    bill = Bill.query.get_or_404(id)
    return render_template("bill.html", bill=bill)


# ---------------- DATABASE CREATE ----------------

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
