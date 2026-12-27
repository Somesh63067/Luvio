import html
import re
from datetime import date

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ALLOWED_GENDERS = {"woman", "man", "non_binary", "other"}
ALLOWED_GOALS = {"friendship", "serious_relationship", "casual_dating", "long_term_relationship"}
ALLOWED_VISIBILITY = {"public", "matches_only", "hidden"}


def sanitize_text(value: str | None, max_len: int = 1000) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    # Strip control characters except newlines/tabs
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Escape raw HTML angle brackets to neutralize XSS if ever rendered unsafely
    text = html.escape(text, quote=False)
    return text[:max_len]


def is_valid_email(email: str | None) -> bool:
    return bool(email and EMAIL_RE.match(email.strip()))


def validate_password(password: str | None) -> str | None:
    if not password or len(password) < 8:
        return "Password must be at least 8 characters long."
    if len(password) > 128:
        return "Password is too long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must include at least one letter and one number."
    return None


def parse_and_validate_dob(raw_dob: str | None) -> tuple[date | None, str | None]:
    if not raw_dob:
        return None, "Date of birth is required."
    try:
        dob = date.fromisoformat(str(raw_dob)[:10])
    except ValueError:
        return None, "Date of birth must be in YYYY-MM-DD format."
    today = date.today()
    if dob > today:
        return None, "Date of birth cannot be in the future."
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    if age < 18:
        return None, "You must be at least 18 years old to join Luvio."
    if age > 110:
        return None, "Please enter a valid date of birth."
    return dob, None
