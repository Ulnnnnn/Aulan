from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = 'secretkey123'

# =========================
# DATABASE
# =========================

def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        password TEXT NOT NULL
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# =========================
# HASH PASSWORD SHA-256
# =========================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# =========================
# HOME
# =========================

@app.route('/')
def home():
    return redirect(url_for('login'))

# =========================
# REGISTER
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    hashed_password = None

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # cek password
        if password != confirm_password:
            flash('Password tidak cocok!')
            return redirect(url_for('register'))

        # hash password
        hashed_password = hash_password(password)

        # simpan ke database
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute('''
        INSERT INTO users (username, email, phone, password)
        VALUES (?, ?, ?, ?)
        ''', (username, email, phone, hashed_password))

        conn.commit()
        conn.close()

        flash('Registrasi berhasil!')

        return render_template(
            'register.html',
            hash_result=hashed_password
        )

    return render_template(
        'register.html',
        hash_result=hashed_password
    )

# =========================
# LOGIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        # hash password input
        hashed_password = hash_password(password)

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute('''
        SELECT * FROM users
        WHERE email=? AND password=?
        ''', (email, hashed_password))

        user = cursor.fetchone()

        conn.close()

        # verifikasi login
        if user:
            session['user'] = user[1]
            session['status'] = 'Login Berhasil'

            return redirect(url_for('dashboard'))

        else:
            flash('Email atau password salah!')

    return render_template('login.html')

# =========================
# DASHBOARD
# =========================

@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template(
        'dashboard.html',
        username=session['user'],
        status=session['status']
    )

# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.clear()

    flash('Logout berhasil!')

    return redirect(url_for('login'))

# =========================
# RUN APP
# =========================

if __name__ == '__main__':
    app.run(debug=True)