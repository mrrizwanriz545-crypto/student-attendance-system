# Student Attendance Management System

A lightweight, operating-system-native web application built with **Python (Flask)**, **SQLite (WAL Mode)**, and **Vanilla HTML/CSS/JavaScript** for tracking daily student attendance and generating CSV reports.

## Architecture & OS Concepts
- **Process & Thread Management:** Multi-threaded HTTP request handling (`threaded=True`) over local TCP/IP loopback (`127.0.0.1:5000`).
- **File System & Concurrency:** Embedded SQLite3 storage utilizing Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and foreign-key constraints for atomic ACID transactions.
- **I/O Streaming:** In-memory `io.StringIO` buffer streaming for instant CSV report downloads without temporary disk clutter.

## Project Structure
```text
student-attendance-system/
├── app.py              # Flask REST API & CSV stream controller
├── database.py         # SQLite schema, WAL setup & CRUD queries
├── requirements.txt    # Python dependencies
├── .gitignore          # Git exclusion rules
└── templates/
    └── index.html      # Single-page responsive frontend UI
## Application Output
![Student Attendance Management System Output](output.png)
