# Minor-projcet-
Smart Campus Resource System
# Smart Campus Resource Management System

A web-based application built with **Python (Flask)** and **MySQL** that allows students to book campus laboratories and submit maintenance complaints, while enabling administrators to manage lab schedules, approvals, and campus facilities.

---

## Features

### Student Portal
* **Authentication:** Secure student registration and login with hashed passwords.
* **Lab Booking:** Reserve available labs for specific dates and time slots.
* **Conflict Detection:** Automatically prevents double-booking of the same lab during overlapping hours.
* **Booking Management:** View booking statuses (`pending`, `approved`, `rejected`, `cancelled`) and cancel upcoming requests.
* **Complaints:** Submit facility or equipment complaints directly to administrators.

### Admin Dashboard
* **Overview Statistics:** Track total registered students, pending bookings, approved bookings, and open complaints.
* **Booking Approvals:** Approve or reject student lab reservation requests.
* **Complaint Resolution:** Review and mark student complaints as `resolved`.
* **Lab Management:** Add new laboratories and set seating capacities.

---

## Tech Stack
* **Backend:** Python 3, Flask 3.0.3, Werkzeug 3.0.3
* **Database:** MySQL (`mysql-connector-python` 9.0.0)
* **Frontend:** HTML, CSS (Jinja2 templates)

---

## Project Structure
```text
smart-campus/
├── app.py              # Main Flask application and routes
├── db.py               # MySQL database connection helper
├── init_db.py          # Database setup and default admin seeding script
├── schema.sql          # SQL database tables schema
├── config.py           # Database credentials and secret key configuration
├── requirements.txt    # Python dependencies
└── templates/          # HTML templates
```

---

## Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com
cd YOUR_REPO_NAME
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure `config.py`
Create a `config.py` file in the root directory and add your local MySQL credentials:
```python
SECRET_KEY = "your-secret-key"
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "your-mysql-password"
DB_NAME = "smart_campus"
```

### 4. Initialize the database
Make sure your MySQL server is running, then run the setup script once to create the tables, default labs, and default admin account:
```bash
python init_db.py
```

### 5. Run the application
```bash
python app.py
```
Open your browser and visit `http://127.0.0.1:5000`.

---

## Default Admin Login
* **URL:** `/admin/login`
* **Email:** `admin@campus.com`
* **Password:** `admin123`
