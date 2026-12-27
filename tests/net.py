"""Downloads with retries, so a busy server does not fail the build."""
import time, urllib.error, urllib.request


def get(url, tries=6):
    req = urllib.request.Request(url, headers={'User-Agent': 'OneBlockPointBlank-CI'})
    for n in range(1, tries + 1):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, OSError) as e:
            code = getattr(e, 'code', None)
            if n == tries or (code and code < 500 and code != 429):
                raise
            print(f'{e}: retrying {url}', flush=True)
            time.sleep(2 ** n)
