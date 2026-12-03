# Ames House Price Estimator

Estimate a sale price from home characteristics and review saved predictions.

Member | Feature | What users can do
--- | --- | ---
Neil | todo | todo
Jiayuan | todo | todo
Ruichen | todo | todo

## Run locally

From the repository root, use Python 3.12 and install the dependencies:

```bash
python -m pip install -r requirements.txt
```

The Ames dataset is in `data/AmesHousing.csv`. The repository includes the
trained model and metrics in `model/`. To regenerate both, run `python -m model.train`.

Start FastAPI and Streamlit in separate terminals:

```bash
python -m uvicorn main:app --reload
```

```bash
python -m streamlit run app/streamlit_app.py
```

The API creates `data/ames.db` on first run and initializes the history table
on both new and existing databases. Run the tests with `python -m pytest`.

## Prediction history (Person 2)

1. Use **Predict Price** to estimate a sale price. Each successful prediction
   saves the model inputs, price, and UTC timestamp in SQLite.
2. Open **Prediction History** to see the table and price chart. Filter by Ames
   neighborhood code (case-insensitive) or by an inclusive UTC date range.
3. Enter a listing ID from the table. **Look up** displays the saved inputs,
   **Predict again** runs the current model on those inputs and saves a new row,
   and **Delete record** removes the selected row.

| Endpoint | Behavior |
| --- | --- |
| `GET /history` | List newest first. Optional parameters are `neighborhood`, `start_date`, and `end_date` (dates use `YYYY-MM-DD`). |
| `GET /history/{id}` | Retrieve the price, input fields, and timestamp for a saved prediction. |
| `POST /history/{id}/predict` | Predict from the saved inputs using only the ID and return the usual `prediction` field. |
| `DELETE /history/{id}` | Delete a record and return HTTP 204. |

`tests/test_history.py` checks the SQLite save/retrieve round trip, filters,
invalid inputs, prediction from stored inputs, and deletion.

## Person 3: Model insights and comparable homes

Implementation and integration instructions: [docs/PERSON3.md](docs/PERSON3.md).

- `GET /model-info`: actual exported held-out metrics, permutation feature importances and predicted-vs-actual points.
- `GET /comparables`: parameterized SQLite queries for same-neighborhood, same-bedroom sales within an area tolerance.
- `person3/ui.py`: Streamlit analysis charts and comparable-home table, using HTTP requests only.
- `tests/test_person3.py`: filter/boundary/order, validation, evaluation accuracy, error handling and import isolation tests.

For the combined repository, use Python 3.12 and `python -m pip install -r requirements.txt` as above. `requirements-person3.txt` preserves the earlier standalone environment and should only be used in a separate virtual environment, since it pins different model-library versions. Follow the linked guide to prepare SQLite, export evaluation results, and run the analysis API/UI. The optional demo report is explicitly labelled DEMO ONLY and must be replaced by the report from Person 1's final model. Member assignment and teammate PR review should be recorded using the team's actual work.

## Property recommendation map (separate feature)

Select a historical home and receive two similar properties, shown as three colored pins on a zoomable street map. Uses documented approximate AmesHousing geotags joined to the chosen Kaggle rows by PID (2,918/2,930 matched). Includes an explainable ranking API and tests. Setup and integration: [docs/PROPERTY_MAP.md](docs/PROPERTY_MAP.md).

## Boston data and imagery preview

The optional Boston preview includes reproducible data cleaning, SQLite-backed home recommendations, and a linked aerial/Street View panel. Setup: [docs/BOSTON_DATA.md](docs/BOSTON_DATA.md). Run its API with `python -m uvicorn person3.boston_api:app --port 8015` and its page with `python -m streamlit run person3/boston_page.py --server.port 8515` after preparing the data. Dataset adoption and replacement-model training remain separate decisions; the default prediction/history app continues to use Ames.

The Person 3 analysis, Ames map, and Boston preview use the separate entry points documented in their guides. Merging these modules does not automatically add them to `main:app` or the prediction/history Streamlit navigation. Generated CSVs, SQLite databases and evaluation reports are reproduced locally rather than committed. Inline Google Street View requires a configured API key; aerial imagery and external Street View links work without it.
