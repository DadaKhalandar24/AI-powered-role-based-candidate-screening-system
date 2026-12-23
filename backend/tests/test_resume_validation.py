import unittest

from utils.resume_validation import (
    MAX_RESUME_SIZE_BYTES,
    ResumeTooLargeError,
    validate_resume_upload,
)


class TestResumeValidation(unittest.TestCase):
    def test_accepts_valid_pdf(self):
        validate_resume_upload("resume.pdf", "AI/ML Engineer", 1024)

    def test_accepts_valid_txt(self):
        validate_resume_upload("resume.txt", "Backend Engineer", 1024)

    def test_accepts_uppercase_extension(self):
        validate_resume_upload("RESUME.PDF", "Data Scientist", 1024)

    def test_rejects_unsupported_extension(self):
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.exe", "AI/ML Engineer", 1024)

    def test_rejects_invalid_role(self):
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.pdf", "Unknown Engineer", 1024)

    def test_rejects_empty_upload(self):
        with self.assertRaises(ValueError):
            validate_resume_upload("resume.pdf", "AI/ML Engineer", 0)

    def test_accepts_exact_size_limit(self):
        validate_resume_upload(
            "resume.pdf",
            "AI/ML Engineer",
            MAX_RESUME_SIZE_BYTES,
        )

    def test_rejects_oversized_upload(self):
        with self.assertRaises(ResumeTooLargeError):
            validate_resume_upload(
                "resume.pdf",
                "AI/ML Engineer",
                MAX_RESUME_SIZE_BYTES + 1,
            )


if __name__ == "__main__":
    unittest.main()
