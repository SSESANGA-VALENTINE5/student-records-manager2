from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_

app = Flask(__name__)
app.config["SECRET_KEY"] = "student_records_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------------------
# Database Model
# ---------------------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    reg_number = db.Column(db.String(50), unique=True, nullable=False)
    course = db.Column(db.String(120), nullable=False)
    year = db.Column(db.Integer, nullable=False)

    def __repr__(self):
        return f"<Student {self.reg_number}>"


# ---------------------------
# Create DB Tables
# ---------------------------
with app.app_context():
    db.create_all()


# ---------------------------
# Routes
# ---------------------------

@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    sort = request.args.get("sort", "name").strip()
    order = request.args.get("order", "asc").strip()

    query = Student.query

    # Search feature
    if search:
        query = query.filter(
            or_(
                Student.name.ilike(f"%{search}%"),
                Student.reg_number.ilike(f"%{search}%")
            )
        )

    # Sorting feature
    sort_map = {
        "name": Student.name,
        "year": Student.year,
        "course": Student.course,
        "reg_number": Student.reg_number
    }

    sort_column = sort_map.get(sort, Student.name)

    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    students = query.all()

    return render_template(
        "index.html",
        students=students,
        search=search,
        sort=sort,
        order=order
    )


@app.route("/student/<int:student_id>")
def view_student(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template("view_student.html", student=student)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        reg_number = request.form.get("reg_number", "").strip()
        course = request.form.get("course", "").strip()
        year = request.form.get("year", "").strip()

        # Validation
        if not name or not reg_number or not course or not year:
            flash("All fields are required.", "danger")
            return redirect(url_for("add_student"))

        if not year.isdigit() or int(year) < 1 or int(year) > 7:
            flash("Year must be a valid number (1 - 7).", "danger")
            return redirect(url_for("add_student"))

        existing = Student.query.filter_by(reg_number=reg_number).first()
        if existing:
            flash("Registration number already exists. Use a unique one.", "danger")
            return redirect(url_for("add_student"))

        student = Student(
            name=name,
            reg_number=reg_number,
            course=course,
            year=int(year)
        )

        db.session.add(student)
        db.session.commit()

        flash("Student added successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_student.html")


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        reg_number = request.form.get("reg_number", "").strip()
        course = request.form.get("course", "").strip()
        year = request.form.get("year", "").strip()

        # Validation
        if not name or not reg_number or not course or not year:
            flash("All fields are required.", "danger")
            return redirect(url_for("edit_student", student_id=student_id))

        if not year.isdigit() or int(year) < 1 or int(year) > 7:
            flash("Year must be a valid number (1 - 7).", "danger")
            return redirect(url_for("edit_student", student_id=student_id))

        # Unique reg number validation
        existing = Student.query.filter(Student.reg_number == reg_number, Student.id != student.id).first()
        if existing:
            flash("Registration number already exists. Use a unique one.", "danger")
            return redirect(url_for("edit_student", student_id=student_id))

        student.name = name
        student.reg_number = reg_number
        student.course = course
        student.year = int(year)

        db.session.commit()

        flash("Student updated successfully!", "success")
        return redirect(url_for("view_student", student_id=student.id))

    return render_template("edit_student.html", student=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully.", "warning")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)

