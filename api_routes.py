"""API routes."""
from flask import Blueprint
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.controllers.sales_controller import get_sales, get_filter_options, reload_dataset_endpoint

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route("/sales", methods=["GET"])
def sales_route():
    return get_sales()


@api_bp.route("/filter-options", methods=["GET"])
def filter_options_route():
    return get_filter_options()


@api_bp.route("/reload-dataset", methods=["POST"])
def reload_dataset_route():
    return reload_dataset_endpoint()

