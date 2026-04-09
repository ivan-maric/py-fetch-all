# fetch_all

Create and activate a virtual environment first.

Install dependencies:

```bash
pip install -r requirements.txt
```

Install the project in editable mode before running tests:

```bash
pip install -e .
```

Run unit tests:

```bash
python -m pytest tests/unit -v
```

Integration tests require the local development server to be running:

```bash
uvicorn server.dev_server:app --host 127.0.0.1 --port 8000
```

Run integration tests:

```bash
python -m pytest tests/integration -v
```


