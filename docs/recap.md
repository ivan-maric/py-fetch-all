We implemented `fetch_all` test-first.

Process:
- Defined the public API before implementation.
- Chose an async client API:
  - `results = await fetch_all(urls)`
- Added a small synchronous wrapper:
  - `results = fetch_all_sync(urls)`
  - implemented as an application-boundary convenience over `asyncio.run(...)`, not as a separate fetching implementation
- Kept the result model explicit via a small `FetchResult` dataclass:
  - `url`
  - `status_code`
  - `body`
  - `error`
- Decided that HTTP error responses (`4xx`/`5xx`) are normal results, not exceptional control flow.
- Explicitly left interpretation of those HTTP-level failures to the caller; `fetch_all` reports them, and the caller decides whether they should be ignored, retried, logged, or treated as failures.
- Decided that transport-level failures (for example unreachable host or timeout) should not fail the whole batch; they become per-URL results with:
  - `status_code=None`
  - `body=None`
  - `error=<message>`
- Applied the same rule to transport-level failures: `fetch_all` surfaces them in the result set, and the caller is responsible for deciding how to handle them.
- Made `timeout` an optional parameter on `fetch_all`.
- Considered exposing additional response metadata such as headers, but kept the first version focused on `url`, `status_code`, `body`, and `error`.

Implementation choice:
- Used `httpx.AsyncClient`.
- Implemented one-request fetching in a private helper and used `asyncio.gather(...)` to fetch all URLs concurrently.
- Relied on `gather(...)` preserving input order, so the returned result list matches the input URL order.

Testing strategy:
- Started with integration-style tests against a real local development server.
- Covered:
  - single successful response
  - preserved input order
  - normal handling of `404` and `500`
  - unreachable endpoint behavior
  - mixed response batches
  - concurrent execution via delayed endpoints
  - empty input
  - timeout behavior
- Kept the suite focused on externally observable behavior rather than internal implementation details.
