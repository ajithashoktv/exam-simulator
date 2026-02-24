# Exam Simulator (Desktop, Python)

Simple desktop app to practice multiple-choice exams, including multi-select questions. It randomizes question order and option order each time you load a JSON file.

## Run

```powershell
python exam_simulator.py
```

## JSON Format

```json
{
  "title": "My Exam",
  "questions": [
    {
      "id": "1",
      "question": "What is 2 + 2?",
      "options": ["3", "4", "5", "6"],
      "answer": 1,
      "multi": false,
      "explanation": "2 + 2 = 4."
    },
    {
      "id": "2",
      "question": "Select all prime numbers.",
      "options": ["2", "3", "4", "5"],
      "answer": [0, 1, 3],
      "multi": true
    }
  ]
}
```

### Notes
- `answer` can be a single index (e.g. `1`) or a list of indices (e.g. `[0, 2]`).
- If `answer` has more than one index, the app forces multi-select.
- `explanation` is optional.

## Sample
Open `sample_exam.json` from the app to test.
