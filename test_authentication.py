"""Tests for Member 4's interactive session wrappers."""
import unittest
from unittest.mock import Mock

from authentication import login_session, verify_transaction_pin


class TestLoginSession(unittest.TestCase):
    def test_successful_login_returns_customer_id(self):
        get_input = Mock(side_effect=["C101", "demo123"])
        self.assertEqual(login_session(get_input), "C101")

    def test_wrong_password_then_success_returns_customer_id(self):
        get_input = Mock(side_effect=["C101", "wrong", "C101", "demo123"])
        self.assertEqual(login_session(get_input), "C101")

    def test_invalid_id_and_wrong_password_then_third_failure_returns_none(self):
        get_input = Mock(side_effect=["C999", "C101", "wrong", "C999"])
        self.assertIsNone(login_session(get_input))

    def test_three_wrong_passwords_returns_none(self):
        get_input = Mock(side_effect=["C101", "bad1", "C101", "bad2", "C101", "bad3"])
        self.assertIsNone(login_session(get_input))


class TestVerifyTransactionPin(unittest.TestCase):
    def test_correct_pin_returns_true(self):
        get_input = Mock(side_effect=["0428"])
        self.assertIs(verify_transaction_pin("C101", get_input), True)

    def test_two_wrong_pins_then_correct_returns_true(self):
        get_input = Mock(side_effect=["0000", "1111", "0428"])
        self.assertIs(verify_transaction_pin("C101", get_input), True)

    def test_third_wrong_pin_returns_false(self):
        get_input = Mock(side_effect=["0000", "1111", "2222"])
        self.assertIs(verify_transaction_pin("C101", get_input), False)

    def test_invalid_customer_is_rejected_before_prompt(self):
        get_input = Mock()
        with self.assertRaises(ValueError):
            verify_transaction_pin("C999", get_input)
        get_input.assert_not_called()

    def test_leading_zero_pin_returns_true(self):
        get_input = Mock(side_effect=["0428"])
        self.assertIs(verify_transaction_pin("C101", get_input), True)


if __name__ == "__main__":
    unittest.main()
