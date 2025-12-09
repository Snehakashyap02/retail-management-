"""Dashboard routes."""
from flask import Blueprint
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.controllers.dashboard_controller import dashboard

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route("/dashboard")
def dashboard_route():
    return dashboard()

