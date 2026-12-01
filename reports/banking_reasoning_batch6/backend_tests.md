# Backend Test Results

Summary: **485 passed, 1 warning in 4896.72s (1:21:36)** (zero failures).

Command: `python -m pytest tests -q` with process-only `DATABASE_URL` pointing at `127.0.0.1:5432/ssc_prep`. The only warning is a pre-existing Starlette/httpx deprecation notice in `fastapi/testclient.py`.

```
........................................................................ [ 14%]
........................................................................ [ 29%]
........................................................................ [ 44%]
........................................................................ [ 59%]
........................................................................ [ 74%]
........................................................................ [ 89%]
.....................................................                    [100%]
============================== warnings summary ===============================
.venv\lib\site-packages\fastapi\testclient.py:1
  C:\Users\shikh\Desktop\ssc-prep-platform\backend\.venv\lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
485 passed, 1 warning in 4896.72s (1:21:36)
```
