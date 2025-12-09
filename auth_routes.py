"""Authentication routes."""
from flask import Blueprint, redirect, session
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.controllers.auth_controller import login, signup, logout

auth_bp = Blueprint('auth', __name__)


@auth_bp.route("/")
def index():
    """Root route - redirects to dashboard if logged in, otherwise to login."""
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")


@auth_bp.route("/login", methods=["GET", "POST"])
def login_route():
    return login()


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup_route():
    return signup()


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout_route():
    return logout()

