import re
from fastapi import HTTPException, status

# Disallowed fake, disposable, temporary, and garbage domains
BLOCKED_DISPOSABLE_DOMAINS = {
    "tempmail.com",
    "10minutemail.com",
    "mailinator.com",
    "guerrillamail.com",
    "yopmail.com",
    "trashmail.com",
    "throwawaymail.com",
    "sharklasers.com",
    "fake.com",
    "dummy.com",
    "asdf.com",
    "qwerty.com",
    "temp.com",
    "fakeemail.com",
    "dispostable.com",
    "getairmail.com",
    "maildrop.cc",
    "inboxkitten.com",
    "burnermail.io",
    "mytemp.email",
    "nada.ltd",
    "crazymailing.com",
    "testmail.com",
}

# Recognized valid Top-Level Domains (TLDs)
VALID_TLD_PATTERN = re.compile(
    r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.([a-zA-Z]{2,24})$"
)


def validate_real_email(email: str) -> str:
    """
    Validate that an email is structurally sound, uses a valid TLD,
    and does not belong to known fake or disposable domains.
    """
    cleaned_email = email.strip().lower()
    
    if len(cleaned_email) < 6 or len(cleaned_email) > 254:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email length must be between 6 and 254 characters.",
        )

    match = VALID_TLD_PATTERN.match(cleaned_email)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a valid email format with a recognized domain extension (e.g. .com, .org, .in, .app).",
        )

    user_part, domain_part = cleaned_email.split("@", 1)

    # Check for garbage usernames like 'asdf', 'aaa', '111'
    if len(user_part) < 2 or re.fullmatch(r"(.)\1{3,}", user_part):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a legitimate email username.",
        )

    # Check blocked disposable domains
    if domain_part in BLOCKED_DISPOSABLE_DOMAINS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Temporary and disposable email addresses are not permitted. Please use a standard email provider.",
        )

    # Reject single-char domain labels like a@b.c
    domain_labels = domain_part.split(".")
    if any(len(label) < 2 for label in domain_labels):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a valid domain name.",
        )

    return cleaned_email
