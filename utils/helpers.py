import time

def generate_dynamic_email(domain: str = "zupaloop.com") -> str:
    """
    Generates a unique email address using a timestamp for testing onboarding of new users.
    """
    timestamp = int(time.time() * 1000)
    return f"test_new_user_{timestamp}@{domain}"
