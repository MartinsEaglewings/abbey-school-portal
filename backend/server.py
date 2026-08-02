import os
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'abbey_school_secret_key_2026')

ANNOUNCEMENTS = [
    {
        "title": "Welcome to Abbey School Portal",
        "content": "Academic schedules and registration procedures are now live.",
        "date": "2026-08-02"
    },
    {
        "title": "Library & E-Resources",
        "content": "Digital courseware is now accessible for all registered students.",
        "date": "2026-08-01"
    }
]

@app.route('/')
def home():
    return render_template('index.html', announcements=ANNOUNCEMENTS)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username and password:
            session['user'] = username
            flash('Logged in successfully!', 'success')
            return redirect(url_for('home'))
        flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        flash('Account created! Please log in.', 'info')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
