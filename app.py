import os
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from database import DatabaseManager
import hashlib
import secrets
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Initialize database
db = DatabaseManager()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = db.authenticate_user(username, hash_password(password))
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return jsonify({'success': True, 'message': 'Login successful!'})
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials!'})
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if len(username) < 3:
            return jsonify({'success': False, 'message': 'Username must be at least 3 characters!'})
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters!'})
        
        if password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match!'})
        
        if db.user_exists(username):
            return jsonify({'success': False, 'message': 'Username already exists!'})
        
        if db.create_user(username, hash_password(password)):
            return jsonify({'success': True, 'message': 'Registration successful!'})
        else:
            return jsonify({'success': False, 'message': 'Registration failed!'})
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    passwords = db.get_user_passwords(session['user_id'])
    return render_template('dashboard.html', username=session['username'], passwords=passwords)

@app.route('/add_password', methods=['POST'])
@login_required
def add_password():
    try:
        website = request.json['website']
        username = request.json['username']
        password = request.json['password']
        
        db.add_password(session['user_id'], website, username, password)
        return jsonify({'success': True, 'message': 'Password added successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/delete_password/<int:password_id>', methods=['DELETE'])
@login_required
def delete_password(password_id):
    try:
        db.delete_password(session['user_id'], password_id)
        return jsonify({'success': True, 'message': 'Password deleted!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/generate_password', methods=['POST'])
@login_required
def generate_password():
    length = request.json.get('length', 12)
    use_uppercase = request.json.get('uppercase', True)
    use_numbers = request.json.get('numbers', True)
    use_symbols = request.json.get('symbols', True)
    
    characters = "abcdefghijklmnopqrstuvwxyz"
    if use_uppercase:
        characters += "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if use_numbers:
        characters += "0123456789"
    if use_symbols:
        characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return jsonify({'password': password})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)