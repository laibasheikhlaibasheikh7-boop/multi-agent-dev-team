import re
from typing import Any

WEAK_PASSWORDS = {
    "password",
    "password123",
    "123456",
    "12345678",
    "qwerty",
    "abc123",
    "letmein",
    "admin",
    "welcome",
}


def check_password_strength(password: Any) -> dict[str, Any]:
    if not isinstance(password, str) or not password.strip():
        return {
            "score": 0,
            "label": "Weak",
            "feedback": ["Password cannot be empty or whitespace."],
        }

    feedback: list[str] = []
    score = 0

    has_min_length = len(password) >= 8
    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = bool(re.search(r"[^A-Za-z0-9]", password))

    if has_min_length:
        score += 20
    else:
        feedback.append("Password should be at least 8 characters long.")

    if has_upper:
        score += 20
    else:
        feedback.append("Add at least one uppercase letter.")

    if has_lower:
        score += 20
    else:
        feedback.append("Add at least one lowercase letter.")

    if has_digit:
        score += 20
    else:
        feedback.append("Add at least one digit.")

    if has_special:
        score += 20
    else:
        feedback.append("Add at least one special character.")

    if password.lower() in WEAK_PASSWORDS:
        score = max(0, score - 50)
        feedback.append("Password is too common/weak.")

    score = max(0, min(100, score))

    if score >= 85:
        label = "Strong"
    elif score >= 50:
        label = "Medium"
    else:
        label = "Weak"

    return {
        "score": score,
        "label": label,
        "feedback": feedback,
    }