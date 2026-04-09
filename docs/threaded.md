We added a second `fetch_all` implementation based on threads:

- `fetch_all_threaded(urls, timeout=None, max_workers=None)`

Design:
- Kept the original async implementation unchanged.
- Implemented the threaded version in a separate module to keep concurrency strategies explicit.
- Reused the same `FetchResult` contract:
  - `url`
  - `status_code`
  - `body`
  - `error`

Implementation choice:
- Used `httpx.Client` for synchronous HTTP requests.
- Used `concurrent.futures.ThreadPoolExecutor` for concurrency.
- Submitted one task per URL and collected results in input order via the futures list.

Behavior:
- Preserves input order.
- Treats `4xx`/`5xx` as normal HTTP results.
- Maps transport-level failures to:
  - `status_code=None`
  - `body=None`
  - `error=<message>`
- Supports optional `timeout`.
- Supports optional `max_workers` to bound thread concurrency.

Reasoning:
- This version keeps the same external contract as the async one while using a different concurrency model.
- Threading is appropriate here because HTTP fetching is I/O-bound.
