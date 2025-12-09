"""Main entry point for Flask application."""
try:
    from flask import Flask  # pyright: ignore[reportMissingImports]
    from flask_cors import CORS  # type: ignore[import-untyped]
except ImportError as e:
    print(f"Error: Required Flask packages not installed. Please run: pip install flask flask-cors")
    print(f"Details: {e}")
    exit(1)

import sys
import os

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, project_root)

from backend.src.models.database import init_db, init_sales_db
from backend.src.services.dataset_service import load_dataset
from backend.src.routes.auth_routes import auth_bp
from backend.src.routes.dashboard_routes import dashboard_bp
from backend.src.routes.api_routes import api_bp

# Set template and static folders relative to project root
template_folder = os.path.join(project_root, 'frontend/src/pages')
static_folder = os.path.join(project_root, 'frontend/public')

app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
app.secret_key = "retail_secret_2025"
CORS(app)

# Initialize database
init_db()
init_sales_db()

# Load dataset
load_dataset()

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(api_bp)

if __name__ == "__main__":
    print("=" * 50)
    print("Retail Management System Starting...")
    print("=" * 50)
    from backend.src.services.dataset_service import get_dataset
    df_sales = get_dataset()
    print(f"Dataset status: {'Loaded' if df_sales is not None and not df_sales.empty else 'Not loaded'}")
    if df_sales is not None and not df_sales.empty:
        print(f"Total rows in dataset: {len(df_sales)}")
    print("=" * 50)
    app.run(debug=True)

