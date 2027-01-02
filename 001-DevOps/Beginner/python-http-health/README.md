# Build a Local HTTP Health Check with Python

Follow the guide at https://www.veriqtapress.com/projects/work/python-http-health/

Requirements: Python 3.10 or newer; no third-party packages. Copy the starter files into your own exercise directory. In one terminal run `python3 service.py`. In another run `python3 check_health.py`.

The server listens on loopback only. Stop it with Ctrl+C. Use `--port` if 8765 is occupied, then give the matching URL to the checker. This example server is not a production deployment server.

The checker expects HTTP 200 and a JSON object whose `status` is `ok`. It reports 0 for a matching response, 1 for an HTTP/body-contract failure, and 2 for a rejected target or request/decoding failure. Requests have a timeout and a bounded response read. A request timeout is not a guarantee of an exact wall-clock deadline for every possible network condition.

`/health` returns 200 with the expected body, `/unhealthy` returns 503, and `/invalid` returns 200 with a different JSON body. Other paths return 404. These fixtures demonstrate why checking the process or status alone is insufficient for the stated response contract. They do not prove end-to-end application or dependency health.

Run `python3 tests/verify.py` from this project directory. The tests start a local service on an OS-assigned port and terminate it afterward. The timeout case is mocked; the other response cases use real local HTTP requests.

[More beginner DevOps projects](../README.md) · [DevOps collection](../../README.md)


## Check your working copy

When using a separate practice directory, pass its implementation to the checks shown in the website guide. The tests then exercise your copy rather than silently checking the reference implementation.
