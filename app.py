from flask import Flask, render_template, jsonify, request, redirect, url_for, session
from backup import get_progress, start_job_threaded, check_user

from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

@app.route('/')
def auth():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    if check_user(username, password):
        session['logged_in'] = True
        return redirect(url_for('index'))
    else:
        return render_template('login.html', error='Неверный логин или пароль')

@app.route('/get-backup')
def index():
    if not session.get('logged_in'):
        return redirect(url_for('auth'))
    return render_template('index.html')

@app.route("/start-backup", methods=["POST"])
def start_backup():
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    start_job_threaded()
    return '', 202

@app.route('/progress')
def progress():
    if not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401
    percent, status = get_progress()
    return jsonify({'percent': percent, 'status': status})

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('auth'))

if __name__ == '__main__':
    app.run()
