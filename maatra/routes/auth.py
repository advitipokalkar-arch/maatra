"""
Authentication routes — Login, Board Selector
Session-based (no database required)
"""

from flask import Blueprint, render_template, request, session, redirect, url_for

auth_bp = Blueprint('auth', __name__)

# Simple in-memory user store for hackathon demo
DEMO_USERS = {
    'demo': {'name': 'Demo Student', 'phone': '9999999999', 'password': 'demo123'},
}

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        phone    = request.form.get('phone', '').strip()
        password = request.form.get('password', '').strip()

        # For hackathon: accept any non-empty credentials
        if name and phone and password:
            session['student_name'] = name
            session['phone'] = phone
            return redirect(url_for('auth.board'))
        else:
            error = 'Please fill all fields.'

    return render_template('login.html', error=error)


@auth_bp.route('/board', methods=['GET', 'POST'])
def board():
    if 'student_name' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        session['board'] = request.form.get('board', 'CBSE')
        session['grade'] = request.form.get('grade', '6')
        return redirect(url_for('home'))

    return render_template('board.html')
