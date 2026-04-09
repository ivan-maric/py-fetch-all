import asyncio
from dataclasses import dataclass

import httpx


@dataclass
class FetchResult:
    url: str
    status_code: int | None
    body: str | None
    error: str | None


async def _fetch_one(client: httpx.AsyncClient, url: str) -> FetchResult:
    try:
        response = await client.get(url)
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


async def fetch_all(urls: list[str], timeout: float | None = None) -> list[FetchResult]:
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [_fetch_one(client, url) for url in urls]
        return await asyncio.gather(*tasks)


def fetch_all_sync(urls: list[str], timeout: float | None = None) -> list[FetchResult]:
    return asyncio.run(fetch_all(urls, timeout=timeout))
