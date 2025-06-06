from decimal import Decimal

from datetime import datetime

def convert_to_serializable(value):
    if isinstance(value, Decimal):
        return float(value)
    elif isinstance(value, datetime):
        return value.isoformat()
    return value