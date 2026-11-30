# AI Python Code Debugging Assistant – Structured Output and Validation

**Internship:** UpStartInterns – Artificial Intelligence & Generative AI  
**Task:** 02 – Structured Output

## Overview

This project extends a Python debugging assistant by making its AI-generated responses machine-readable. It sends Python code and a JSON schema to Gemini, validates the returned data using Pydantic, and requests a corrected response when validation fails.

## Requirements covered

| Requirement | Implementation |
| --- | --- |
| Predefined output schema | `DebugResponse` in `schema.py` |
| Reject invalid output | Strict Pydantic validation and consistency checks |
| Retry or repair | Up to three attempts with validation feedback |
| Typed data | `DebugResult` contains validated data or an explicit failure |

## Setup

Python 3.10 or newer is required. Open a terminal in this project folder.

```sh
python -m venv venv
```

On Windows Command Prompt, activate with `venv\Scripts\activate.bat`. On PowerShell, use `.\venv\Scripts\Activate.ps1`. On macOS/Linux, use `source venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
```

1. Create an API key at https://aistudio.google.com/apikey.
2. Copy `.env.example` to a new file named `.env`.
3. Replace `your_api_key_here` with your actual API key.
4. Select a Gemini text-generation model available to your account. The example model is configurable; verify model access and pricing before running live tests.

Never commit `.env` or share the API key. The supplied `.gitignore` excludes it.

## Run the application

```sh
python main.py
```

Enter Python code, followed by `END` on a separate line. For example:

```python
a = 10
b = 0
print(a / b)
```

The program prints a JSON result. Diagnostic messages go to standard error.

Illustrative response (not an observed live API result):

```json
{
  "success": true,
  "attempts": 1,
  "data": {
    "has_error": true,
    "error_type": "ZeroDivisionError",
    "line_number": 3,
    "explanation": "Division by zero is not allowed.",
    "corrected_code": "a = 10\nb = 0\nif b != 0:\n    print(a / b)"
  },
  "message": "Response validated successfully."
}
```

## Output schema

| Field | Type | Constraint |
| --- | --- | --- |
| has_error | Boolean | Strict true or false |
| error_type | String | One of the predefined categories |
| line_number | Integer or null | Positive, within input length, null for error-free code |
| explanation | String | Non-blank |
| corrected_code | String | Non-blank; original code preserved for error-free input |

All fields are required. Unexpected fields and incorrect types are rejected. The application result additionally contains `success`, `attempts`, `data` and `message`.

## Workflow

```mermaid
flowchart TD
    A[Input Python code] --> B[Build prompt with JSON schema]
    B --> C[Call Gemini]
    C --> D[Validate response]
    D --> E{Valid?}
    E -->|Yes| F[Return typed success result]
    E -->|No| G{Attempts remaining?}
    G -->|Yes| H[Add validation feedback]
    H --> C
    G -->|No| I[Return typed failure result]
```

The script requests JSON mode and supplies the schema in the prompt. Local validation is authoritative. API failures are also retried, with a maximum of three application-level attempts.

## Testing

Run offline tests (no API key required):

```sh
python test_validation.py
```

The 11 tests cover valid data, invalid types, missing and unexpected fields, malformed JSON, inconsistent fields, invalid line numbers, retry recovery, retry exhaustion, request failures and empty input. `test_results.txt` contains the actual offline test run captured during project preparation.

Run five live AI examples after configuring the API key:

```sh
python test_cases.py
```

| Case | Expected category |
| --- | --- |
| Missing colon | SyntaxError |
| Division by zero | ZeroDivisionError |
| Incorrect average formula | LogicalError |
| List index out of range | IndexError |
| Square function | None |

These are representative examples. The script reports whether the expected category matches the model output; review the explanations and corrections separately.

## Limitations

Schema validation guarantees the structure and selected consistency rules, not the technical correctness of all AI-generated advice. The application does not execute generated code. If the API is unavailable or repeatedly produces invalid data, the application returns a typed failure instead of inventing a debugging result. Live Gemini API testing was successfully completed using the gemini-3.5-flash-lite model. All five live debugging test cases matched their expected error categories, and all 11 automated validation tests passed.

## References

- Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Pydantic documentation: https://docs.pydantic.dev/latest/

## Conclusion

The project demonstrates how a predefined schema, strict validation and bounded retries make AI responses easier and safer to consume in Python applications.
