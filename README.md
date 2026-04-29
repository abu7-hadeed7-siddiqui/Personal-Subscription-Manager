# Personal-Subscription-Manager
It is a database management system project where we can mange our subscription 

# 📺 Personal Subscription Manager

> A web-based Database Management System to track all your digital subscriptions in one place.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-2.x-black?logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql)
![HTML](https://img.shields.io/badge/HTML5-CSS3-red?logo=html5)

---

## 🚀 Features

- 🔐 Secure login and registration system
- 📊 Dashboard with live summary cards
- ➕ Add, edit and delete subscriptions
- 💰 Automatic monthly and yearly cost calculator
- 🔔 Billing reminders for next 7 days
- 📋 Category-wise spending breakdown
- 🗃️ Audit log and deletion history via triggers
- 🌙 Beautiful animated dark theme UI

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Jinja2 |
| Backend | Python, Flask |
| Database | MySQL |
| Tools | Jupyter Notebook, Anaconda |

---

## 🗄️ Database Design

- **users** table — stores login credentials
- **subscriptions** table — stores all subscription data
- **audit_log** table — tracks every change
- **subscription_history** — saves deleted subscriptions
- One-to-Many relationship between users and subscriptions
- 3 Triggers, 5 Stored Procedures, 2 Functions implemented

---

## ⚙️ How to Run

1. Clone the repository:
   git clone https://github.com/YOUR_USERNAME/personal-subscription-manager.git

2. Install dependencies:
   pip install flask mysql-connector-python

3. Run database.sql in MySQL Workbench

4. Update password in app.py:
   password = "your_mysql_password"

5. Start Flask server:
   python app.py

6. Open browser:
   http://localhost:5000


---

## 📚 Academic Info

- Subject: Database Management Systems (DBMS)
- Academic Year: 2025-2026
- Project Type: Mini Project

---

*Built with ❤️ using Flask + MySQL*
