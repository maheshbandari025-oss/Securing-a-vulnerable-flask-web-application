# Intentionally Vulnerable Flask Web Application

## 🎓 Educational Project - Secure Web Development

This is a **deliberately insecure** web application created for educational purposes to demonstrate common security vulnerabilities and how to fix them.

## ⚠️ WARNING
**DO NOT deploy this application to production or any public-facing server!** This application contains intentional security vulnerabilities for learning purposes only.

## 📋 Project Requirements Met

### ✅ CRUD Operations
- **Create**: Add new products
- **Read**: View products on dashboard
- **Update**: Edit existing products
- **Delete**: Remove products

### ✅ Multi-Layer Architecture
- **Database Layer**: SQLite database with users and products tables
- **Business Logic Layer**: Flask routes and application logic
- **View Layer**: HTML templates with Jinja2

### ✅ Multi-Role Users
- **Admin Role**: username=`admin`, password=`admin`
- **User Role**: username=`user`, password=`user`
- Different privileges (though not properly enforced - that's a vulnerability!)

## 🐛 Intentional Vulnerabilities (10 Total)

### 1. **Hardcoded Secret Key**
- **Location**: `app.py` line 6
- **Severity**: HIGH
- **Impact**: Session hijacking, cookie forgery

### 2. **SQL Injection**
- **Location**: Login route in `app.py`
- **Severity**: CRITICAL
- **Test**: Try username `admin' OR '1'='1` with any password
- **Impact**: Authentication bypass, database breach

### 3. **Weak Password Hashing (MD5)**
- **Location**: Throughout `app.py`
- **Severity**: HIGH
- **Impact**: Passwords easily cracked using rainbow tables

### 4. **Cross-Site Scripting (XSS)**
- **Location**: `dashboard.html` template
- **Severity**: HIGH
- **Test**: Add product with name `<script>alert('XSS')</script>`
- **Impact**: Session theft, malicious code execution

### 5. **Insecure Direct Object Reference (IDOR)**
- **Location**: Edit/Delete product routes
- **Severity**: HIGH
- **Test**: Edit `/products/edit/1` then try `/products/edit/2`
- **Impact**: Unauthorized access to other users' data

### 6. **Missing CSRF Protection**
- **Location**: All forms
- **Severity**: MEDIUM
- **Impact**: Cross-site request forgery attacks

### 7. **Missing Role-Based Access Control**
- **Location**: Add/Edit/Delete product routes
- **Severity**: MEDIUM
- **Impact**: Regular users can perform admin actions

### 8. **Debug Mode Enabled**
- **Location**: `app.py` final line
- **Severity**: CRITICAL
- **Impact**: Information disclosure, potential RCE

### 9. **No Input Validation**
- **Location**: All form handlers
- **Severity**: MEDIUM
- **Impact**: Data corruption, various injection attacks

### 10. **Network Exposure (0.0.0.0)**
- **Location**: `app.py` run configuration
- **Severity**: MEDIUM
- **Impact**: Application accessible from external networks

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Install Dependencies**
```powershell
pip install -r requirements.txt
```

2. **Run the Application**
```powershell
python app.py
```

3. **Access the Application**
- Open browser and go to: `http://localhost:5000`
- Login with default credentials:
  - Admin: `admin` / `admin`
  - User: `user` / `user`

## 🧪 Testing Vulnerabilities

### SQL Injection Test
1. Go to login page
2. Username: `admin' OR '1'='1`
3. Password: anything
4. You'll bypass authentication!

### XSS Test
1. Login as any user
2. Add a new product
3. Name: `<script>alert('XSS')</script>`
4. View dashboard - script executes!

### IDOR Test
1. Login as user
2. Create a product
3. Note the product ID in edit URL
4. Change ID to access other products

## 📊 Vulnerability Detection Console

The application includes a built-in vulnerability detection system:
- Navigate to **"View Vulnerabilities"** in the menu
- See real-time detected attacks
- View comprehensive list of all vulnerabilities
- Each vulnerability includes:
  - Description
  - Location in code
  - Impact assessment
  - Suggested fix

## 🔧 Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, Jinja2 templates
- **Password Hashing**: MD5 (intentionally weak)

## 📝 Project Structure

```
Mahesh/
│
├── app.py                      # Main Flask application (vulnerable)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── vulnerable_app.db          # SQLite database (auto-generated)
│
└── templates/
    ├── base.html              # Base template
    ├── login.html             # Login page
    ├── dashboard.html         # Main dashboard
    ├── add_product.html       # Add product form
    ├── edit_product.html      # Edit product form
    └── vulnerabilities.html   # Vulnerability console
```

## 🎯 Learning Objectives

This project helps you:
1. Identify common web security vulnerabilities
2. Understand the impact of security flaws
3. Learn secure coding practices
4. Practice vulnerability remediation
5. Document security improvements

## 🔒 How to Make This Secure (Future Work)

### Priority Fixes:
1. **Use parameterized SQL queries** (prevents SQL injection)
2. **Implement bcrypt for password hashing** (secure password storage)
3. **Add CSRF tokens** using Flask-WTF
4. **Implement proper authorization checks** (role-based access control)
5. **Remove `| safe` filter** from templates (prevents XSS)
6. **Use environment variables** for secret keys
7. **Disable debug mode** in production
8. **Add input validation** using WTForms
9. **Implement session timeout**
10. **Add security headers** (CSP, X-Frame-Options, etc.)

## 📚 References for Secure Development

- OWASP Top 10: https://owasp.org/www-project-top-ten/
- Flask Security Best Practices: https://flask.palletsprojects.com/en/latest/security/
- CWE (Common Weakness Enumeration): https://cwe.mitre.org/

## 👨‍🎓 Academic Use

This project fulfills the requirements for a secure web application assignment by:
- Starting with an intentionally vulnerable base
- Demonstrating understanding of security concepts
- Providing clear documentation of vulnerabilities
- Allowing for future security improvements
- Including rationale for design decisions

## 📄 License

This is an educational project. Use for learning purposes only.

---

**Remember**: Security is not a feature, it's a foundation. Never deploy vulnerable code to production!
