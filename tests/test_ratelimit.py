import time

from app.security.ratelimit import RateLimiter


def test_allows_until_limit():
    limiter = RateLimiter(limit=2)
    assert limiter.check("1.2.3.4")[0] is True
    assert limiter.check("1.2.3.4")[0] is True
    allowed, remaining, retry_after = limiter.check("1.2.3.4")
    assert allowed is False
    assert remaining == 0
    assert retry_after >= 1


def test_isolated_per_key():
    limiter = RateLimiter(limit=1)
    assert limiter.check("a")[0] is True
    assert limiter.check("b")[0] is True
    assert limiter.check("a")[0] is False


def test_zero_limit_disables():
    limiter = RateLimiter(limit=0)
    for _ in range(50):
        assert limiter.check("x")[0] is True


def test_window_expiry():
    limiter = RateLimiter(limit=1, window_seconds=1)
    assert limiter.check("k")[0] is True
    assert limiter.check("k")[0] is False
    time.sleep(1.05)
    assert limiter.check("k")[0] is True


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS  {name}")
            except AssertionError as exc:  # noqa: PERF203
                failures += 1
                print(f"FAIL  {name}: {exc}")
    print(f"\n{'ok' if not failures else f'{failures} failed'}")
    raise SystemExit(1 if failures else 0)
