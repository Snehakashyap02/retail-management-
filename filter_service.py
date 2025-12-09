"""Data filtering service."""
import pandas as pd


def filter_dataframe(df: pd.DataFrame, args):
    """Filter dataframe based on query parameters."""
    filtered = df.copy()

    # Search
    search = args.get("search", "").strip().lower()
    if search:
        try:
            mask_name = filtered["customer_name"].fillna("").astype(str).str.lower().str.contains(search, na=False)
            mask_phone = filtered["phone_number"].fillna("").astype(str).str.contains(search, na=False)
            filtered = filtered[mask_name | mask_phone]
        except Exception as e:
            print(f"Search error: {e}")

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


def sort_dataframe(df: pd.DataFrame, sort_by: str, sort_order: str):
    """Sort dataframe."""
    sort_fields = {
        "date": "date",
        "quantity": "quantity",
        "customer_name": "customer_name"
    }
    try:
        if sort_by in sort_fields and sort_fields[sort_by] in df.columns:
            df = df.sort_values(by=sort_fields[sort_by], ascending=(sort_order == "asc"), na_position='last')
        elif "date" in df.columns:
            df = df.sort_values(by="date", ascending=False, na_position='last')
    except Exception as e:
        print(f"Sorting error: {e}")
    return df


def paginate_dataframe(df: pd.DataFrame, page: int, per_page: int):
    """Paginate dataframe."""
    total = len(df)
    total_pages = (total + per_page - 1) // per_page if per_page else 1
    start = (page - 1) * per_page
    end = min(start + per_page, total)
    page_df = df.iloc[start:end]
    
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
    
    return {
        "data": data,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    }

