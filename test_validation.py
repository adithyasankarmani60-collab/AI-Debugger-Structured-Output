"""Offline tests using simulated AI responses (no API key needed)."""
import json
import unittest
from pydantic import ValidationError
from schema import DebugResponse, DebugResult
from main import debug_code

CODE = "for i in range(5)\n    print(i)"
VALID = dict(has_error=True, error_type="SyntaxError", line_number=1,
             explanation="Missing colon.", corrected_code="for i in range(5):\n    print(i)")


class ValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(DebugResponse.model_validate_json(json.dumps(VALID)).line_number, 1)

    def test_wrong_type(self):
        with self.assertRaises(ValidationError):
            DebugResponse.model_validate_json(json.dumps(dict(VALID, has_error="yes")))

    def test_missing_field(self):
        bad = VALID.copy()
        del bad["explanation"]
        with self.assertRaises(ValidationError):
            DebugResponse.model_validate_json(json.dumps(bad))

    def test_malformed_json(self):
        with self.assertRaises(ValidationError):
            DebugResponse.model_validate_json('{"has_error": true')

    def test_extra_field(self):
        with self.assertRaises(ValidationError):
            DebugResponse.model_validate_json(json.dumps(dict(VALID, extra=1)))

    def test_inconsistent_fields(self):
        with self.assertRaises(ValidationError):
            DebugResponse.model_validate_json(json.dumps(dict(VALID, has_error=False)))

    def test_retry_with_feedback(self):
        responses = iter(['{"has_error": "yes"}', json.dumps(VALID)])
        prompts = []
        def fake(prompt):
            prompts.append(prompt)
            return next(responses)
        result = debug_code(CODE, fake)
        self.assertTrue(result.success)
        self.assertEqual(result.attempts, 2)
        self.assertIn("Validation feedback", prompts[1])

    def test_retry_limit(self):
        result = debug_code(CODE, lambda _: "invalid JSON")
        self.assertFalse(result.success)
        self.assertEqual(result.attempts, 3)
        self.assertIsNone(result.data)
        DebugResult.model_validate_json(result.model_dump_json())

    def test_request_failure(self):
        def unavailable(_):
            raise ConnectionError("Simulated network error")
        result = debug_code(CODE, unavailable)
        self.assertFalse(result.success)
        self.assertEqual(result.attempts, 3)

    def test_empty_input(self):
        result = debug_code(" ", lambda _: self.fail("Should not call model"))
        self.assertFalse(result.success)
        self.assertEqual(result.attempts, 0)

    def test_line_out_of_range(self):
        result = debug_code(CODE, lambda _: json.dumps(dict(VALID, line_number=99)))
        self.assertFalse(result.success)


if __name__ == "__main__":
    unittest.main(verbosity=2)
