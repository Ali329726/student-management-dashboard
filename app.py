
import os
from bson.objectid import ObjectId
from bson.errors import InvalidId
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_pymongo import PyMongo
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Application configuration
app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY", "development-secret-key"
)

app.config["MONGO_URI"] = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/student_management"
)

# MongoDB connection
mongo = PyMongo(app)


@app.route("/")
def index():
    """Display all students and dashboard statistics."""
    try:
        students = list(mongo.db.students.find().sort("name", 1))
        total_students = mongo.db.students.count_documents({})
        return render_template(
            "index.html",
            students=students,
            total_students=total_students
        )
    except PyMongoError:
        flash("Unable to connect to the student database.", "error")
        return render_template(
            "index.html",
            students=[],
            total_students=0
        )


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    """Add a new student."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not name or not email or not course:
            flash("All fields are required.", "error")
            return render_template("add_student.html")

        try:
            mongo.db.students.insert_one({
                "name": name,
                "email": email,
                "course": course
            })
            flash("Student added successfully.", "success")
            return redirect(url_for("index"))
        except PyMongoError:
            flash("Could not save the student.", "error")

    return render_template("add_student.html")


@app.route("/students/<student_id>/update", methods=["GET", "POST"])
def update_student(student_id):
    """Update an existing student."""
    try:
        student_object_id = ObjectId(student_id)
        student = mongo.db.students.find_one(
            {"_id": student_object_id}
        )

        if student is None:
            flash("Student not found.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            course = request.form.get("course", "").strip()

            if not name or not email or not course:
                flash("All fields are required.", "error")
                return render_template(
                    "update_student.html", student=student
                )

            mongo.db.students.update_one(
                {"_id": student_object_id},
                {"$set": {
                    "name": name,
                    "email": email,
                    "course": course
                }}
            )

            flash("Student updated successfully.", "success")
            return redirect(url_for("index"))

        return render_template("update_student.html", student=student)

    except (InvalidId, PyMongoError):
        flash("Unable to find or update this student.", "error")
        return redirect(url_for("index"))


@app.route("/students/<student_id>/delete", methods=["POST"])
def delete_student(student_id):
    """Delete a student record."""
    try:
        result = mongo.db.students.delete_one({
            "_id": ObjectId(student_id)
        })

        if result.deleted_count:
            flash("Student deleted successfully.", "success")
        else:
            flash("Student not found.", "error")

    except (InvalidId, PyMongoError):
        flash("Unable to delete this student.", "error")

    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Check application and MongoDB connectivity."""
    try:
        mongo.cx.admin.command("ping")
        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200
    except PyMongoError:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
