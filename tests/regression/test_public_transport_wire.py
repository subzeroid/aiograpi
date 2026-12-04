"""Exercise the optional public adapter with real loopback response bodies."""

import asyncio
import gzip
import json
import threading
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from aiograpi import Client

BODY = '{"status":"ok","title":"café"}'.encode()
PAYLOAD = {"status": "ok", "title": "café"}


@pytest.fixture(scope="module")
def public_server():
    class Handler(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.send_response(302 if self.path == "/redirect" else 200)
            if self.path == "/redirect":
                self.send_header("Location", "/cookies")
                self.send_header("Set-Cookie", "fixture=hello; Path=/")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self):
            if self.path == "/cookies" or self.path.startswith("http://fixture.invalid/"):
                body = json.dumps({"cookies": self.headers.get("Cookie"), "path": self.path}).encode()
                self.send_response(200)
                self.send_header("Set-Cookie", "next_cookie=1; Path=/")
                self.send_header("Content-Disposition", 'inline; filename="меню.pdf"'.encode().decode("latin-1"))
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == "/browser-headers":
                body = json.dumps({"browser_headers": "Sec-Fetch-Mode" in self.headers}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            body = BODY
            encoding = self.path.removeprefix("/")
            if encoding == "gzip":
                body = gzip.compress(body)
            elif encoding == "deflate":
                body = zlib.compress(body)
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if encoding != "plain":
                self.send_header("Content-Encoding", encoding)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join(timeout=5)


@pytest.mark.parametrize("encoding", ["plain", "gzip", "deflate"])
@pytest.mark.parametrize("stream", [False, True], ids=["buffered", "streamed"])
def test_public_curl_reads_response_body(public_server, encoding, stream):
    async def check():
        client = Client(public_transport="curl")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            response = await client.public.get(f"{public_server}/{encoding}", stream=stream, timeout=5)
            try:
                assert response.status_code == 200
                if stream:
                    assert not response._content_consumed
                    body = await asyncio.to_thread(lambda: b"".join(response.iter_content(chunk_size=7)))
                    assert body == BODY
                else:
                    assert response.content == BODY
                    assert response.json() == PAYLOAD
            finally:
                response.close()

    asyncio.run(check())


@pytest.mark.parametrize("encoding", ["plain", "gzip", "deflate"])
def test_public_curl_request_decodes_json(public_server, encoding):
    async def check():
        client = Client(public_transport="curl")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            payload = await client.public_request(f"{public_server}/{encoding}", return_json=True, retries_count=1)
            assert payload == PAYLOAD

    asyncio.run(check())


def test_public_curl_sends_browser_headers(public_server):
    async def check():
        client = Client(public_transport="curl")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            payload = await client.public_request(f"{public_server}/browser-headers", return_json=True, retries_count=1)
            assert payload == {"browser_headers": True}

    asyncio.run(check())


def test_public_curl_browser_alias_sends_browser_headers(public_server):
    async def check():
        client = Client(public_transport="curl", public_transport_impersonate="chrome")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            payload = await client.public_request(f"{public_server}/browser-headers", return_json=True, retries_count=1)
            assert payload == {"browser_headers": True}

    asyncio.run(check())


def test_cookies_head_redirect_and_header_bytes(public_server):
    async def check():
        client = Client(public_transport="curl")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            assert (await client.public_head(public_server + "/redirect")).status_code == 302
            assert (await client.public_head(public_server + "/redirect", follow_redirects=True)).status_code == 200
            for stream in (True, False):
                response = await client.public.get(public_server + "/cookies", stream=stream, timeout=5)
                try:
                    assert "fixture=hello" in response.json()["cookies"]
                    assert (
                        response.headers["Content-Disposition"].encode("latin-1")
                        == 'inline; filename="меню.pdf"'.encode()
                    )
                    assert client.public.cookies_dict()["next_cookie"] == "1"
                finally:
                    response.close()

    asyncio.run(check())


def test_public_proxy_routes_request(public_server):
    async def check():
        client = Client(public_transport="curl")
        client.public.trust_env = False
        async with client.public, client.private, client.graphql:
            for stream in (False, True):
                response = await client.public.get(
                    "http://fixture.invalid/routed", proxy=public_server, stream=stream, timeout=5
                )
                try:
                    assert response.json()["path"] == "http://fixture.invalid/routed"
                finally:
                    response.close()

    asyncio.run(check())
