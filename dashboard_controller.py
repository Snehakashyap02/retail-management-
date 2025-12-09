"""Dashboard controller."""
from flask import render_template, session, redirect
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.services.dataset_service import get_dataset, load_dataset


def dashboard():
    """Handle dashboard."""
    if "user" not in session:
        return redirect("/login")
    
    # Verify dataset is loaded
    df_sales = get_dataset()
    if df_sales is None or df_sales.empty:
        print("Warning: Dataset is empty. Attempting to reload...")
        load_dataset()
    
    return render_template("dashboard.html", user=session["user"])

