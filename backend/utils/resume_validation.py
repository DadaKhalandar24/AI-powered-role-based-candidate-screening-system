from pathlib import Path

MAX_RESUME_SIZE_BYTES = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".txt"}

ALLOWED_ROLES = {
    "AI/ML Engineer",
    "Backend Engineer",
    "Data Scientist",
    "Full Stack Developer",
}


class ResumeTooLargeError(ValueError):
    """Raised when an uploaded resume exceeds the configured size limit."""


def validate_resume_upload(
    filename: str,
    role: str,
    content_size: int,
) -> None:
    """Validate the filename, target role, and byte size of a resume upload."""
    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("A resume filename is required.")

    if Path(filename).suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("Only PDF and TXT resumes are supported.")

    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid interview role selected.")

    if content_size <= 0:
        raise ValueError("Uploaded resume is empty.")

    if content_size > MAX_RESUME_SIZE_BYTES:
        raise ResumeTooLargeError("Resume must not exceed 10 MB.")
