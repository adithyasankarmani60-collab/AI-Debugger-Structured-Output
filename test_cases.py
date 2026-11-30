"""Five representative live API test cases; requires a configured .env."""
from main import debug_code

CASES = [
    ("Syntax error", "for i in range(5)\n    print(i)", "SyntaxError"),
    ("Runtime error", "a = 10\nb = 0\nprint(a / b)", "ZeroDivisionError"),
    ("Logical error", "# Calculate the average of three numbers\na = 10\nb = 20\nc = 30\naverage = a + b + c / 3\nprint(average)", "LogicalError"),
    ("Index error", "numbers = [10, 20, 30]\nfor i in range(4):\n    print(numbers[i])", "IndexError"),
    ("Error-free program", "def square(n):\n    return n * n\nprint(square(5))", "None"),
]


def main():
    passed = 0
    for name, code, expected in CASES:
        print(f"\n{name}\nInput:\n{code}")
        result = debug_code(code)
        print(result.model_dump_json(indent=4))
        match = result.success and result.data.error_type == expected
        passed += bool(match)
        print("PASS: expected category" if match else f"REVIEW: expected {expected}")
    print(f"\nExpected categories matched: {passed}/{len(CASES)}")


if __name__ == "__main__":
    main()
