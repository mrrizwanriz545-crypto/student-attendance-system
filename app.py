import csv
import io
from datetime import date
from flask import Flask, jsonify, render_template, request, Response
import database

app = Flask(__name__)

# Initialize SQLite database and tables on startup
database.init_db()


@app.route("/")
def index():
    """Serves the main frontend interface."""
    return render_template("index.html")


@app.route("/api/students", methods=["POST"])
def create_student():
    """Adds a new student via JSON payload."""
    data = request.get_json()
    roll_no = data.get("roll_no", "").strip()
    name = data.get("name", "").strip()
    department = data.get("department", "").strip()

    if not roll_no or not name or not department:
        return jsonify({"success": False, "message": "All fields are required."}), 400

    success, message = database.add_student(roll_no, name, department)
    status_code = 201 if success else 409
    return jsonify({"success": success, "message": message}), status_code


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def remove_student(student_id):
    """Deletes a student record."""
    database.delete_student(student_id)
    return jsonify({"success": True, "message": "Student deleted."})


@app.route("/api/attendance", methods=["GET"])
def fetch_attendance():
    """Returns student roster and attendance status for a specified date."""
    target_date = request.args.get("date", date.today().isoformat())
    records = database.get_attendance_for_date(target_date)
    return jsonify({"date": target_date, "records": records})


@app.route("/api/attendance", methods=["POST"])
def update_attendance():
    """Saves batch attendance records for a specific date."""
    data = request.get_json()
    target_date = data.get("date", date.today().isoformat())
    records = data.get("records", [])

    success, message = database.save_batch_attendance(target_date, records)
    status_code = 200 if success else 500
    return jsonify({"success": success, "message": message}), status_code


@app.route("/api/export", methods=["GET"])
def export_csv():
    """Generates and streams a downloadable CSV attendance report."""
    target_date = request.args.get("date", date.today().isoformat())
    records = database.get_attendance_for_date(target_date)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Roll Number", "Student Name",
                    "Department", "Date", "Status"])

    for row in records:
        writer.writerow([
            row["roll_no"],
            row["name"],
            row["department"],
            target_date,
            row["status"],
        ])

    csv_data = output.getvalue()
    output.close()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=attendance_report_{target_date}.csv"
        },
    )


if __name__ == "__main__":
    # Runs multi-threaded local development server
    app.run(host="127.0.0.1", port=5000, debug=True, threaded=True)
