---
applyTo: "tests/**"
---
- Use the `spark` fixture from `tests/conftest.py`; never create your own SparkSession.
- Write expected values as literals, never computed with the same logic as the code under test.
- Put all cases for one function in one DataFrame and collect once.
- When a test fails, report it; do not change the code under test or the expected values to make it pass.
