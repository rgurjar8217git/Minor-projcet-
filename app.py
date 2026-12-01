from functools import wraps
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import config
from db import query

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def login_required(role):
    def deco(f):
        @wraps(f)
        def wrapper(*a, **kw):
            if session.get("role") != role:
                flash("Please login first.", "error")
                return redirect(url_for("admin_login" if role == "admin" else "login"))
            return f(*a, **kw)
        return wrapper
    return deco


@app.route("/")
def index():
    return render_template("index.html")


# ---------- Register / Login ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        pw = request.form["password"]
        if not name or not email or len(pw) < 6:
            flash("Fill all fields. Password must be at least 6 characters.", "error")
        elif query("SELECT id FROM users WHERE email=%s", (email,), one=True):
            flash("Email already registered.", "error")
        else:
            query("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,'student')",
                  (name, email, generate_password_hash(pw)), commit=True)
            flash("Registered! Please login.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


def do_login(role, template, target):
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        user = query("SELECT * FROM users WHERE email=%s AND role=%s", (email, role), one=True)
        if user and check_password_hash(user["password"], request.form["password"]):
            session.clear()
            session.update(user_id=user["id"], name=user["name"], role=role)
            return redirect(url_for(target))
        flash("Wrong email or password.", "error")
    return render_template(template)


@app.route("/login", methods=["GET", "POST"])
def login():
    return do_login("student", "login.html", "student_dashboard")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    return do_login("admin", "admin_login.html", "admin_dashboard")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ---------- Student ----------
@app.route("/student/dashboard")
@login_required("student")
def student_dashboard():
    bookings = query("""SELECT b.*, l.name AS lab FROM bookings b JOIN labs l ON l.id=b.lab_id
                        WHERE b.user_id=%s ORDER BY b.booking_date DESC, b.start_time DESC""",
                     (session["user_id"],))
    complaints = query("SELECT * FROM complaints WHERE user_id=%s ORDER BY id DESC",
                       (session["user_id"],))
    return render_template("student_dashboard.html", bookings=bookings, complaints=complaints)


@app.route("/student/book", methods=["GET", "POST"])
@login_required("student")
def book():
    labs = query("SELECT * FROM labs ORDER BY name")
    if request.method == "POST":
        lab_id = request.form["lab_id"]
        d = request.form["booking_date"]
        start = request.form["start_time"]
        end = request.form["end_time"]
        purpose = request.form["purpose"].strip()
        if d < str(date.today()):
            flash("Date cannot be in the past.", "error")
        elif start >= end:
            flash("End time must be after start time.", "error")
        else:
            clash = query("""SELECT id FROM bookings WHERE lab_id=%s AND booking_date=%s
                             AND status IN ('pending','approved')
                             AND start_time < %s AND end_time > %s""",
                          (lab_id, d, end, start), one=True)
            if clash:
                flash("This lab is already booked for that time. Choose another slot.", "error")
            else:
                query("""INSERT INTO bookings(user_id,lab_id,booking_date,start_time,end_time,purpose)
                         VALUES(%s,%s,%s,%s,%s,%s)""",
                      (session["user_id"], lab_id, d, start, end, purpose), commit=True)
                flash("Booking request sent. Waiting for admin approval.", "success")
                return redirect(url_for("student_dashboard"))
    return render_template("book.html", labs=labs, today=date.today())


@app.route("/student/cancel/<int:bid>")
@login_required("student")
def cancel_booking(bid):
    query("""UPDATE bookings SET status='cancelled' WHERE id=%s AND user_id=%s
             AND status IN ('pending','approved')""", (bid, session["user_id"]), commit=True)
    flash("Booking cancelled.", "success")
    return redirect(url_for("student_dashboard"))


@app.route("/student/complaint", methods=["GET", "POST"])
@login_required("student")
def complaint():
    if request.method == "POST":
        subject = request.form["subject"].strip()
        message = request.form["message"].strip()
        if subject and message:
            query("INSERT INTO complaints(user_id,subject,message) VALUES(%s,%s,%s)",
                  (session["user_id"], subject, message), commit=True)
            flash("Complaint submitted.", "success")
            return redirect(url_for("student_dashboard"))
        flash("Fill both fields.", "error")
    return render_template("complaint.html")


# ---------- Admin ----------
@app.route("/admin/dashboard")
@login_required("admin")
def admin_dashboard():
    bookings = query("""SELECT b.*, l.name AS lab, u.name AS student FROM bookings b
                        JOIN labs l ON l.id=b.lab_id JOIN users u ON u.id=b.user_id
                        ORDER BY FIELD(b.status,'pending','approved','rejected','cancelled'),
                        b.booking_date""")
    complaints = query("""SELECT c.*, u.name AS student FROM complaints c
                          JOIN users u ON u.id=c.user_id ORDER BY c.status, c.id DESC""")
    labs = query("SELECT * FROM labs ORDER BY name")
    stats = {
        "students": query("SELECT COUNT(*) n FROM users WHERE role='student'", one=True)["n"],
        "pending": query("SELECT COUNT(*) n FROM bookings WHERE status='pending'", one=True)["n"],
        "approved": query("SELECT COUNT(*) n FROM bookings WHERE status='approved'", one=True)["n"],
        "open": query("SELECT COUNT(*) n FROM complaints WHERE status='open'", one=True)["n"],
    }
    return render_template("admin_dashboard.html", bookings=bookings,
                           complaints=complaints, labs=labs, stats=stats)


@app.route("/admin/booking/<int:bid>/<action>")
@login_required("admin")
def booking_action(bid, action):
    if action in ("approve", "reject"):
        status = "approved" if action == "approve" else "rejected"
        query("UPDATE bookings SET status=%s WHERE id=%s", (status, bid), commit=True)
        flash("Booking " + status + ".", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/complaint/<int:cid>/resolve")
@login_required("admin")
def resolve_complaint(cid):
    query("UPDATE complaints SET status='resolved' WHERE id=%s", (cid,), commit=True)
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/lab/add", methods=["POST"])
@login_required("admin")
def add_lab():
    name = request.form["name"].strip()
    cap = request.form.get("capacity", "30")
    if name and cap.isdigit():
        if query("SELECT id FROM labs WHERE name=%s", (name,), one=True):
            flash("Lab already exists.", "error")
        else:
            query("INSERT INTO labs(name,capacity) VALUES(%s,%s)", (name, int(cap)), commit=True)
            flash("Lab added.", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
