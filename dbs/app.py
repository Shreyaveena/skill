# ============================================================
# app.py - The Flask Backend (Brain of the Application)
#
# HOW EVERYTHING CONNECTS:
# 1. Browser (HTML form) → sends data to Flask via HTTP request
# 2. Flask (this file) → processes data, talks to MySQL
# 3. MySQL → stores/retrieves data, sends back to Flask
# 4. Flask → sends HTML page back to browser
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector   # Connects Python to MySQL
import hashlib           # Used to hash (scramble) passwords securely

# Create the Flask app
app = Flask(__name__)

# Secret key needed for sessions (keeps users logged in)
# In a real project, use a long random string!
app.secret_key = "skill_exchange_secret_key_123"

# ============================================================
# DATABASE CONNECTION
# This function creates a new connection to MySQL every time
# we need to talk to the database
# ============================================================
def get_db():
    """Returns a connection to the MySQL database."""
    connection = mysql.connector.connect(
        host="localhost",       # Where MySQL is running
        user="root",            # Your MySQL username
        password="",            # Your MySQL password (change this!)
        database="skill_exchange_db"  # The database we created
    )
    return connection

def hash_password(password):
    """Converts a plain password into a secure hash string."""
    return hashlib.sha256(password.encode()).hexdigest()

# ============================================================
# ROUTE: Home Page
# When user visits http://localhost:5000/ → show home page
# ============================================================
@app.route("/")
def home():
    return render_template("home.html")

# ============================================================
# ROUTE: Register
# GET  → show the registration form
# POST → process the form data and save to database
# ============================================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # Grab data from the HTML form
        name = request.form["name"]
        email = request.form["email"]
        password = hash_password(request.form["password"])  # Hash before saving!

        db = get_db()
        cursor = db.cursor()
        try:
            # Insert the new user into the Users table
            cursor.execute(
                "INSERT INTO Users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, password)
            )
            db.commit()  # Save changes to database
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            # This happens if the email already exists (UNIQUE constraint)
            flash("Email already registered. Try a different one.", "error")
        finally:
            cursor.close()
            db.close()

    # GET request: just show the form
    return render_template("register.html")

# ============================================================
# ROUTE: Login
# ============================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = hash_password(request.form["password"])

        db = get_db()
        cursor = db.cursor(dictionary=True)  # dictionary=True → results as {column: value}
        cursor.execute(
            "SELECT * FROM Users WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cursor.fetchone()  # Get one matching row
        cursor.close()
        db.close()

        if user:
            # Save user info in session (like a browser cookie)
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Incorrect email or password.", "error")

    return render_template("login.html")

# ============================================================
# ROUTE: Logout
# ============================================================
@app.route("/logout")
def logout():
    session.clear()  # Remove all session data
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

# ============================================================
# ROUTE: Dashboard
# Shows the logged-in user's profile and skills
# ============================================================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:  # Not logged in? Redirect to login
        return redirect(url_for("login"))

    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Get this user's skills (JOIN connects User_Skills with Skills table)
    cursor.execute("""
        SELECT s.skill_name, s.category, us.proficiency, us.user_skill_id
        FROM User_Skills us
        JOIN Skills s ON us.skill_id = s.skill_id
        WHERE us.user_id = %s
    """, (user_id,))
    my_skills = cursor.fetchall()

    # Get pending requests received by this user
    cursor.execute("""
        SELECT sr.request_id, u.name AS sender_name,
               s1.skill_name AS offered_skill, s2.skill_name AS requested_skill,
               sr.status, sr.created_at
        FROM Skill_Requests sr
        JOIN Users u ON sr.sender_id = u.user_id
        JOIN Skills s1 ON sr.offered_skill_id = s1.skill_id
        JOIN Skills s2 ON sr.requested_skill_id = s2.skill_id
        WHERE sr.receiver_id = %s AND sr.status = 'Pending'
    """, (user_id,))
    incoming_requests = cursor.fetchall()

    # Get requests this user sent
    cursor.execute("""
        SELECT sr.request_id, u.name AS receiver_name,
               s1.skill_name AS offered_skill, s2.skill_name AS requested_skill,
               sr.status, sr.created_at
        FROM Skill_Requests sr
        JOIN Users u ON sr.receiver_id = u.user_id
        JOIN Skills s1 ON sr.offered_skill_id = s1.skill_id
        JOIN Skills s2 ON sr.requested_skill_id = s2.skill_id
        WHERE sr.sender_id = %s
    """, (user_id,))
    sent_requests = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("dashboard.html",
                           my_skills=my_skills,
                           incoming_requests=incoming_requests,
                           sent_requests=sent_requests)

# ============================================================
# ROUTE: Add Skill
# Lets user add a skill they know to their profile
# ============================================================
@app.route("/add_skill", methods=["GET", "POST"])
def add_skill():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        skill_name = request.form["skill_name"].strip()
        category = request.form["category"].strip()
        proficiency = request.form["proficiency"]
        user_id = session["user_id"]

        # Check if the skill exists, or create it
        cursor.execute("SELECT skill_id FROM Skills WHERE skill_name = %s", (skill_name,))
        skill = cursor.fetchone()

        if not skill:
            # Skill doesn't exist yet, create it
            cursor.execute(
                "INSERT INTO Skills (skill_name, category) VALUES (%s, %s)",
                (skill_name, category)
            )
            db.commit()
            skill_id = cursor.lastrowid  # Get the ID of the newly created skill
        else:
            skill_id = skill["skill_id"]

        # Link the skill to the user
        try:
            cursor.execute(
                "INSERT INTO User_Skills (user_id, skill_id, proficiency) VALUES (%s, %s, %s)",
                (user_id, skill_id, proficiency)
            )
            db.commit()
            flash("Skill added successfully!", "success")
        except mysql.connector.IntegrityError:
            flash("You already have this skill.", "error")

        cursor.close()
        db.close()
        return redirect(url_for("dashboard"))

    # GET: show the form with existing skills for autocomplete
    cursor.execute("SELECT skill_name, category FROM Skills ORDER BY skill_name")
    all_skills = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template("add_skill.html", all_skills=all_skills)

# ============================================================
# ROUTE: Browse Users + Send Exchange Request
# ============================================================
@app.route("/browse")
def browse():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Get all users except the current logged-in user
    cursor.execute("SELECT user_id, name, email FROM Users WHERE user_id != %s", (user_id,))
    users = cursor.fetchall()

    # For each user, get their skills
    for user in users:
        cursor.execute("""
            SELECT s.skill_name, s.category
            FROM User_Skills us
            JOIN Skills s ON us.skill_id = s.skill_id
            WHERE us.user_id = %s
        """, (user["user_id"],))
        user["skills"] = cursor.fetchall()

    cursor.close()
    db.close()
    return render_template("browse.html", users=users)

# ============================================================
# ROUTE: Send Skill Exchange Request
# ============================================================
@app.route("/send_request/<int:receiver_id>", methods=["GET", "POST"])
def send_request(receiver_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    sender_id = session["user_id"]
    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        offered_skill_id = request.form["offered_skill_id"]
        requested_skill_id = request.form["requested_skill_id"]

        cursor.execute("""
            INSERT INTO Skill_Requests (sender_id, receiver_id, offered_skill_id, requested_skill_id)
            VALUES (%s, %s, %s, %s)
        """, (sender_id, receiver_id, offered_skill_id, requested_skill_id))
        db.commit()
        flash("Exchange request sent!", "success")
        cursor.close()
        db.close()
        return redirect(url_for("browse"))

    # GET: Load the form with both users' skills
    cursor.execute("SELECT name FROM Users WHERE user_id = %s", (receiver_id,))
    receiver = cursor.fetchone()

    # My skills (what I can offer)
    cursor.execute("""
        SELECT s.skill_id, s.skill_name FROM User_Skills us
        JOIN Skills s ON us.skill_id = s.skill_id
        WHERE us.user_id = %s
    """, (sender_id,))
    my_skills = cursor.fetchall()

    # Receiver's skills (what I want)
    cursor.execute("""
        SELECT s.skill_id, s.skill_name FROM User_Skills us
        JOIN Skills s ON us.skill_id = s.skill_id
        WHERE us.user_id = %s
    """, (receiver_id,))
    their_skills = cursor.fetchall()

    cursor.close()
    db.close()
    return render_template("send_request.html",
                           receiver=receiver,
                           receiver_id=receiver_id,
                           my_skills=my_skills,
                           their_skills=their_skills)

# ============================================================
# ROUTE: Update Request Status (Accept / Reject)
# ============================================================
@app.route("/update_request/<int:request_id>/<string:status>")
def update_request(request_id, status):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if status not in ["Accepted", "Rejected"]:
        flash("Invalid action.", "error")
        return redirect(url_for("dashboard"))

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE Skill_Requests SET status = %s WHERE request_id = %s AND receiver_id = %s",
        (status, request_id, session["user_id"])
    )
    db.commit()
    cursor.close()
    db.close()

    flash(f"Request {status.lower()}.", "success")
    return redirect(url_for("dashboard"))

# ============================================================
# ROUTE: Leave a Review
# ============================================================
@app.route("/review/<int:request_id>", methods=["GET", "POST"])
def review(request_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    reviewer_id = session["user_id"]
    db = get_db()
    cursor = db.cursor(dictionary=True)

    # Get the request details to figure out who to review
    cursor.execute("""
        SELECT sr.*, u1.name AS sender_name, u2.name AS receiver_name
        FROM Skill_Requests sr
        JOIN Users u1 ON sr.sender_id = u1.user_id
        JOIN Users u2 ON sr.receiver_id = u2.user_id
        WHERE sr.request_id = %s AND sr.status = 'Accepted'
    """, (request_id,))
    exchange = cursor.fetchone()

    if not exchange:
        flash("This exchange doesn't exist or hasn't been accepted.", "error")
        cursor.close()
        db.close()
        return redirect(url_for("dashboard"))

    # Figure out who is being reviewed (the other person)
    if reviewer_id == exchange["sender_id"]:
        reviewed_id = exchange["receiver_id"]
        reviewed_name = exchange["receiver_name"]
    else:
        reviewed_id = exchange["sender_id"]
        reviewed_name = exchange["sender_name"]

    if request.method == "POST":
        rating = int(request.form["rating"])
        comment = request.form.get("comment", "")

        try:
            cursor.execute("""
                INSERT INTO Reviews (request_id, reviewer_id, reviewed_id, rating, comment)
                VALUES (%s, %s, %s, %s, %s)
            """, (request_id, reviewer_id, reviewed_id, rating, comment))
            db.commit()
            flash("Review submitted!", "success")
        except mysql.connector.IntegrityError:
            flash("You already reviewed this exchange.", "error")

        cursor.close()
        db.close()
        return redirect(url_for("dashboard"))

    cursor.close()
    db.close()
    return render_template("review.html", exchange=exchange, reviewed_name=reviewed_name, request_id=request_id)

# ============================================================
# ROUTE: View All Reviews for a User
# ============================================================
@app.route("/profile/<int:user_id>")
def profile(user_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT name, email, created_at FROM Users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()

    cursor.execute("""
        SELECT r.rating, r.comment, r.created_at, u.name AS reviewer_name
        FROM Reviews r
        JOIN Users u ON r.reviewer_id = u.user_id
        WHERE r.reviewed_id = %s
        ORDER BY r.created_at DESC
    """, (user_id,))
    reviews = cursor.fetchall()

    cursor.execute("""
        SELECT s.skill_name, s.category, us.proficiency
        FROM User_Skills us
        JOIN Skills s ON us.skill_id = s.skill_id
        WHERE us.user_id = %s
    """, (user_id,))
    skills = cursor.fetchall()

    # Calculate average rating
    avg_rating = 0
    if reviews:
        avg_rating = round(sum(r["rating"] for r in reviews) / len(reviews), 1)

    cursor.close()
    db.close()
    return render_template("profile.html",
                           user=user,
                           reviews=reviews,
                           skills=skills,
                           avg_rating=avg_rating)

# ============================================================
# Run the app
# debug=True → auto-reloads when you change code (great for learning!)
# ============================================================
if __name__ == "__main__":
    app.run(debug=True)
