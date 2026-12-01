Member | Feature | What users can do
Neil | todo | todo
Jiayuan | todo | todo
Ruichen | todo | todo

## Person 3: Model insights and comparable homes

Implementation and integration instructions: [docs/PERSON3.md](docs/PERSON3.md).

- `GET /model-info`: actual exported held-out metrics, permutation feature importances and predicted-vs-actual points.
- `GET /comparables`: parameterized SQLite queries for same-neighborhood, same-bedroom sales within an area tolerance.
- `person3/ui.py`: Streamlit analysis charts and comparable-home table, using HTTP requests only.
- `tests/test_person3.py`: filter/boundary/order, validation, evaluation accuracy, error handling and import isolation tests.

Start with `python -m pip install -r requirements-person3.txt`; follow the linked guide to download data, prepare SQLite, export evaluation results, run the API/UI and test. The optional demo report is explicitly labelled DEMO ONLY and must be replaced by the report from Person 1's final model. Member assignment and teammate PR review should be recorded using the team's actual work.
