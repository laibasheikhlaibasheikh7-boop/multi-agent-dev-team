import unittest
from solution import check_password_strength

class TestPasswordStrengthChecker(unittest.TestCase):

    # Happy Paths
    def test_strong_password(self):
        result = check_password_strength("Secure!2024")
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["label"], "Strong")
        self.assertEqual(len(result["feedback"]), 0)

    def test_medium_password(self):
        # 8 chars, mixed case, no special char, no digit
        result = check_password_strength("Abcdefgh")
        self.assertEqual(result["label"], "Medium")
        self.assertTrue(any("Add at least one digit" in f for f in result["feedback"]))

    # Boundary Conditions
    def test_minimum_length(self):
        # Exactly 8 characters
        result = check_password_strength("A1b!cdef")
        self.assertEqual(result["score"], 100)
        self.assertEqual(result["label"], "Strong")

    def test_just_below_minimum_length(self):
        # 7 characters
        result = check_password_strength("A1b!cde")
        self.assertEqual(result["score"], 80)
        self.assertTrue(any("at least 8 characters" in f for f in result["feedback"]))

    # Invalid Inputs
    def test_non_string_input(self):
        with self.assertRaises(TypeError):
            check_password_strength(12345)
        with self.assertRaises(TypeError):
            check_password_strength(None)

    def test_empty_or_whitespace_input(self):
        with self.assertRaises(ValueError):
            check_password_strength("")
        with self.assertRaises(ValueError):
            check_password_strength("   ")

    # Edge Cases & Penalties
    def test_common_weak_password_penalty(self):
        # "password123" is in WEAK_PASSWORDS. 
        # Base criteria (len 8+, digit, lower) = 60. 
        # 60 - 50 = 10. Label should be Weak.
        result = check_password_strength("password123")
        self.assertEqual(result["score"], 10)
        self.assertEqual(result["label"], "Weak")
        self.assertIn("Password is too common/weak.", result["feedback"])

    def test_only_lowercase(self):
        result = check_password_strength("abcdefgh")
        self.assertEqual(result["score"], 40)
        self.assertIn("Add at least one uppercase letter.", result["feedback"])
        self.assertIn("Add at least one digit.", result["feedback"])
        self.assertIn("Add at least one special character.", result["feedback"])

    def test_no_special_characters(self):
        result = check_password_strength("Abcdef12")
        self.assertEqual(result["score"], 80)
        self.assertIn("Add at least one special character.", result["feedback"])

    def test_case_insensitivity_of_weak_check(self):
        # The code uses password.lower() check, so "PASSWORD123" should also trigger penalty
        result = check_password_strength("PASSWORD123")
        self.assertEqual(result["label"], "Weak")
        self.assertIn("Password is too common/weak.", result["feedback"])

if __name__ == '__main__':
    unittest.main()
