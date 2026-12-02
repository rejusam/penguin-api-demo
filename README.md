# penguin-api-demo

A tiny machine learning model, served as a web API, tested and packaged
automatically. Built to show the whole path from `train.py` to a running
service, with as little code as possible.

```
train.py  ->  model.joblib  ->  app.py (API)  ->  pytest (checks)  ->  Docker image  ->  anywhere
```

The model guesses a penguin's species (Adelie, Chinstrap, Gentoo) from four
measurements.

## The files

| File | Job |
|---|---|
| `train.py` | Train a pipeline (fill gaps, scale, logistic regression) and save it to `model.joblib` |
| `app.py` | The web API: `GET /health` and `POST /predict` |
| `test_model.py` | Automatic checks: the model loads, is accurate, and the API answers 200, 401 and 422 correctly |
| `requirements.txt` | Exact library versions the app needs |
| `requirements-dev.txt` | The same, plus testing tools |
| `Dockerfile` | The recipe for the box |
| `.github/workflows/ci.yml` | What GitHub does on every push |
| `call_api.py` | A small program that uses the API |
| `penguins_size.csv` | The data |

## 1. Run it on your computer

```
pip install -r requirements-dev.txt
python train.py
pytest -q
```

Start the API (Mac/Linux first, then Windows Anaconda Prompt):

```
export API_TOKEN=pick-a-long-random-string
uvicorn app:app --port 8080
```

```
set API_TOKEN=pick-a-long-random-string
uvicorn app:app --port 8080
```

Open http://127.0.0.1:8080/docs, click **POST /predict**, then **Try it out**,
type the token in `x-token`, and press **Execute**.

## 2. Run the ready-made image (no Python needed)

Every push to `main` that passes the checks publishes an image. With Docker
Desktop open:

```
docker pull ghcr.io/rejusam/penguin-api-demo:latest
docker run -p 8080:8080 -e API_TOKEN=pick-a-long-random-string ghcr.io/rejusam/penguin-api-demo:latest
```

Then open http://127.0.0.1:8080/docs. The image works on Windows/Intel and on
Apple-chip Macs.

## 3. Call the API from a terminal

Mac/Linux:

```
curl http://127.0.0.1:8080/health

curl -X POST http://127.0.0.1:8080/predict \
  -H "Content-Type: application/json" \
  -H "x-token: pick-a-long-random-string" \
  -d '{"culmen_length_mm": 46.5, "culmen_depth_mm": 14.8, "flipper_length_mm": 217, "body_mass_g": 5200}'
```

Windows (Anaconda Prompt), all on one line:

```
curl -X POST http://127.0.0.1:8080/predict -H "Content-Type: application/json" -H "x-token: pick-a-long-random-string" -d "{\"culmen_length_mm\": 46.5, \"culmen_depth_mm\": 14.8, \"flipper_length_mm\": 217, \"body_mass_g\": 5200}"
```

Or from Python:

```
export API_URL=http://127.0.0.1:8080
export API_TOKEN=pick-a-long-random-string
python call_api.py
```

## 4. What CI does

Open the **Actions** tab on GitHub. On every push:

1. **test**: a clean computer gets the code, installs the libraries, trains
   the model and runs `pytest`. A red cross means a check failed.
2. **image**: only if `test` passed, and only on `main`: build the Docker
   image for both chip types and publish it to `ghcr.io`.

A broken change never becomes an image.

## Secrets

The API token is never in this repository. The app reads it from the
environment variable `API_TOKEN` when it starts. `.env` files are ignored by
Git (see `.gitignore`).

## Data

`penguins_size.csv` is the Palmer Archipelago penguin data (Gorman, Williams
and Fraser, 2014), as shared on Kaggle by Parul Pandey under CC0. Package:
https://allisonhorst.github.io/palmerpenguins/
