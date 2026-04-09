from unittest.mock import Mock

import httpx

from fetch_all import FetchResult
from fetch_all.threaded import _fetch_one_threaded, fetch_all_threaded


class DummySyncClient:
    def __init__(self, responses=None, exception=None, timeout=None):
        self._responses = responses or {}
        self._exception = exception
        self.timeout = timeout
        self.requested_urls = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None

    def get(self, url):
        self.requested_urls.append(url)

        if self._exception is not None:
            raise self._exception

        return self._responses[url]


def test_fetch_one_threaded_returns_successful_result_for_http_response():
    url = "https://example.com/ok"
    response = httpx.Response(200, text="ok")
    client = DummySyncClient(responses={url: response})

    result = _fetch_one_threaded(client, url)

    assert result == FetchResult(
        url=url,
        status_code=200,
        body="ok",
        error=None,
    )


def test_fetch_one_threaded_treats_http_error_response_as_normal_result():
    url = "https://example.com/not-found"
    response = httpx.Response(404, text="not found")
    client = DummySyncClient(responses={url: response})

    result = _fetch_one_threaded(client, url)

    assert result == FetchResult(
        url=url,
        status_code=404,
        body="not found",
        error=None,
    )


def test_fetch_one_threaded_maps_request_error_to_transport_failure_result():
    url = "https://example.com/unreachable"
    request = httpx.Request("GET", url)
    client = DummySyncClient(exception=httpx.ConnectError("connection failed", request=request))

    result = _fetch_one_threaded(client, url)

    assert result.url == url
    assert result.status_code is None
    assert result.body is None
    assert result.error is not None


def test_fetch_all_threaded_preserves_input_order():
    urls = [
        "https://example.com/1",
        "https://example.com/2",
    ]
    responses = {
        urls[0]: httpx.Response(200, text="first"),
        urls[1]: httpx.Response(200, text="second"),
    }
    client = DummySyncClient(responses=responses)
    client_factory = Mock(return_value=client)

    original_client = httpx.Client
    httpx.Client = client_factory
    try:
        results = fetch_all_threaded(urls)
    finally:
        httpx.Client = original_client

    assert [result.url for result in results] == urls
    assert [result.body for result in results] == ["first", "second"]


def test_fetch_all_threaded_passes_timeout_to_sync_client():
    client = DummySyncClient()
    client_factory = Mock(return_value=client)

    original_client = httpx.Client
    httpx.Client = client_factory
    try:
        fetch_all_threaded([], timeout=0.5)
    finally:
        httpx.Client = original_client

    client_factory.assert_called_once_with(timeout=0.5)


def test_fetch_all_threaded_passes_max_workers_to_thread_pool_executor():
    urls = ["https://example.com/1"]
    thread_pool_mock = Mock()
    thread_pool_mock.__enter__ = Mock(return_value=thread_pool_mock)
    thread_pool_mock.__exit__ = Mock(return_value=None)
    thread_pool_mock.submit = Mock()

    original_executor = None
    from fetch_all import threaded

    original_executor = threaded.ThreadPoolExecutor
    executor_mock = Mock(return_value=thread_pool_mock)
    threaded.ThreadPoolExecutor = executor_mock
    try:
        fetch_all_threaded(urls, max_workers=4)
    finally:
        threaded.ThreadPoolExecutor = original_executor

    executor_mock.assert_called_once_with(max_workers=4)


def test_fetch_all_threaded_passes_none_max_workers_to_thread_pool_executor():
    thread_pool_mock = Mock()
    thread_pool_mock.__enter__ = Mock(return_value=thread_pool_mock)
    thread_pool_mock.__exit__ = Mock(return_value=None)

    from fetch_all import threaded

    original_executor = threaded.ThreadPoolExecutor
    executor_mock = Mock(return_value=thread_pool_mock)
    threaded.ThreadPoolExecutor = executor_mock
    try:
        fetch_all_threaded([], max_workers=None)
    finally:
        threaded.ThreadPoolExecutor = original_executor

    executor_mock.assert_called_once_with(max_workers=None)
