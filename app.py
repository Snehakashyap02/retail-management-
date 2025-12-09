try:
    from flask import Flask, render_template, request, redirect, session, jsonify  # pyright: ignore[reportMissingImports]
    from flask_cors import CORS  # type: ignore[import-untyped]
except ImportError as e:
    print(f"Error: Required Flask packages not installed. Please run: pip install flask flask-cors")
    print(f"Details: {e}")
    exit(1)

import sqlite3
import os
from datetime import datetime

try:
    import pandas as pd  # type: ignore
except ImportError as e:
    print(f"Error: Pandas is not installed. Please run: pip install pandas")
    print(f"Details: {e}")
    exit(1)

app = Flask(__name__)
app.secret_key = "retail_secret_2025"
CORS(app)  # Enable CORS for API endpoints

# =========================
# Database (users only)
# =========================
def init_db():
    """Initialize users database table."""
    db_path = "retail.db"
    
    # Check if database file exists and is valid
    if os.path.exists(db_path):
        try:
            # Try to connect and verify it's a valid database
            conn = sqlite3.connect(db_path)
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table'")
            conn.close()
        except sqlite3.DatabaseError:
            # Database is corrupted, remove it
            print(f"Warning: Corrupted database file detected. Removing {db_path}...")
            try:
                os.remove(db_path)
            except Exception as e:
                print(f"Error removing corrupted database: {e}")
    
    # Create fresh database
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
        """)
        conn.commit()
        conn.close()
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise


init_db()

# =========================
# Sales Database Table
# =========================
def init_sales_db():
    """Initialize sales table in database for caching."""
    db_path = "retail.db"
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT,
                customer_name TEXT,
                phone_number TEXT,
                gender TEXT,
                age INTEGER,
                customer_region TEXT,
                customer_type TEXT,
                product_id TEXT,
                product_name TEXT,
                brand TEXT,
                product_category TEXT,
                tags TEXT,
                quantity INTEGER,
                price_per_unit REAL,
                discount_percentage REAL,
                total_amount REAL,
                final_amount REAL,
                date TEXT,
                payment_method TEXT,
                order_status TEXT,
                delivery_type TEXT,
                store_id TEXT,
                store_location TEXT,
                salesperson_id TEXT,
                employee_name TEXT
            )
        """)
        # Create indexes for better performance
        c.execute("CREATE INDEX IF NOT EXISTS idx_customer_name ON sales(customer_name)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_phone_number ON sales(phone_number)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_date ON sales(date)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_region ON sales(customer_region)")
        conn.commit()
        conn.close()
        print("Sales table initialized successfully!")
    except sqlite3.DatabaseError as e:
        print(f"Database error: {e}")
        # Try to recreate database
        if os.path.exists(db_path):
            os.remove(db_path)
        init_db()
        init_sales_db()
    except Exception as e:
        print(f"Error initializing sales table: {e}")

init_sales_db()

# =========================
# Dataset loading
# =========================
DATA_PATHS = [
    r"c:\Users\sneha\Downloads\truestate_assignment_dataset.csv",  # Primary dataset
    "full_retail_dataset.csv",
    "truestate_assignment_dataset.csv"
]

df_sales = None


def load_dataset():
    """Load dataset from CSV files."""
    global df_sales
    for path in DATA_PATHS:
        if os.path.exists(path):
            try:
                print(f"Loading dataset from: {path}")
                # For large files, read in chunks if needed
                try:
                    df = pd.read_csv(path, low_memory=False)
                except MemoryError:
                    print("File too large, reading in chunks...")
                    chunks = []
                    chunk_size = 100000
                    for chunk in pd.read_csv(path, chunksize=chunk_size, low_memory=False):
                        chunks.append(chunk)
                    df = pd.concat(chunks, ignore_index=True)
                
                print(f"Raw dataset shape: {df.shape}")
                print(f"Columns found: {list(df.columns)[:10]}...")  # Show first 10 columns
                
                df_sales = normalize_dataset(df)
                print(f"Dataset loaded successfully! Rows: {len(df_sales)}, Columns: {len(df_sales.columns)}")
                return
            except Exception as e:
                print(f"Error loading {path}: {e}")
                import traceback
                traceback.print_exc()
                continue
    if df_sales is None:
        print("Warning: No dataset file found. Using empty DataFrame.")
        df_sales = pd.DataFrame()


def normalize_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to a consistent schema and ensure required fields exist."""
    # Comprehensive column mapping - handles various naming conventions
    col_map = {
        # Customer fields - multiple possible names
        "Customer ID": "customer_id",
        "customer_id": "customer_id",
        "CustomerID": "customer_id",
        "Customer Name": "customer_name",
        "customer_name": "customer_name",
        "CustomerName": "customer_name",
        "Phone Number": "phone_number",
        "phone_number": "phone_number",
        "PhoneNumber": "phone_number",
        "Phone": "phone_number",
        "Gender": "gender",
        "gender": "gender",
        "Age": "age",
        "age": "age",
        "Customer Region": "customer_region",
        "customer_region": "customer_region",
        "CustomerRegion": "customer_region",
        "Region": "customer_region",
        "Customer Type": "customer_type",
        "customer_type": "customer_type",
        "CustomerType": "customer_type",
        # Product fields
        "Product ID": "product_id",
        "product_id": "product_id",
        "ProductID": "product_id",
        "Product Name": "product_name",
        "product_name": "product_name",
        "ProductName": "product_name",
        "Brand": "brand",
        "brand": "brand",
        "Product Category": "product_category",
        "product_category": "product_category",
        "ProductCategory": "product_category",
        "Category": "product_category",
        "Tags": "tags",
        "tags": "tags",
        "Tag": "tags",
        # Sales fields
        "Quantity": "quantity",
        "quantity": "quantity",
        "Qty": "quantity",
        "Price per Unit": "price_per_unit",
        "price_per_unit": "price_per_unit",
        "PricePerUnit": "price_per_unit",
        "Price": "price_per_unit",
        "Unit Price": "price_per_unit",
        "Discount Percentage": "discount_percentage",
        "discount_percentage": "discount_percentage",
        "DiscountPercentage": "discount_percentage",
        "Discount": "discount_percentage",
        "Total Amount": "total_amount",
        "total_amount": "total_amount",
        "TotalAmount": "total_amount",
        "Total": "total_amount",
        "Final Amount": "final_amount",
        "final_amount": "final_amount",
        "FinalAmount": "final_amount",
        "Final": "final_amount",
        # Operational fields
        "Date": "date",
        "date": "date",
        "Order Date": "date",
        "order_date": "date",
        "Payment Method": "payment_method",
        "payment_method": "payment_method",
        "PaymentMethod": "payment_method",
        "Payment": "payment_method",
        "Order Status": "order_status",
        "order_status": "order_status",
        "OrderStatus": "order_status",
        "Status": "order_status",
        "Delivery Type": "delivery_type",
        "delivery_type": "delivery_type",
        "DeliveryType": "delivery_type",
        "Delivery": "delivery_type",
        "Store ID": "store_id",
        "store_id": "store_id",
        "StoreID": "store_id",
        "Store Location": "store_location",
        "store_location": "store_location",
        "StoreLocation": "store_location",
        "Location": "store_location",
        "Salesperson ID": "salesperson_id",
        "salesperson_id": "salesperson_id",
        "SalespersonID": "salesperson_id",
        "Employee ID": "salesperson_id",
        "Employee Name": "employee_name",
        "employee_name": "employee_name",
        "EmployeeName": "employee_name",
        "Employee": "employee_name",
    }

    # Print original columns for debugging
    print(f"Original columns ({len(df.columns)}): {list(df.columns)}")

    # Apply renames for columns that exist (case-insensitive matching)
    available_map = {}
    df_columns_lower = {col.lower(): col for col in df.columns}
    
    for old_name, new_name in col_map.items():
        old_lower = old_name.lower()
        if old_lower in df_columns_lower:
            original_col = df_columns_lower[old_lower]
            available_map[original_col] = new_name
    
    df = df.rename(columns=available_map)
    print(f"Mapped columns: {available_map}")

    # Ensure required columns are present
    required_cols = [
        "customer_id", "customer_name", "phone_number", "gender", "age",
        "customer_region", "customer_type", "product_id", "product_name",
        "brand", "product_category", "tags", "quantity", "price_per_unit",
        "discount_percentage", "total_amount", "final_amount", "date",
        "payment_method", "order_status", "delivery_type", "store_id",
        "store_location", "salesperson_id", "employee_name"
    ]
    
    for required in required_cols:
        if required not in df.columns:
            df[required] = None

    # Parse dates
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    # Clean tags to be string
    if "tags" in df.columns:
        df["tags"] = df["tags"].fillna("").astype(str)

    # Clean numeric columns
    numeric_cols = ["quantity", "price_per_unit", "discount_percentage", "total_amount", "final_amount", "age"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    print(f"Final normalized columns: {list(df.columns)}")
    return df


load_dataset()


# =========================
# Auth routes
# =========================
@app.route("/")
def index():
    """Root route - redirects to dashboard if logged in, otherwise to login."""
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("retail.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = user[1]
            return redirect("/dashboard")
        return render_template("login.html", error="Invalid Email or Password")

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("retail.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                      (name, email, password))
            conn.commit()
        except sqlite3.IntegrityError:
            return render_template("signup.html", error="Email already exists!")

        conn.close()
        return redirect("/login")

    return render_template("signup.html")


@app.route("/dashboard")
def dashboard():
    """Dashboard page - requires authentication."""
    if "user" not in session:
        return redirect("/login")
    
    # Verify dataset is loaded
    if df_sales is None or df_sales.empty:
        print("Warning: Dataset is empty. Attempting to reload...")
        load_dataset()
    
    return render_template("dashboard.html", user=session["user"])


@app.route("/logout", methods=["GET", "POST"])
def logout():
    """Logout user by clearing session and showing logout page."""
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
        session.clear()  # Clear session even if there's an error
    
    # Render logout page instead of immediate redirect
    return render_template("logout.html", name=user_name)


# =========================
# Sales APIs (dataset-driven)
# =========================
def filter_dataframe(df: pd.DataFrame, args):
    filtered = df.copy()

    search = args.get("search", "").strip().lower()
    if search:
        try:
            mask_name = filtered["customer_name"].fillna("").astype(str).str.lower().str.contains(search, na=False)
            mask_phone = filtered["phone_number"].fillna("").astype(str).str.contains(search, na=False)
            filtered = filtered[mask_name | mask_phone]
        except Exception as e:
            print(f"Search error: {e}")
            # Continue without search filter if there's an error

    # Multi-select filters
    for field, param in [
        ("customer_region", "region"),
        ("gender", "gender"),
        ("product_category", "category"),
        ("payment_method", "payment_method"),
    ]:
        values = args.getlist(param)
        if values and field in filtered.columns:
            try:
                filtered = filtered[filtered[field].isin(values)]
            except Exception as e:
                print(f"Filter error for {field}: {e}")
                # Continue without this filter if there's an error

    # Tags (OR across selected tags)
    tags = args.getlist("tags")
    if tags:
        try:
            tag_mask = False
            for t in tags:
                tag_mask |= filtered["tags"].fillna("").astype(str).str.contains(t, case=False, na=False)
            filtered = filtered[tag_mask]
        except Exception as e:
            print(f"Tag filter error: {e}")
            # Continue without tag filter if there's an error

    # Age range
    if "age" in filtered.columns:
        age_min = args.get("age_min", type=int)
        age_max = args.get("age_max", type=int)
        if age_min is not None:
            filtered = filtered[filtered["age"] >= age_min]
        if age_max is not None:
            filtered = filtered[filtered["age"] <= age_max]

    # Date range
    if "date" in filtered.columns:
        date_from = args.get("date_from")
        date_to = args.get("date_to")
        if date_from:
            try:
                df_from = pd.to_datetime(date_from)
                filtered = filtered[filtered["date"] >= df_from]
            except (ValueError, TypeError):
                pass
        if date_to:
            try:
                df_to = pd.to_datetime(date_to)
                filtered = filtered[filtered["date"] <= df_to]
            except (ValueError, TypeError):
                pass

    return filtered


@app.route("/api/sales", methods=["GET"])
def api_sales():
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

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
    sort_fields = {
        "date": "date",
        "quantity": "quantity",
        "customer_name": "customer_name"
    }
    try:
        if sort_by in sort_fields and sort_fields[sort_by] in filtered.columns:
            filtered = filtered.sort_values(by=sort_fields[sort_by], ascending=(sort_order == "asc"), na_position='last')
        elif "date" in filtered.columns:
            filtered = filtered.sort_values(by="date", ascending=False, na_position='last')
    except Exception as e:
        print(f"Sorting error: {e}")
        # Continue without sorting if there's an error

    # Pagination
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = max(1, min(int(request.args.get("per_page", 10)), 100))  # Limit to 100 per page
        total = len(filtered)
        total_pages = (total + per_page - 1) // per_page if per_page else 1
        start = (page - 1) * per_page
        end = min(start + per_page, total)
        page_df = filtered.iloc[start:end]

        # Convert to dict, handling NaN values properly
        data = []
        for _, row in page_df.iterrows():
            record = {}
            for col in page_df.columns:
                val = row[col]
                if pd.isna(val):
                    record[col] = None
                elif isinstance(val, pd.Timestamp):
                    record[col] = val.strftime("%Y-%m-%d")
                else:
                    record[col] = val
            data.append(record)
    except Exception as e:
        print(f"Pagination error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Error paginating data: {str(e)}"}), 500

    return jsonify({
        "success": True,
        "data": data,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    })


@app.route("/api/filter-options", methods=["GET"])
def api_filter_options():
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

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


# Add route to reload dataset
@app.route("/api/reload-dataset", methods=["POST"])
def reload_dataset():
    """Reload dataset from CSV files."""
    if "user" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    try:
        load_dataset()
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


if __name__ == "__main__":
    print("=" * 50)
    print("Retail Management System Starting...")
    print("=" * 50)
    print(f"Dataset status: {'Loaded' if df_sales is not None and not df_sales.empty else 'Not loaded'}")
    if df_sales is not None and not df_sales.empty:
        print(f"Total rows in dataset: {len(df_sales)}")
    print("=" * 50)
    app.run(debug=True)
