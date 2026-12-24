import re
from typing import Any, Dict

def normalize_text(text: str) -> str:
    """Normalize input text for case, punctuation, and extra whitespace."""
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r'[.,!?;:]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def format_currency_in(amount: float) -> str:
    """Format numeric value as Indian Rupees string."""
    try:
        val = int(round(amount))
        return f"₹{val:,}"
    except Exception:
        return f"₹{amount}"

def sanitize_number(val: Any, default: float = 0.0, min_val: float = 0.0, max_val: float = 1e6) -> float:
    """Safely parse number and bound it within range."""
    try:
        num = float(val)
        if num < min_val:
            return min_val
        if num > max_val:
            return max_val
        return num
    except (ValueError, TypeError):
        return default
