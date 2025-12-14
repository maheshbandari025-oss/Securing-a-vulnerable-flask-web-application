from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps
from flask_wtf.csrf import CSRFProtect
import secrets

# Load environment variables
load_dotenv()

app = Flask(__name__)

# FIX #1: Use environment variable for secret key with fallback to secure random
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS

# FIX #6: Enable CSRF Protection
csrf = CSRFProtect(app)

# Track security events for demonstration
security_events = []

def get_db():
    conn = sqlite3.connect('secure_app.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL,
            created_by TEXT
        )
    ''')
    
    # Insert default users with strong password hashing
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        # FIX #3: Use bcrypt-based password hashing instead of MD5
        admin_hash = generate_password_hash('admin', method='pbkdf2:sha256', salt_length=16)
        user_hash = generate_password_hash('user', method='pbkdf2:sha256', salt_length=16)
        
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      ('admin', admin_hash, 'admin'))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      ('user', user_hash, 'user'))
    
    conn.commit()
    conn.close()

# FIX #7: Role-based access control decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please login first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please login first.', 'error')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Unauthorized! Admin access required.', 'error')
            security_events.append({
                'type': 'Unauthorized Access Attempt',
                'user': session.get('username'),
                'action': 'Attempted to access admin function',
                'endpoint': request.path
            })
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# FIX #9: Input validation functions
def validate_product_input(name, description, price):
    errors = []
    
    # Validate name
    if not name or len(name.strip()) == 0:
        errors.append('Product name is required.')
    elif len(name) > 100:
        errors.append('Product name must be less than 100 characters.')
    
    # Validate description
    if not description or len(description.strip()) == 0:
        errors.append('Product description is required.')
    elif len(description) > 1000:
        errors.append('Product description must be less than 1000 characters.')
    
    # Validate price
    try:
        price_float = float(price)
        if price_float <= 0:
            errors.append('Price must be greater than 0.')
        elif price_float > 999999.99:
            errors.append('Price must be less than 1,000,000.')
    except (ValueError, TypeError):
        errors.append('Price must be a valid number.')
    
    return errors

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # FIX #9: Basic input validation
        if not username or not password:
            flash('Username and password are required.', 'error')
            return render_template('login.html')
        
        if len(username) > 50:
            flash('Invalid username.', 'error')
            return render_template('login.html')
        
        conn = get_db()
        cursor = conn.cursor()
        
        # FIX #2: Use parameterized query to prevent SQL injection
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        # FIX #3: Use secure password verification
        if user and check_password_hash(user['password'], password):
            session['username'] = user['username']
            session['role'] = user['role']
            session.permanent = True
            flash(f'Welcome {user["username"]}!', 'success')
            
            security_events.append({
                'type': 'Successful Login',
                'user': username,
                'role': user['role']
            })
            
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'error')
            security_events.append({
                'type': 'Failed Login Attempt',
                'username': username
            })
    
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY id DESC")
    products = cursor.fetchall()
    conn.close()
    
    return render_template('dashboard.html', products=products, security_events=security_events)

@app.route('/products/add', methods=['GET', 'POST'])
@login_required
@admin_required  # FIX #7: Only admins can add products
def add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', '')
        
        # FIX #9: Validate input
        errors = validate_product_input(name, description, price)
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('add_product.html')
        
        # FIX #4: Input is automatically escaped by Jinja2 (removed |safe filter)
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO products (name, description, price, created_by) VALUES (?, ?, ?, ?)",
                      (name, description, float(price), session['username']))
        conn.commit()
        conn.close()
        
        security_events.append({
            'type': 'Product Added',
            'user': session['username'],
            'product': name
        })
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_product.html')

@app.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # FIX #5: Check if product exists first
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        conn.close()
        flash('Product not found!', 'error')
        return redirect(url_for('dashboard'))
    
    # FIX #5: IDOR protection - verify ownership or admin privilege
    if product['created_by'] != session['username'] and session.get('role') != 'admin':
        conn.close()
        flash('Unauthorized! You can only edit your own products.', 'error')
        security_events.append({
            'type': 'IDOR Attempt Blocked',
            'user': session['username'],
            'attempted_product_id': product_id,
            'product_owner': product['created_by']
        })
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', '')
        
        # FIX #9: Validate input
        errors = validate_product_input(name, description, price)
        
        if errors:
            conn.close()
            for error in errors:
                flash(error, 'error')
            return render_template('edit_product.html', product=product)
        
        cursor.execute("UPDATE products SET name=?, description=?, price=? WHERE id=?",
                      (name, description, float(price), product_id))
        conn.commit()
        conn.close()
        
        security_events.append({
            'type': 'Product Updated',
            'user': session['username'],
            'product_id': product_id
        })
        
        flash('Product updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    conn.close()
    return render_template('edit_product.html', product=product)

@app.route('/products/delete/<int:product_id>', methods=['POST'])  # FIX #6: Changed to POST only
@login_required
def delete_product(product_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # FIX #5: Verify ownership or admin privilege before deletion
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    product = cursor.fetchone()
    
    if not product:
        conn.close()
        flash('Product not found!', 'error')
        return redirect(url_for('dashboard'))
    
    if product['created_by'] != session['username'] and session.get('role') != 'admin':
        conn.close()
        flash('Unauthorized! You can only delete your own products.', 'error')
        security_events.append({
            'type': 'IDOR Delete Attempt Blocked',
            'user': session['username'],
            'attempted_product_id': product_id
        })
        return redirect(url_for('dashboard'))
    
    cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()
    
    security_events.append({
        'type': 'Product Deleted',
        'user': session['username'],
        'product_id': product_id
    })
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/security-events')
@login_required
def view_security_events():
    return render_template('security_events.html', events=security_events)

@app.route('/logout')
def logout():
    username = session.get('username', 'Unknown')
    session.clear()
    flash('Logged out successfully', 'success')
    
    security_events.append({
        'type': 'User Logout',
        'user': username
    })
    
    return redirect(url_for('login'))

# FIX #10: Add security headers
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', error='Internal server error'), 500

if __name__ == '__main__':
    init_db()
    # FIX #8: Disable debug mode and bind to localhost only
    # Use environment variable to control debug mode
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='127.0.0.1', port=5000)
