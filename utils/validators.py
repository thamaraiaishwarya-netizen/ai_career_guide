import re
from datetime import datetime

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^[0-9+\-\s()]{7,20}$")


def validate_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_password(password: str):
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""


def validate_phone(phone: str) -> bool:
    if not phone:
        return True
    return bool(PHONE_REGEX.match(phone.strip()))


def parse_date(date_str: str):
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(str(date_str).strip(), fmt).date()
        except ValueError:
            continue
    return None


def safe_float(value, default=None, min_val=None, max_val=None):
    if value is None or value == "":
        return default
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    if min_val is not None and num < min_val:
        num = min_val
    if max_val is not None and num > max_val:
        num = max_val
    return num


def safe_int(value, default=None, min_val=None, max_val=None):
    if value is None or value == "":
        return default
    try:
        num = int(float(value))
    except (TypeError, ValueError):
        return default
    if min_val is not None and num < min_val:
        num = min_val
    if max_val is not None and num > max_val:
        num = max_val
    return num


def clean_string(value, max_len=255):
    if value is None:
        return ""
    return str(value).strip()[:max_len]


def sanitize_proficiency(level: str) -> str:
    val = str(level or "beginner").strip().lower()
    if val in ("beginner", "intermediate", "advanced"):
        return val
    return "beginner"
