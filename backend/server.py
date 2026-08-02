import os
import subprocess
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'abbey_school_secret_2026')

TEACHER_PIN = "1234"

# In-memory stores
USERS = {} # format: {username: {"password": pwd, "role": role}}
ANNOUNCEMENTS = [
    {"id": 1, "title": "Welcome to Abbey School", "content": "Welcome students and faculty to the new academic session.", "date": "2026-08-02", "author": "Admin"}
]
ASSIGNMENTS = [
    {"id": 1, "title": "Math Quiz 1", "description": "Solve problems on page 42.", "due": "2026-08-10"}
]
SUBMISSIONS = [] # format: {"student": username, "assignment_title": title, "content": text, "date": "..."}

def run_c_core():
    try:
        binary_path = os.path.abspath('cpp/portal_core')
        result = subprocess.run([binary_path], capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except Exception:
        return "C Engine Active"

@app.route('/')
def home():
    engine_status = run_c_core()
    return render_template('index.html', announcements=ANNOUNCEMENTS, assignments=ASSIGNMENTS, engine_status=engine_status)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        pin = request.form.get('pin', '')

        if username in USERS:
            flash('Username already exists!', 'danger')
            return redirect(url_for('signup'))

        if role == 'teacher' and pin != TEACHER_PIN:
            flash('Invalid Teacher Security PIN! Access Denied.', 'danger')
            return redirect(url_for('signup'))

        USERS[username] = {"password": password, "role": role}
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        pin = request.form.get('pin', '')

        if username not in USERS or USERS[username]['password'] != password or USERS[username]['role'] != role:
            flash('Invalid credentials or role selection!', 'danger')
            return redirect(url_for('login'))

        if role == 'teacher' and pin != TEACHER_PIN:
            flash('Invalid Teacher Security PIN!', 'danger')
            return redirect(url_for('login'))

        session['user'] = username
        session['role'] = role
        flash(f'Logged in successfully as {role.capitalize()}!', 'success')
        
        if role == 'student':
            return redirect(url_for('student_dashboard'))
        elif role == 'teacher':
            return redirect(url_for('teacher_dashboard'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('home'))

@app.route('/dashboard/student', methods=['GET', 'POST'])
def student_dashboard():
    if session.get('role') != 'student':
        flash('Student access required.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        assignment_title = request.form.get('assignment_title')
        content = request.form.get('content')
        if assignment_title and content:
            SUBMISSIONS.append({
                "student": session.get('user'),
                "assignment_title": assignment_title,
                "content": content,
                "date": "2026-08-02"
            })
            flash('Assignment submitted successfully!', 'success')

    # Filter submissions for current student
    my_submissions = [s for s in SUBMISSIONS if s['student'] == session.get('user')]
    return render_template('student_dashboard.html', assignments=ASSIGNMENTS, announcements=ANNOUNCEMENTS, submissions=my_submissions)

@app.route('/dashboard/teacher', methods=['GET', 'POST'])
def teacher_dashboard():
    if session.get('role') != 'teacher':
        flash('Teacher Security PIN verification required.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add_announcement':
            title = request.form.get('title')
            content = request.form.get('content')
            if title and content:
                new_id = len(ANNOUNCEMENTS) + 1
                ANNOUNCEMENTS.insert(0, {"id": new_id, "title": title, "content": content, "date": "2026-08-02", "author": session.get('user')})
                flash('Announcement published!', 'success')
                
        elif action == 'add_assignment':
            title = request.form.get('title')
            desc = request.form.get('description')
            due = request.form.get('due')
            if title and desc:
                new_id = len(ASSIGNMENTS) + 1
                ASSIGNMENTS.insert(0, {"id": new_id, "title": title, "description": desc, "due": due})
                flash('Assignment posted!', 'success')

    return render_template('teacher_dashboard.html', announcements=ANNOUNCEMENTS, assignments=ASSIGNMENTS, submissions=SUBMISSIONS)

@app.route('/remove_announcement/<int:item_id>')
def remove_announcement(item_id):
    if session.get('role') == 'teacher':
        global ANNOUNCEMENTS
        ANNOUNCEMENTS = [a for a in ANNOUNCEMENTS if a['id'] != item_id]
        flash('Announcement removed.', 'info')
    return redirect(url_for('teacher_dashboard'))

@app.route('/remove_assignment/<int:item_id>')
def remove_assignment(item_id):
    if session.get('role') == 'teacher':
        global ASSIGNMENTS
        ASSIGNMENTS = [a for a in ASSIGNMENTS if a['id'] != item_id]
        flash('Assignment removed.', 'info')
    return redirect(url_for('teacher_dashboard'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
