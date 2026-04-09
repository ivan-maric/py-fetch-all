import time

from fetch_all import fetch_all_sync, fetch_all_threaded


BASE_URL = "http://127.0.0.1:8000"


def print_results(label, results, elapsed):
    print(label)
    for result in results:
        print(
            f"url={result.url} status_code={result.status_code} "
            f"body={result.body!r} error={result.error!r}"
        )
    print(f"Elapsed: {elapsed:.3f}s")
    print()


def main():
    urls = [
        f"{BASE_URL}/ok/1",
        f"{BASE_URL}/status/404",
        f"{BASE_URL}/error",
        f"{BASE_URL}/json/demo",
    ]
    delayed_urls = [
        f"{BASE_URL}/ok/1",
        f"{BASE_URL}/delay/300",
        f"{BASE_URL}/status/404",
        f"{BASE_URL}/error",
        f"{BASE_URL}/json/demo",
    ]

    # The script runs two batches:
    # - a tiny localhost batch dominated by overhead
    # - a second batch with actual waiting time, which is more meaningful for
    #   concurrency comparison
    #
    # The first batch has no delayed endpoint, so elapsed time there mostly
    # reflects per-approach overhead. It is not a meaningful general benchmark
    # of async versus threads.
    start = time.perf_counter()
    async_wrapped_results = fetch_all_sync(urls, timeout=1.0)
    async_wrapped_elapsed = time.perf_counter() - start

    start = time.perf_counter()
    threaded_results = fetch_all_threaded(urls, timeout=1.0)
    threaded_elapsed = time.perf_counter() - start

    print_results("Async implementation via sync wrapper:", async_wrapped_results, async_wrapped_elapsed)
    print_results("Threaded implementation:", threaded_results, threaded_elapsed)

    start = time.perf_counter()
    async_wrapped_results = fetch_all_sync(delayed_urls, timeout=1.0)
    async_wrapped_elapsed = time.perf_counter() - start

    start = time.perf_counter()
    threaded_results = fetch_all_threaded(delayed_urls, timeout=1.0)
    threaded_elapsed = time.perf_counter() - start

    print_results("Async implementation via sync wrapper with /delay/300:", async_wrapped_results, async_wrapped_elapsed)
    print_results("Threaded implementation with /delay/300:", threaded_results, threaded_elapsed)


if __name__ == "__main__":
    main()
