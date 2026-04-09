import time

from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse, PlainTextResponse


app = FastAPI()


# These handlers are intentionally synchronous. FastAPI can run sync path
# operations correctly, but sync/async boundaries should stay explicit so we
# do not accidentally mix blocking code into an async design later.

@app.get("/ok/{item_id}")
def ok(item_id: str) -> PlainTextResponse:
    return PlainTextResponse(f"ok:{item_id}")


@app.get("/delay/{delay_ms}")
def delay(delay_ms: int) -> PlainTextResponse:
    time.sleep(delay_ms / 1000)
    return PlainTextResponse(f"delayed:{delay_ms}")


@app.get("/status/{status_code}")
def status(status_code: int) -> Response:
    return PlainTextResponse(f"status:{status_code}", status_code=status_code)


@app.get("/json/{item_id}")
def json_endpoint(item_id: str) -> JSONResponse:
    return JSONResponse({"id": item_id, "value": "ok"})


@app.get("/error")
def error() -> Response:
    return PlainTextResponse("error", status_code=500)
