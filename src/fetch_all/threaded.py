from concurrent.futures import ThreadPoolExecutor

import httpx

from fetch_all.client import FetchResult


def _fetch_one_threaded(client: httpx.Client, url: str) -> FetchResult:
    try:
        response = client.get(url)
    except httpx.RequestError as exc:
        return FetchResult(
            url=url,
            status_code=None,
            body=None,
            error=str(exc),
        )

    return FetchResult(
        url=url,
        status_code=response.status_code,
        body=response.text,
        error=None,
    )


def fetch_all_threaded(
    urls: list[str],
    timeout: float | None = None,
    max_workers: int | None = None,
) -> list[FetchResult]:
    with httpx.Client(timeout=timeout) as client:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_fetch_one_threaded, client, url) for url in urls]
            return [future.result() for future in futures]
