"""Database models and initialization."""
import sqlite3
import os


def init_db():
    """Initialize users database table."""
    # Database in project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
    db_path = os.path.join(project_root, "retail.db")
    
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


def init_sales_db():
    """Initialize sales table in database for caching."""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
    db_path = os.path.join(project_root, "retail.db")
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


def get_db_connection():
    """Get database connection."""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
    db_path = os.path.join(project_root, "retail.db")
    return sqlite3.connect(db_path)

