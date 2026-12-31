"""Check the teaching service response, with bounded reads and a timeout."""
import argparse
import json
import urllib.error
import urllib.parse
import urllib.request


def check(url, timeout=2.0):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', 'localhost'):
        return 2, 'INVALID TARGET: use the local HTTP teaching service.'
    if parsed.username or parsed.password or parsed.fragment:
        return 2, 'INVALID TARGET: credentials and fragments are not supported.'
    # Do not follow redirects to other destinations, or use an environment proxy.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with opener.open(url, timeout=timeout) as response:
            body = response.read(4097)
            if response.status != 200 or len(body) > 4096:
                return 1, f'UNHEALTHY http={response.status}'
            payload = json.loads(body.decode('utf-8'))
            if not isinstance(payload, dict) or payload.get('status') != 'ok':
                return 1, 'UNHEALTHY: response does not match the health contract.'
            return 0, 'HEALTHY http=200 status=ok'
    except urllib.error.HTTPError as error:
        error.close()
        return 1, f'UNHEALTHY http={error.code}'
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, UnicodeError):
        return 2, 'UNREACHABLE OR INVALID RESPONSE: inspect the service and target.'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', default='http://127.0.0.1:8765/health')
    parser.add_argument('--timeout', type=float, default=2.0)
    args = parser.parse_args()
    if not 0 < args.timeout <= 10:
        parser.error('--timeout must be greater than zero and at most 10 seconds')
    code, message = check(args.url, args.timeout)
    print(message)
    raise SystemExit(code)
