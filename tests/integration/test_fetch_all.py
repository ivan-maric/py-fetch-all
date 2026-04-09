import time

import pytest

from fetch_all import fetch_all


# These are integration-style tests. They hit the real local development server
# running on 127.0.0.1:8000 and are not self-contained unit tests.
BASE_URL = "http://127.0.0.1:8000"


@pytest.mark.asyncio
async def test_fetch_all_returns_empty_list_for_empty_input():
    results = await fetch_all([])

    assert results == []


@pytest.mark.asyncio
async def test_fetch_all_returns_successful_result_for_ok_endpoint():
    url = f"{BASE_URL}/ok/1"

    results = await fetch_all([url])

    assert len(results) == 1
    assert results[0].url == url
    assert results[0].status_code == 200
    assert results[0].body == "ok:1"
    assert results[0].error is None


@pytest.mark.asyncio
async def test_fetch_all_preserves_input_order():
    urls = [f"{BASE_URL}/ok/2", f"{BASE_URL}/ok/1"]

    results = await fetch_all(urls)

    assert [result.url for result in results] == urls
    assert [result.body for result in results] == ["ok:2", "ok:1"]


@pytest.mark.asyncio
async def test_fetch_all_treats_404_as_normal_http_result():
    url = f"{BASE_URL}/status/404"

    results = await fetch_all([url])

    assert len(results) == 1
    assert results[0].url == url
    assert results[0].status_code == 404
    assert results[0].body == "status:404"
    assert results[0].error is None


@pytest.mark.asyncio
async def test_fetch_all_treats_500_as_normal_http_result():
    url = f"{BASE_URL}/error"

    results = await fetch_all([url])

    assert len(results) == 1
    assert results[0].url == url
    assert results[0].status_code == 500
    assert results[0].body == "error"
    assert results[0].error is None


@pytest.mark.asyncio
async def test_fetch_all_returns_transport_error_when_no_http_response_exists():
    url = "http://127.0.0.1:65534/unreachable"

    results = await fetch_all([url])

    assert len(results) == 1
    assert results[0].url == url
    assert results[0].status_code is None
    assert results[0].body is None
    assert results[0].error is not None


@pytest.mark.asyncio
async def test_fetch_all_returns_transport_error_on_timeout():
    url = f"{BASE_URL}/delay/300"

    results = await fetch_all([url], timeout=0.1)

    assert len(results) == 1
    assert results[0].url == url
    assert results[0].status_code is None
    assert results[0].body is None
    assert results[0].error is not None


@pytest.mark.asyncio
async def test_fetch_all_handles_mixed_response_types_in_one_batch():
    urls = [
        f"{BASE_URL}/ok/1",
        f"{BASE_URL}/status/404",
        f"{BASE_URL}/error",
        "http://127.0.0.1:65534/unreachable",
        f"{BASE_URL}/ok/2",
    ]

    results = await fetch_all(urls)

    assert [result.url for result in results] == urls

    assert results[0].status_code == 200
    assert results[0].body == "ok:1"
    assert results[0].error is None

    assert results[1].status_code == 404
    assert results[1].body == "status:404"
    assert results[1].error is None

    assert results[2].status_code == 500
    assert results[2].body == "error"
    assert results[2].error is None

    assert results[3].status_code is None
    assert results[3].body is None
    assert results[3].error is not None

    assert results[4].status_code == 200
    assert results[4].body == "ok:2"
    assert results[4].error is None


@pytest.mark.asyncio
async def test_fetch_all_runs_delay_requests_concurrently():
    n = 10
    urls = [f"{BASE_URL}/delay/300" for _ in range(n)]

    start = time.perf_counter()
    results = await fetch_all(urls)
    elapsed = time.perf_counter() - start

    assert len(results) == n
    assert [result.url for result in results] == urls
    assert all(result.status_code == 200 for result in results)
    assert all(result.body == "delayed:300" for result in results)
    assert all(result.error is None for result in results)
    delay_seconds = 0.3 # 300 ms
    overhead_ratio = 0.2 # 20% overhead per call, generous
    upper_bound = delay_seconds + n * delay_seconds * overhead_ratio  # 0.3 for ideal concurrency + arbitrary overhead in form of n * 0.3 * 0.2 (20% overhead per call, generous)
    assert elapsed < upper_bound
