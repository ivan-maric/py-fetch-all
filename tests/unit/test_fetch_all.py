from unittest.mock import Mock

import asyncio
import httpx
import pytest

from fetch_all.client import FetchResult, _fetch_one, fetch_all, fetch_all_sync


class DummyAsyncClient:
    def __init__(self, responses=None, exception=None, timeout=None):
        self._responses = responses or {}
        self._exception = exception
        self.timeout = timeout
        self.requested_urls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return None

    async def get(self, url):
        self.requested_urls.append(url)

        if self._exception is not None:
            raise self._exception

        return self._responses[url]


@pytest.mark.asyncio
async def test_fetch_one_returns_successful_result_for_http_response():
    url = "https://example.com/ok"
    response = httpx.Response(200, text="ok")
    client = DummyAsyncClient(responses={url: response})

    result = await _fetch_one(client, url)

    assert result == FetchResult(
        url=url,
        status_code=200,
        body="ok",
        error=None,
    )


@pytest.mark.asyncio
async def test_fetch_one_treats_http_error_response_as_normal_result():
    url = "https://example.com/not-found"
    response = httpx.Response(404, text="not found")
    client = DummyAsyncClient(responses={url: response})

    result = await _fetch_one(client, url)

    assert result == FetchResult(
        url=url,
        status_code=404,
        body="not found",
        error=None,
    )


@pytest.mark.asyncio
async def test_fetch_one_maps_request_error_to_transport_failure_result():
    url = "https://example.com/unreachable"
    request = httpx.Request("GET", url)
    client = DummyAsyncClient(exception=httpx.ConnectError("connection failed", request=request))

    result = await _fetch_one(client, url)

    assert result.url == url
    assert result.status_code is None
    assert result.body is None
    assert result.error is not None


@pytest.mark.asyncio
async def test_fetch_all_preserves_input_order():
    urls = [
        "https://example.com/1",
        "https://example.com/2",
    ]
    responses = {
        urls[0]: httpx.Response(200, text="first"),
        urls[1]: httpx.Response(200, text="second"),
    }
    client = DummyAsyncClient(responses=responses)
    client_factory = Mock(return_value=client)

    original_client = httpx.AsyncClient
    httpx.AsyncClient = client_factory
    try:
        results = await fetch_all(urls)
    finally:
        httpx.AsyncClient = original_client

    assert [result.url for result in results] == urls
    assert [result.body for result in results] == ["first", "second"]


@pytest.mark.asyncio
async def test_fetch_all_passes_timeout_to_async_client():
    client = DummyAsyncClient()
    client_factory = Mock(return_value=client)

    original_client = httpx.AsyncClient
    httpx.AsyncClient = client_factory
    try:
        await fetch_all([], timeout=0.5)
    finally:
        httpx.AsyncClient = original_client

    client_factory.assert_called_once_with(timeout=0.5)


def test_fetch_all_sync_runs_async_fetch_all_via_asyncio_run():
    urls = ["https://example.com/1"]
    expected = [FetchResult(url=urls[0], status_code=200, body="ok", error=None)]
    captured = {}

    def fake_run(coroutine):
        captured["coroutine_name"] = coroutine.cr_code.co_name
        coroutine.close()
        return expected

    original_run = asyncio.run
    asyncio.run = fake_run
    try:
        results = fetch_all_sync(urls, timeout=0.5)
    finally:
        asyncio.run = original_run

    assert results == expected
    assert captured["coroutine_name"] == "fetch_all"


def test_fetch_all_sync_passes_timeout_through_to_async_fetch_all():
    urls = ["https://example.com/1"]
    captured = {}

    def fake_run(coroutine):
        frame = coroutine.cr_frame
        captured["urls"] = frame.f_locals["urls"]
        captured["timeout"] = frame.f_locals["timeout"]
        coroutine.close()
        return []

    original_run = asyncio.run
    asyncio.run = fake_run
    try:
        results = fetch_all_sync(urls, timeout=0.25)
    finally:
        asyncio.run = original_run

    assert results == []
    assert captured == {"urls": urls, "timeout": 0.25}
