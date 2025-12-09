"""Authentication controller."""
from flask import render_template, request, redirect, session
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.models.database import get_db_connection


def login():
    """Handle login."""
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = user[1]
            return redirect("/dashboard")
        return render_template("login.html", error="Invalid Email or Password")

    return render_template("login.html")


def signup():
    """Handle signup."""
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                      (name, email, password))
            conn.commit()
        except Exception:
            return render_template("signup.html", error="Email already exists!")

        conn.close()
        return redirect("/login")

    return render_template("signup.html")


def logout():
    """Handle logout."""
    user_name = None
    try:
        if "user" in session:
            user_name = session.get("user", "User")
            session.clear()
            print(f"User '{user_name}' logged out successfully")
        else:
            print("Logout attempted but no active session found")
    except Exception as e:
        print(f"Error during logout: {e}")
        session.clear()
    
    return render_template("logout.html", name=user_name)

