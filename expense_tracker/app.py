from flask import Flask, render_template, request, redirect, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Expense
import config
from utils.export_excel import export_to_excel
from utils.export_pdf import export_to_pdf
from datetime import datetime
from sqlalchemy import func

app = Flask(__name__)
app.secret_key = "super_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{config.MYSQL_USER}:{config.MYSQL_PASSWORD}@"
    f"{config.MYSQL_HOST}/{config.MYSQL_DB}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()

# Login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# --------------------- Authentication -----------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect("/dashboard")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")


# --------------------- Dashboard + CRUD -----------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()

    total = sum(e.amount for e in expenses)
    highest = max([e.amount for e in expenses], default=0)
    category_count = len(set([e.category for e in expenses]))

    # Category data for Pie chart
    category_data = (
        db.session.query(Expense.category, func.sum(Expense.amount))
        .filter_by(user_id=current_user.id)
        .group_by(Expense.category)
        .all()
    )
    categories = [cd[0] for cd in category_data]
    category_sums = [cd[1] for cd in category_data]

    # Monthly chart data
    monthly_data = (
        db.session.query(func.month(Expense.date), func.sum(Expense.amount))
        .filter_by(user_id=current_user.id)
        .group_by(func.month(Expense.date))
        .all()
    )
    months = [m[0] for m in monthly_data]
    month_totals = [m[1] for m in monthly_data]

    return render_template(
        "dashboard.html",
        expenses=expenses,
        total=total,
        highest=highest,
        category_count=category_count,
        categories=categories,
        category_sums=category_sums,
        months=months,
        month_totals=month_totals,
    )


@app.route("/add", methods=["POST"])
@login_required
def add_expense():
    name = request.form["name"]
    amount = float(request.form["amount"])
    category = request.form["category"]

    expense = Expense(
        name=name, amount=amount, category=category, user_id=current_user.id
    )
    db.session.add(expense)
    db.session.commit()
    return redirect("/dashboard")


@app.route("/delete/<int:id>")
@login_required
def delete_expense(id):
    expense = Expense.query.get(id)
    if expense.user_id == current_user.id:
        db.session.delete(expense)
        db.session.commit()
    return redirect("/dashboard")


# --------------------- Export -----------------------------

@app.route("/export/excel")
@login_required
def export_excel():
    expenses = [e.serialize() for e in Expense.query.filter_by(user_id=current_user.id)]
    file = export_to_excel(expenses)
    return send_file(file, as_attachment=True)


@app.route("/export/pdf")
@login_required
def export_pdf():
    expenses = [e.serialize() for e in Expense.query.filter_by(user_id=current_user.id)]
    file = export_to_pdf(expenses)
    return send_file(file, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
