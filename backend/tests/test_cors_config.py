import unittest

from core.config import parse_cors_origins


class TestCorsOrigins(unittest.TestCase):
    def test_accepts_single_origin(self):
        self.assertEqual(
            parse_cors_origins("http://localhost:5173"),
            ["http://localhost:5173"],
        )

    def test_accepts_multiple_origins(self):
        self.assertEqual(
            parse_cors_origins(
                "http://localhost:5173,https://app.example.com"
            ),
            ["http://localhost:5173", "https://app.example.com"],
        )

    def test_trims_whitespace(self):
        self.assertEqual(
            parse_cors_origins(
                "  http://localhost:5173 , https://app.example.com  "
            ),
            ["http://localhost:5173", "https://app.example.com"],
        )

    def test_rejects_empty_configuration(self):
        for value in ("", "   ", ", ,"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_cors_origins(value)

    def test_rejects_wildcard_origin(self):
        for value in ("*", "http://localhost:5173,*"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_cors_origins(value)

    def test_removes_trailing_slashes(self):
        self.assertEqual(
            parse_cors_origins("https://app.example.com/"),
            ["https://app.example.com"],
        )


if __name__ == "__main__":
    unittest.main()
