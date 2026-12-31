"""Read-only HTTP for the store pipeline: GET only, one allowed host per client, no secrets in errors.

Loyverse access tokens have no read-only scope, so "read-only" is guaranteed here, in code:
the client refuses to build anything but a GET to its own host.
"""
from __future__ import annotations

import json
import os
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from storelib import StoreError

PROXY_PLACEHOLDER = 'proxy-injected'   # cloud sessions: the agent proxy replaces this with the saved credential


class ReadOnlyClient:
    def __init__(self, base: str, headers=None, *, opener=None, sleep=time.sleep, attempts=6, timeout=60):
        parts = urllib.parse.urlsplit(base)
        if parts.scheme != 'https' or not parts.hostname:
            raise ValueError(f'base must be an https URL: {base}')
        self.base = base.rstrip('/')
        self.host = parts.hostname
        self.headers = dict(headers or {})
        self.opener = opener or urllib.request.urlopen
        self.sleep = sleep
        self.attempts = attempts
        self.timeout = timeout
        self.requests = 0

    def url(self, path: str, params=None) -> str:
        if not path.startswith('/') or '//' in path or '..' in path:
            raise ValueError(f'bad API path: {path!r}')
        u = self.base + path + ('?' + urllib.parse.urlencode(params) if params else '')
        if urllib.parse.urlsplit(u).hostname != self.host:
            raise ValueError('refusing a request to another host')
        return u

    def get(self, path: str, params=None):
        """Return (parsed JSON, response headers)."""
        url = self.url(path, params)
        req = urllib.request.Request(url, headers=self.headers, method='GET')
        assert req.get_method() == 'GET'
        last = None
        for attempt in range(self.attempts):
            self.requests += 1
            try:
                with self.opener(req, timeout=self.timeout) as r:
                    return json.load(r), dict(r.headers)
            except urllib.error.HTTPError as e:
                if e.code in (401, 403):
                    raise StoreError(f'{self.host} refused the request (HTTP {e.code}): the token is missing, wrong or revoked', 3)
                if e.code == 429 or e.code >= 500:
                    last = f'HTTP {e.code}'
                    self.sleep(_retry_after(e, attempt))
                    continue
                raise StoreError(f'{self.host} answered HTTP {e.code} for {path}', 1)
            except urllib.error.URLError as e:
                reason = str(getattr(e, 'reason', e))
                if 'Tunnel connection failed' in reason or '403' in reason:
                    raise StoreError(f'the network proxy blocked {self.host} ({reason}); allow this host in the environment', 4)
                last = reason
                if attempt < self.attempts - 1:
                    self.sleep(min(2 ** attempt, 30))
                    continue
                raise StoreError(f'cannot reach {self.host}: {reason}', 4)
            except (TimeoutError, ConnectionError, OSError) as e:
                last = type(e).__name__
                if attempt < self.attempts - 1:
                    self.sleep(min(2 ** attempt, 30))
                    continue
                raise StoreError(f'cannot reach {self.host}: {last}', 4)
        raise StoreError(f'{self.host} kept failing for {path} ({last}) after {self.attempts} attempts', 4)


def _retry_after(err, attempt):
    try:
        v = int(err.headers.get('Retry-After', ''))
        return max(1, min(v, 60))
    except (TypeError, ValueError, AttributeError):
        return min(2 ** attempt, 30)


def is_cloud_session() -> bool:
    return os.environ.get('CLAUDE_CODE_REMOTE', '').lower() == 'true'


def resolve_token(auth: str) -> str:
    """'env': LOYVERSE_TOKEN must be set. 'proxy': send a placeholder the cloud proxy replaces.
    'auto': env if set, else proxy in a cloud session, else exit 2."""
    tok = os.environ.get('LOYVERSE_TOKEN', '').strip()
    if auth == 'env' or (auth == 'auto' and tok):
        if not tok:
            raise StoreError('LOYVERSE_TOKEN is not set on this computer', 2)
        return tok
    if auth == 'proxy' or (auth == 'auto' and is_cloud_session()):
        return PROXY_PLACEHOLDER
    raise StoreError('no Loyverse token: set LOYVERSE_TOKEN on this computer, or save a credential for api.loyverse.com in the cloud environment', 2)


class Snapshot:
    """Write a dated raw-data folder atomically: files go to .<name>.partial/, then one rename."""

    def __init__(self, final_dir: Path):
        self.final = Path(final_dir)
        self.partial = self.final.parent / f'.{self.final.name}.partial'

    def __enter__(self):
        if self.partial.exists():
            shutil.rmtree(self.partial)
        self.partial.mkdir(parents=True)
        return self

    def path(self, name):
        return self.partial / name

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            shutil.rmtree(self.partial, ignore_errors=True)
            return False
        old = self.final.parent / f'.{self.final.name}.old'
        if old.exists():
            shutil.rmtree(old)
        if self.final.exists():
            os.replace(self.final, old)
        os.replace(self.partial, self.final)
        shutil.rmtree(old, ignore_errors=True)
        return False
