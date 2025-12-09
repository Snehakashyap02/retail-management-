"""Dataset loading and management service."""
import os
import pandas as pd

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
    col_map = {
        # Customer fields
        "Customer ID": "customer_id", "customer_id": "customer_id", "CustomerID": "customer_id",
        "Customer Name": "customer_name", "customer_name": "customer_name", "CustomerName": "customer_name",
        "Phone Number": "phone_number", "phone_number": "phone_number", "PhoneNumber": "phone_number", "Phone": "phone_number",
        "Gender": "gender", "gender": "gender",
        "Age": "age", "age": "age",
        "Customer Region": "customer_region", "customer_region": "customer_region", "CustomerRegion": "customer_region", "Region": "customer_region",
        "Customer Type": "customer_type", "customer_type": "customer_type", "CustomerType": "customer_type",
        # Product fields
        "Product ID": "product_id", "product_id": "product_id", "ProductID": "product_id",
        "Product Name": "product_name", "product_name": "product_name", "ProductName": "product_name",
        "Brand": "brand", "brand": "brand",
        "Product Category": "product_category", "product_category": "product_category", "ProductCategory": "product_category", "Category": "product_category",
        "Tags": "tags", "tags": "tags", "Tag": "tags",
        # Sales fields
        "Quantity": "quantity", "quantity": "quantity", "Qty": "quantity",
        "Price per Unit": "price_per_unit", "price_per_unit": "price_per_unit", "PricePerUnit": "price_per_unit", "Price": "price_per_unit", "Unit Price": "price_per_unit",
        "Discount Percentage": "discount_percentage", "discount_percentage": "discount_percentage", "DiscountPercentage": "discount_percentage", "Discount": "discount_percentage",
        "Total Amount": "total_amount", "total_amount": "total_amount", "TotalAmount": "total_amount", "Total": "total_amount",
        "Final Amount": "final_amount", "final_amount": "final_amount", "FinalAmount": "final_amount", "Final": "final_amount",
        # Operational fields
        "Date": "date", "date": "date", "Order Date": "date", "order_date": "date",
        "Payment Method": "payment_method", "payment_method": "payment_method", "PaymentMethod": "payment_method", "Payment": "payment_method",
        "Order Status": "order_status", "order_status": "order_status", "OrderStatus": "order_status", "Status": "order_status",
        "Delivery Type": "delivery_type", "delivery_type": "delivery_type", "DeliveryType": "delivery_type", "Delivery": "delivery_type",
        "Store ID": "store_id", "store_id": "store_id", "StoreID": "store_id",
        "Store Location": "store_location", "store_location": "store_location", "StoreLocation": "store_location", "Location": "store_location",
        "Salesperson ID": "salesperson_id", "salesperson_id": "salesperson_id", "SalespersonID": "salesperson_id", "Employee ID": "salesperson_id",
        "Employee Name": "employee_name", "employee_name": "employee_name", "EmployeeName": "employee_name", "Employee": "employee_name",
    }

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


def get_dataset():
    """Get the loaded dataset."""
    global df_sales
    return df_sales


def reload_dataset():
    """Reload dataset from CSV files."""
    global df_sales
    load_dataset()
    return df_sales

