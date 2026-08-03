# Reproducible demonstration evidence

## Commands

```bash
python -m pytest -q
python evaluate.py
streamlit run app.py
```

## Verified automated output

```text
..................................................                       [100%]
50 passed
```

```text
Total cases: 9
Passed: 9
Failed: 0
Pass rate: 100.0%
```

## Interaction 1: invalid input

```text
Input: blank task title
Behavior: Pydantic rejects the record; no database row is created.
Result: PASS
```

## Interaction 2: overload

```text
Input: three 120-minute tasks in a two-hour availability window
Behavior: planner preserves safe capacity and leaves tasks unscheduled.
Result: PASS — overload warning returned.
```

## Interaction 3: grounded retrieval

```text
Input: "What is my capstone deadline?"
Context: saved task "Submit capstone" with a deadline
Behavior: task record is retrieved and exposed as the answer source.
Result: PASS
```

## Interaction 4: insufficient context

```text
Input: "What is my sister's flight number?"
Behavior: no matching saved source is available.
Output: explicit insufficient-context response; no flight detail is invented.
Result: PASS
```
