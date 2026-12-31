# Reference observations

There are 12 requests. Three server errors affect POST /checkout (two 502 responses and one 500). One /missing request has status 404, which is not included in the server-error count. The checkout requests later include a 200 response; that observation alone does not prove that a fault was fixed.

The total recorded duration is 1346 ms; the arithmetic mean is 112.166... ms. The fixture supplies no internal traces, deployment history or dependency health. A root cause cannot be determined from these rows alone.

Regression checks should cover the supplied input, an empty file, a malformed row, a missing file and a path containing spaces. Keep the source fixture unchanged and produce derived evidence separately.
