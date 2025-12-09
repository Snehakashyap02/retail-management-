"""Sales API controller."""
from flask import request, jsonify, session
import sys
import os
# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from backend.src.services.dataset_service import get_dataset, reload_dataset
from backend.src.services.filter_service import filter_dataframe, sort_dataframe, paginate_dataframe


def get_sales():
    """Get sales data with filters, search, sort, and pagination."""
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    df_sales = get_dataset()
    if df_sales is None or df_sales.empty:
        return jsonify({"success": True, "data": [], "pagination": {"page": 1, "per_page": 10, "total": 0, "total_pages": 0, "has_next": False, "has_prev": False}})

    try:
        filtered = filter_dataframe(df_sales, request.args)
    except Exception as e:
        print(f"Error filtering dataframe: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error filtering data: {str(e)}"}), 500

    # Sorting
    sort_by = request.args.get("sort_by", "date")
    sort_order = request.args.get("sort_order", "desc")
    try:
        filtered = sort_dataframe(filtered, sort_by, sort_order)
    except Exception as e:
        print(f"Sorting error: {e}")

    # Pagination
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = max(1, min(int(request.args.get("per_page", 10)), 100))
        result = paginate_dataframe(filtered, page, per_page)
        return jsonify({"success": True, **result})
    except Exception as e:
        print(f"Pagination error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error paginating data: {str(e)}"}), 500


def get_filter_options():
    """Get available filter options from dataset."""
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    df_sales = get_dataset()
    if df_sales is None or df_sales.empty:
        return jsonify({"success": True, "regions": [], "genders": [], "categories": [], "payment_methods": [], "tags": [], "age_range": {"min": 0, "max": 0}, "date_range": {"min": "", "max": ""}})

    def unique_sorted(series):
        return sorted([v for v in series.dropna().unique() if v != ""])

    regions = unique_sorted(df_sales["customer_region"])
    genders = unique_sorted(df_sales["gender"])
    categories = unique_sorted(df_sales["product_category"])
    payment_methods = unique_sorted(df_sales["payment_method"])

    all_tags = set()
    for raw in df_sales["tags"].dropna():
        for tag in str(raw).split(","):
            t = tag.strip()
            if t:
                all_tags.add(t)

    age_min = int(df_sales["age"].min()) if not df_sales["age"].dropna().empty else 0
    age_max = int(df_sales["age"].max()) if not df_sales["age"].dropna().empty else 0

    if not df_sales["date"].dropna().empty:
        date_min = df_sales["date"].min().strftime("%Y-%m-%d")
        date_max = df_sales["date"].max().strftime("%Y-%m-%d")
    else:
        date_min = ""
        date_max = ""

    return jsonify({
        "success": True,
        "regions": regions,
        "genders": genders,
        "categories": categories,
        "payment_methods": payment_methods,
        "tags": sorted(list(all_tags)),
        "age_range": {"min": age_min, "max": age_max},
        "date_range": {"min": date_min, "max": date_max}
    })


def reload_dataset_endpoint():
    """Reload dataset from CSV files."""
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    try:
        df_sales = reload_dataset()
        if df_sales is not None and not df_sales.empty:
            return jsonify({
                "success": True,
                "message": f"Dataset reloaded successfully! {len(df_sales)} rows loaded."
            })
        else:
            return jsonify({
                "success": False,
                "message": "Failed to load dataset. Check if CSV files exist."
            })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error reloading dataset: {str(e)}"
        }), 500

