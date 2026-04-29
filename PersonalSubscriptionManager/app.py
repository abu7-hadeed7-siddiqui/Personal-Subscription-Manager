# ============================================================
# app.py — Personal Subscription Manager
# Flask Backend with Login + Register + Full CRUD
# ============================================================

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
import mysql.connector
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "subscription_manager_secret_2025"


# ── DATABASE CONNECTION ──────────────────────────────────────
def get_connection():
    return mysql.connector.connect(
        host     = "localhost",
        user     = "root",
        password = "sabkapapa",   # ← PUT YOUR PASSWORD HERE
        database = "subscription_manager"
    )


# ============================================================
# ROUTE 1: HOME → redirect to login or dashboard
# ============================================================
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))


# ============================================================
# ROUTE 2: LOGIN
# ============================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    error   = None
    success = request.args.get('success')  # show msg after register

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE username = %s AND password = %s",
            (username, password)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['user_id']  = user['user_id']
            session['username'] = user['username']
            flash(f"Welcome back, {user['username']}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            error = "Incorrect username or password. Please try again."

    return render_template('login.html', error=error, success=success)


# ============================================================
# ROUTE 3: REGISTER (NEW!)
# ============================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    # Already logged in → go to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    error = None

    if request.method == 'POST':
        username         = request.form['username'].strip()
        email            = request.form['email'].strip()
        password         = request.form['password']
        confirm_password = request.form['confirm_password']

        # ── Validation ───────────────────────────────────────
        if len(username) < 3:
            error = "Username must be at least 3 characters long."

        elif len(password) < 6:
            error = "Password must be at least 6 characters long."

        elif password != confirm_password:
            error = "Passwords do not match. Please try again."

        else:
            conn   = get_connection()
            cursor = conn.cursor(dictionary=True)

            # Check if username already exists
            cursor.execute(
                "SELECT user_id FROM users WHERE username = %s",
                (username,)
            )
            existing_user = cursor.fetchone()

            # Check if email already exists
            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (email,)
            )
            existing_email = cursor.fetchone()

            if existing_user:
                error = f"Username '{username}' is already taken. Please choose another."

            elif existing_email:
                error = "This email is already registered. Try logging in instead."

            else:
                # ── Save new user to database ─────────────────
                cursor.execute(
                    """
                    INSERT INTO users (username, password, email)
                    VALUES (%s, %s, %s)
                    """,
                    (username, password, email)
                )
                conn.commit()

                cursor.close()
                conn.close()

                # Redirect to login with success message
                return redirect(
                    url_for('login', success=f"Account created! Welcome, {username}. Please sign in.")
                )

            cursor.close()
            conn.close()

    return render_template('register.html', error=error)


# ============================================================
# ROUTE 4: LOGOUT
# ============================================================
@app.route('/logout')
def logout():
    username = session.get('username', '')
    session.clear()
    flash(f"You have been signed out. See you soon, {username}!", 'success')
    return redirect(url_for('login'))


# ============================================================
# ROUTE 5: DASHBOARD
# ============================================================
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id  = session['user_id']
    username = session['username']

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # All subscriptions for this user
    cursor.execute("""
        SELECT * FROM subscriptions
        WHERE user_id = %s
        ORDER BY billing_date ASC
    """, (user_id,))
    subscriptions = cursor.fetchall()

    # Monthly total (active only)
    cursor.execute("""
        SELECT COALESCE(SUM(cost), 0) AS total
        FROM subscriptions
        WHERE user_id = %s AND status = 'active'
    """, (user_id,))
    monthly_total = round(float(cursor.fetchone()['total']), 2)
    yearly_total  = round(monthly_total * 12, 2)

    # Count active subscriptions
    cursor.execute("""
        SELECT COUNT(*) AS count
        FROM subscriptions
        WHERE user_id = %s AND status = 'active'
    """, (user_id,))
    total_count = cursor.fetchone()['count']

    # Billing reminders — next 7 days
    cursor.execute("""
        SELECT
            service_name,
            cost,
            billing_date,
            DATEDIFF(billing_date, CURDATE()) AS days_left
        FROM subscriptions
        WHERE
            user_id = %s
            AND status = 'active'
            AND billing_date BETWEEN CURDATE()
                AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)
        ORDER BY billing_date ASC
    """, (user_id,))
    reminders      = cursor.fetchall()
    upcoming_count = len(reminders)

    cursor.close()
    conn.close()

    return render_template('index.html',
        username       = username,
        subscriptions  = subscriptions,
        monthly_total  = monthly_total,
        yearly_total   = yearly_total,
        total_count    = total_count,
        reminders      = reminders,
        upcoming_count = upcoming_count
    )


# ============================================================
# ROUTE 6: ADD SUBSCRIPTION
# ============================================================
@app.route('/add', methods=['GET', 'POST'])
def add_subscription():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        user_id      = session['user_id']
        service_name = request.form['service_name'].strip()
        category     = request.form['category']
        cost         = request.form['cost']
        billing_date = request.form['billing_date']
        notes        = request.form.get('notes', '').strip()

        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO subscriptions
                (user_id, service_name, category,
                 cost, billing_date, status, notes)
            VALUES (%s, %s, %s, %s, %s, 'active', %s)
        """, (user_id, service_name, category, cost, billing_date, notes))
        conn.commit()
        cursor.close()
        conn.close()

        flash(f"✓ {service_name} added successfully!", 'success')
        return redirect(url_for('dashboard'))

    return render_template('add.html')


# ============================================================
# ROUTE 7: EDIT SUBSCRIPTION
# ============================================================
@app.route('/edit/<int:sub_id>', methods=['GET', 'POST'])
def edit_subscription(sub_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        service_name = request.form['service_name'].strip()
        category     = request.form['category']
        cost         = request.form['cost']
        billing_date = request.form['billing_date']
        status       = request.form['status']
        notes        = request.form.get('notes', '').strip()

        cursor.execute("""
            UPDATE subscriptions
            SET service_name = %s,
                category     = %s,
                cost         = %s,
                billing_date = %s,
                status       = %s,
                notes        = %s
            WHERE sub_id = %s
        """, (service_name, category, cost,
              billing_date, status, notes, sub_id))
        conn.commit()
        cursor.close()
        conn.close()

        flash(f"✓ {service_name} updated successfully!", 'success')
        return redirect(url_for('dashboard'))

    # GET — fetch existing data
    cursor.execute(
        "SELECT * FROM subscriptions WHERE sub_id = %s",
        (sub_id,)
    )
    sub = cursor.fetchone()

    if sub and sub['billing_date']:
        sub['billing_date'] = str(sub['billing_date'])

    cursor.close()
    conn.close()

    if not sub:
        flash('Subscription not found!', 'error')
        return redirect(url_for('dashboard'))

    return render_template('edit.html', sub=sub)


# ============================================================
# ROUTE 8: DELETE SUBSCRIPTION
# ============================================================
@app.route('/delete/<int:sub_id>')
def delete_subscription(sub_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT service_name FROM subscriptions WHERE sub_id = %s",
        (sub_id,)
    )
    result = cursor.fetchone()

    if result:
        service_name = result[0]
        cursor.execute(
            "DELETE FROM subscriptions WHERE sub_id = %s",
            (sub_id,)
        )
        conn.commit()
        flash(f"✓ {service_name} deleted.", 'success')
    else:
        flash('Subscription not found!', 'error')

    cursor.close()
    conn.close()
    return redirect(url_for('dashboard'))


# ============================================================
# RUN THE APP
# ============================================================
if __name__ == '__main__':
    app.run(debug=True, port=5000)