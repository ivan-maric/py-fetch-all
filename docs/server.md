# Development Server

Run:

```bash
uvicorn server.dev_server:app --host 127.0.0.1 --port 8000
```

Default address:

```text
http://127.0.0.1:8000
```

Available endpoints:

- `/ok/<id>` -> `200`, text body `ok:<id>`
- `/delay/<ms>` -> waits `<ms>` milliseconds, then returns `200`, text body `delayed:<ms>`
- `/status/<code>` -> returns `<code>`, text body `status:<code>`
- `/json/<id>` -> `200`, JSON body `{"id": "<id>", "value": "ok"}`
- `/error` -> `500`, text body `error`
- any other path -> `404`, text body `not found`

Examples:

```text
http://127.0.0.1:8000/ok/1
http://127.0.0.1:8000/delay/250
http://127.0.0.1:8000/status/404
http://127.0.0.1:8000/json/abc
http://127.0.0.1:8000/error
```
