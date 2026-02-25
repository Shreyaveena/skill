# 🔄 Skill Exchange System
### A Beginner-Friendly Full-Stack Project | Flask + MySQL + HTML/CSS

---

## 📁 Folder Structure

```
skill_exchange/
│
├── app.py                  ← Flask backend (all your routes & logic)
├── schema.sql              ← SQL to create the database and tables
├── requirements.txt        ← Python packages needed
│
├── templates/              ← HTML files (Flask finds these automatically)
│   ├── base.html           ← Master layout (nav bar, flash messages)
│   ├── home.html           ← Landing page
│   ├── register.html       ← User registration form
│   ├── login.html          ← Login form
│   ├── dashboard.html      ← User's personal dashboard
│   ├── add_skill.html      ← Add a skill form
│   ├── browse.html         ← Browse all users
│   ├── send_request.html   ← Send exchange request
│   ├── review.html         ← Leave a review
│   └── profile.html        ← View a user's profile & reviews
│
└── static/
    └── style.css           ← All CSS styles
```

---

## 🔗 How Everything Connects (Big Picture)

```
[Browser / HTML Form]
       ↓  (HTTP POST/GET request)
[Flask app.py]  ←→  [MySQL Database]
       ↓  (render_template)
[HTML Page shown in Browser]
```

**Step-by-step flow example (Login):**
1. User fills the login form in `login.html` and clicks Submit
2. Browser sends a POST request to `http://localhost:5000/login`
3. Flask's `@app.route("/login")` function runs
4. Flask runs a SQL query on MySQL: `SELECT * FROM Users WHERE email=...`
5. MySQL returns the matching user row
6. Flask saves the user in `session` and calls `render_template("dashboard.html")`
7. Browser displays the dashboard page

---

## 🚀 Step-by-Step Setup Instructions

### Step 1: Install Python
Make sure Python 3.8+ is installed.
```
python --version
```

### Step 2: Install MySQL
- Download from: https://dev.mysql.com/downloads/mysql/
- During setup, set a root password (remember it!)
- Or use XAMPP (easier for beginners): https://www.apachefriends.org/

### Step 3: Set Up the Database
Open your MySQL client (MySQL Workbench, phpMyAdmin, or terminal) and run:

```bash
# Option A: Terminal
mysql -u root -p < schema.sql

# Option B: MySQL Workbench or phpMyAdmin
# Just open schema.sql and click "Run" or "Execute"
```

### Step 4: Update Database Password in app.py
Open `app.py`, find the `get_db()` function, and update your MySQL password:

```python
def get_db():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD_HERE",  ← Change this!
        database="skill_exchange_db"
    )
```

### Step 5: Install Python Packages
In your terminal, navigate to the project folder and run:

```bash
pip install -r requirements.txt
```

This installs:
- `flask` — the web framework
- `mysql-connector-python` — connects Python to MySQL

### Step 6: Run the Project!
```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 7: Open in Browser
Go to: **http://localhost:5000**

---

## 🧪 Testing the Full Flow

1. **Register** two different accounts (open incognito for the second)
2. **Add skills** to each account (e.g., User A adds "Python", User B adds "Guitar")
3. **Browse users** and send an exchange request from User A to User B
4. **Login as User B**, go to Dashboard, and Accept the request
5. **Login as User A**, go to Dashboard, click "Leave Review" on the accepted request
6. **View Profile** of User B to see the review appear

---

## 🗄️ Database Tables Explained

| Table | What it stores |
|---|---|
| `Users` | Registered accounts (name, email, hashed password) |
| `Skills` | Master list of all skills (Python, Guitar, etc.) |
| `User_Skills` | Who knows what skill (many-to-many link) |
| `Skill_Requests` | Exchange requests between users (Pending/Accepted/Rejected) |
| `Reviews` | Ratings and comments after accepted exchanges |

---

## ❓ Common Issues

**"Can't connect to MySQL"**
→ Make sure MySQL service is running, and double-check your password in `app.py`

**"Module not found: flask"**
→ Run `pip install -r requirements.txt` again

**Page shows error after login**
→ Make sure you ran `schema.sql` to create all tables first

**"Access denied for user root"**
→ Some MySQL installations require a specific user. Create one:
```sql
CREATE USER 'skilluser'@'localhost' IDENTIFIED BY 'password123';
GRANT ALL PRIVILEGES ON skill_exchange_db.* TO 'skilluser'@'localhost';
```
Then update `app.py` with `user="skilluser"` and `password="password123"`

---

## 🎓 Key Concepts You've Learned

- **Flask Routes** — `@app.route()` maps URLs to Python functions
- **Jinja2 Templates** — `{{ variable }}` and `{% if %}` in HTML files
- **MySQL Queries** — SELECT, INSERT, UPDATE with Python
- **Sessions** — keeping users logged in across pages
- **Password Hashing** — never store plain-text passwords
- **Foreign Keys** — linking tables together safely
- **Many-to-Many** — Users ↔ Skills via User_Skills table
