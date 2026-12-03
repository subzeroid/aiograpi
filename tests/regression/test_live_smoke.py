# Value: protects=operation-bound recommendation diagnostics without weakening the live gate;
# fails_when=HTTP evidence is lost or stale, saved stages collapse, or denials pass;
# why_new=existing smoke coverage cannot distinguish the observed failures; seam=none
import importlib.util
import io
import os
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs, urlsplit

import httpx

from aiograpi import Client
from aiograpi.exceptions import UnknownError
from aiograpi.types import UserShort


def _load_live_smoke_module():
    smoke_path = Path(__file__).resolve().parents[1] / "live" / "smoke.py"
    spec = importlib.util.spec_from_file_location("aiograpi_live_smoke", smoke_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeLiveClient:
    user_id = "1"
    sessionid = "1%3Asession"
    proxy = None
    username = "example"
    password = "password"

    def dump_settings(self, path):
        Path(path).write_text("{}")
        return True

    def load_settings(self, path):
        return {}

    async def login(self, username, password):
        self.username = username
        self.password = password
        await self.account_info()
        return True

    async def login_by_sessionid(self, sessionid):
        self.sessionid = sessionid
        return True

    async def account_info(self):
        return types.SimpleNamespace(pk=self.user_id)

    async def get_timeline_feed(self, reason="cold_start_fetch"):
        return {"reason": reason}

    async def user_info_by_username_gql(self, username):
        raise RuntimeError("429 Too Many Requests")

    async def user_info_by_username_v1(self, username):
        return types.SimpleNamespace(username=username, pk="25025320")

    async def user_info_by_username_v2_gql(self, username):
        raise AssertionError("public web GraphQL helper must not be a required check")

    async def user_short_gql(self, user_id):
        raise AssertionError("public web GraphQL helper must not be a required check")

    async def user_info_by_username(self, username):
        return types.SimpleNamespace(username=username, pk="25025320")

    async def user_info(self, user_id):
        return types.SimpleNamespace(username="instagram", pk=str(user_id))

    async def username_from_user_id(self, user_id):
        return "instagram"

    async def hashtag_info_v1(self, name):
        return types.SimpleNamespace(name=name)

    async def clip_info_for_creation(self):
        return {"clips": True}

    async def direct_search(self, query):
        return [types.SimpleNamespace(username=query)]

    async def user_medias_v1(self, user_id, amount=0):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]

    async def user_medias_gql(self, user_id, amount=0):
        raise AssertionError("public web GraphQL helper must not be a required check")

    async def user_medias(self, user_id, amount=0):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]

    async def user_medias_paginated(self, user_id, amount=0):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)], None

    async def user_followers(self, user_id, amount=0, use_cache=True):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]

    async def user_followers_v1(self, user_id, amount=0, use_cache=True):
        return [
            types.SimpleNamespace(
                pk=str(i),
                is_verified=False,
                latest_reel_media=1710000000 + i,
                has_anonymous_profile_picture=False,
            )
            for i in range(amount)
        ]

    async def fbsearch_suggested_profiles(self, user_id):
        return [UserShort(pk="2", username="suggested", stories=[])]

    async def user_following(self, user_id, amount=0, use_cache=True):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]

    async def user_stories(self, user_id, amount=0):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]

    async def user_highlights(self, user_id, amount=0):
        return [types.SimpleNamespace(pk=str(i)) for i in range(amount)]


class _LoginClient:
    user_id = "1"

    def __init__(self, delay=0):
        self.delay = delay
        self.proxy = None

    def set_settings(self, settings):
        self.settings = settings

    def set_proxy(self, proxy):
        self.proxy = proxy

    def totp_generate_code(self, seed):
        return "123456"

    async def login(self, **kwargs):
        if self.delay:
            import asyncio

            await asyncio.sleep(self.delay)
        return True


class LiveSmokeRegressionTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_primary_recommendation_denial_retains_its_transport_status(self):
        smoke = _load_live_smoke_module()
        for extra in ({}, {"response": {}, "code": 503}):
            with self.subTest(extra=extra):
                client = Client(private_transport="requests", settings={"request_timeout": 0})
                client._user_id = 1
                requests = []

                def handle(request):
                    requests.append(request)
                    return httpx.Response(
                        400, json={"status": "fail", "message": "Not eligible for chaining.", **extra}
                    )

                await client.private._close()
                client.private._client = httpx.AsyncClient(transport=httpx.MockTransport(handle))
                reports = []
                try:
                    passed = await smoke._check_fbsearch_suggested_profiles(client, [], reports.append)
                finally:
                    await client.private._close()

                self.assertFalse(passed)
                self.assertEqual(len(requests), 1)
                self.assertEqual(requests[0].method, "GET")
                self.assertEqual(requests[0].url.path, "/api/v1/fbsearch/accounts_recs/")
                self.assertEqual(requests[0].url.params["target_user_id"], "25025320")
                self.assertIn(
                    "REQ fbsearch_suggested_profiles primary: UnknownError HTTP 400 reason=not_eligible_for_chaining",
                    reports,
                )

    async def test_primary_diagnostics_reject_unrelated_or_suppressed_http_context(self):
        smoke = _load_live_smoke_module()
        url = "https://i.instagram.com/api/v1/fbsearch/accounts_recs/?target_user_id=25025320"
        cases = [
            (url, "GET", "explicit", " HTTP 400"),
            (url, "GET", "suppressed", ""),
            (url, "GET", "different_cause", ""),
            (url.replace("i.instagram.com", "example.test"), "GET", "implicit", ""),
            (url.replace("accounts_recs/", "other/"), "GET", "implicit", ""),
            (url.replace("25025320", "999"), "GET", "implicit", ""),
            (url.replace("https:", "http:"), "GET", "implicit", ""),
            (url + "&target_user_id=25025320", "GET", "implicit", ""),
            (url.split("?")[0], "GET", "implicit", ""),
            (url, "POST", "implicit", ""),
            (url, "GET", "missing_request", ""),
            (url, "GET", "different_request", ""),
        ]
        for request_url, method, mode, status in cases:
            with self.subTest(mode=mode, method=method, url=request_url):
                request = httpx.Request(method, request_url)
                response = httpx.Response(400, request=None if mode == "missing_request" else request)
                if mode == "different_request":
                    response.request = httpx.Request(method, request_url)
                transport_error = httpx.HTTPStatusError("secret-transport-body", request=request, response=response)
                try:
                    raise transport_error
                except httpx.HTTPStatusError:
                    try:
                        if mode == "suppressed":
                            raise UnknownError("Not eligible for chaining.") from None
                        if mode == "different_cause":
                            raise UnknownError("Not eligible for chaining.") from RuntimeError("secret-cause")
                        if mode == "explicit":
                            raise UnknownError("Not eligible for chaining.") from transport_error
                        raise UnknownError("Not eligible for chaining.")
                    except UnknownError as error:
                        failure = error
                primary = _FakeLiveClient()
                primary.last_response = httpx.Response(429, request=httpx.Request("GET", url))
                primary.fbsearch_suggested_profiles = AsyncMock(side_effect=failure)
                reports = []

                passed = await smoke._check_fbsearch_suggested_profiles(primary, [], reports.append)

                self.assertFalse(passed)
                self.assertIn(
                    f"REQ fbsearch_suggested_profiles primary: UnknownError{status} reason=not_eligible_for_chaining",
                    reports,
                )
                self.assertNotIn("secret", " ".join(reports))
                if not status:
                    self.assertNotIn("HTTP", " ".join(reports))

    async def test_saved_failures_identify_the_stage_and_preserve_attempt_bounds(self):
        smoke = _load_live_smoke_module()
        for stage in ("profile_control", "recommendations"):
            with self.subTest(stage=stage):
                primary = _FakeLiveClient()
                primary.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("secret-primary"))
                alternates = []
                for _ in range(3):
                    alternate = _FakeLiveClient()
                    alternate.user_info_v1 = AsyncMock(return_value=types.SimpleNamespace(pk="25025320"))
                    alternate.fbsearch_suggested_profiles = AsyncMock(
                        side_effect=UnknownError("Not eligible for chaining.")
                    )
                    if stage == "profile_control":
                        alternate.user_info_v1.side_effect = UnknownError("Not eligible for chaining.")
                    alternate.last_response = httpx.Response(503)
                    for name in ("private", "public", "graphql"):
                        setattr(alternate, name, types.SimpleNamespace(_close=AsyncMock()))
                    alternates.append(alternate)
                reports = []
                accounts = [{"username": f"saved-{index}", "client_settings": {}} for index in range(3)]

                with patch.object(smoke, "Client", side_effect=alternates) as factory:
                    passed = await smoke._check_fbsearch_suggested_profiles(primary, accounts, reports.append)

                self.assertFalse(passed)
                self.assertEqual(factory.call_count, 2)
                for index, alternate in enumerate(alternates[:2], 1):
                    self.assertIn(
                        f"REQ fbsearch_suggested_profiles saved acc{index} {stage}: UnknownError reason=not_eligible_for_chaining",
                        reports,
                    )
                    self.assertEqual(alternate.fbsearch_suggested_profiles.await_count, int(stage == "recommendations"))
                    for name in ("private", "public", "graphql"):
                        getattr(alternate, name)._close.assert_awaited_once()
                self.assertIn("REQ fbsearch_suggested_profiles FAIL: no successful account", reports)
                self.assertNotIn("HTTP", " ".join(reports))
                self.assertNotIn("secret", " ".join(reports))

    async def test_saved_session_setup_failure_is_distinct_and_sanitized(self):
        smoke = _load_live_smoke_module()
        primary = _FakeLiveClient()
        primary.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("secret-primary"))
        reports = []
        with patch.object(smoke, "Client", side_effect=RuntimeError("secret-settings")):
            passed = await smoke._check_fbsearch_suggested_profiles(
                primary, [{"username": "saved", "client_settings": {}}], reports.append
            )

        self.assertFalse(passed)
        self.assertIn("REQ fbsearch_suggested_profiles saved acc1 session_setup: RuntimeError", reports)
        self.assertNotIn("secret", " ".join(reports))

    async def test_saved_transport_denials_keep_the_status_of_the_failed_stage(self):
        smoke = _load_live_smoke_module()
        for stage, endpoint in [
            ("profile_control", "users/25025320/info/"),
            ("recommendations", "fbsearch/accounts_recs/"),
        ]:
            with self.subTest(stage=stage):
                primary = _FakeLiveClient()
                primary.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("secret-primary"))
                alternate = Client(private_transport="requests", settings={"request_timeout": 0})
                alternate.authorization_data = {"ds_user_id": "1", "sessionid": "synthetic-session"}
                if stage == "recommendations":
                    alternate.user_info_v1 = AsyncMock(return_value=types.SimpleNamespace(pk="25025320"))
                requests = []

                def handle(request):
                    requests.append(request)
                    return httpx.Response(400, json={"status": "fail", "message": "Not eligible for chaining."})

                await alternate.private._close()
                alternate.private._client = httpx.AsyncClient(transport=httpx.MockTransport(handle))
                reports = []
                with patch.object(smoke, "Client", return_value=alternate):
                    passed = await smoke._check_fbsearch_suggested_profiles(
                        primary, [{"username": "saved", "client_settings": {}}], reports.append
                    )

                self.assertFalse(passed)
                self.assertEqual(len(requests), 1)
                self.assertEqual(requests[0].url.path, f"/api/v1/{endpoint}")
                self.assertIn(
                    f"REQ fbsearch_suggested_profiles saved acc1 {stage}: UnknownError HTTP 400 reason=not_eligible_for_chaining",
                    reports,
                )

    def test_error_summary_labels_only_the_exact_known_eligibility_denial(self):
        smoke = _load_live_smoke_module()
        for response, expected in [
            (None, "UnknownError reason=not_eligible_for_chaining"),
            (
                types.SimpleNamespace(status_code=400),
                "UnknownError HTTP 400 reason=not_eligible_for_chaining",
            ),
        ]:
            with self.subTest(has_response=response is not None):
                exc = UnknownError("Not eligible for chaining.", response=response)
                self.assertEqual(smoke._error_summary(exc), expected)

    def test_error_summary_withholds_other_messages_and_untrusted_fields(self):
        smoke = _load_live_smoke_module()
        for exc, expected in [
            (UnknownError("Not eligible for chaining"), "UnknownError"),
            (UnknownError("Not eligible for chaining. secret-account"), "UnknownError"),
            (RuntimeError("Not eligible for chaining."), "RuntimeError"),
            (
                UnknownError(
                    "secret-account secret-password secret-session https://example.test/private",
                    error_type="secret-error-type",
                    response=types.SimpleNamespace(status_code=400),
                ),
                "UnknownError HTTP 400",
            ),
        ]:
            with self.subTest(expected=expected):
                self.assertEqual(smoke._error_summary(exc), expected)

    async def test_known_eligibility_denial_still_fails_the_required_check(self):
        smoke = _load_live_smoke_module()
        primary = _FakeLiveClient()
        primary.fbsearch_suggested_profiles = AsyncMock(side_effect=UnknownError("Not eligible for chaining."))
        reports = []

        passed = await smoke._check_fbsearch_suggested_profiles(primary, [], reports.append)

        self.assertFalse(passed)
        primary.fbsearch_suggested_profiles.assert_awaited_once_with("25025320")
        self.assertIn(
            "REQ fbsearch_suggested_profiles primary: UnknownError reason=not_eligible_for_chaining",
            reports,
        )
        self.assertIn("REQ fbsearch_suggested_profiles FAIL: no successful account", reports)

    async def test_fresh_smoke_login_uses_supported_app_without_changing_device(self):
        from copy import deepcopy

        from aiograpi import Client, config

        smoke = _load_live_smoke_module()
        settings = {
            "device_settings": {
                **config.DEVICE_SETTINGS,
                "app_version": "410.0.0.53.71",
                "version_code": "410000000",
                "model": "SM-G991B",
            },
            "uuids": {
                "uuid": "11111111-1111-4111-8111-111111111111",
                "phone_id": "22222222-2222-4222-8222-222222222222",
                "android_device_id": "android-0123456789abcdef",
            },
        }
        settings["device_settings"].pop("bloks_versioning_id", None)
        account = {
            "username": "example",
            "password": "password",
            "client_settings": settings,
            "proxy": "http://proxy.example.test:8080",
        }
        original = deepcopy(account)
        reports = []
        with (
            patch.object(Client, "bloks_caa_login", new=AsyncMock(return_value={"logged_in": True})) as caa,
            patch.object(Client, "login_flow", new=AsyncMock()),
        ):
            client = await smoke._login_first_usable([account], report=reports.append)

        self.assertIsNotNone(client)
        caa.assert_awaited_once_with(verification_code="")
        expected_app = config.APP_SETTINGS[config.DEFAULT_APP_VERSION]
        for key in ("app_version", "version_code", "bloks_versioning_id"):
            self.assertEqual(client.device_settings[key], expected_app[key])
        for key, value in settings["device_settings"].items():
            if key not in ("app_version", "version_code", "bloks_versioning_id"):
                self.assertEqual(client.device_settings[key], value)
        for key, value in settings["uuids"].items():
            self.assertEqual(client.get_settings()["uuids"][key], value)
        self.assertEqual(client.proxy, account["proxy"])
        self.assertEqual(account, original)
        self.assertEqual(reports, ["LOGIN_OK acc1"])

    async def test_legacy_live_account_helper_reuses_saved_session_before_relogin(self):
        from tests import legacy

        client = _LoginClient()
        account = {
            "username": "example",
            "password": "password",
            "client_settings": {"totp_seed": "seed", "authorization_data": {"ds_user_id": "1"}},
            "proxy": "",
            "user_id": "1",
        }

        with (
            patch.object(legacy, "Client", return_value=client),
            patch.object(legacy, "login_with_timeout", new=AsyncMock()) as login,
        ):
            result = await legacy.ClientPrivateTestCase.client_from_test_account(None, account)

        self.assertIs(result, client)
        login.assert_awaited_once_with(
            client,
            username="example",
            password="password",
            verification_code="123456",
        )

    async def test_fetch_accounts_overrides_existing_default_count(self):
        smoke = _load_live_smoke_module()
        captured = {}

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self):
                return b"[]"

        def fake_urlopen(req, context=None):
            captured["url"] = req.full_url
            return FakeResponse()

        with (
            patch.dict(os.environ, {"TEST_ACCOUNTS_KEY": ""}),
            patch.object(smoke.urllib.request, "urlopen", side_effect=fake_urlopen),
        ):
            await smoke._fetch_accounts("https://example.test/accounts?count=1&token=abc")

        query = parse_qs(urlsplit(captured["url"]).query)
        self.assertEqual(query["count"], ["10"])
        self.assertEqual(query["token"], ["abc"])

    async def test_keyed_provider_request(self):
        smoke = _load_live_smoke_module()
        requests = []
        client_factory = httpx.AsyncClient

        def respond(request):
            requests.append(request)
            return httpx.Response(200, json=[{"fixture": True}])

        def client(**kwargs):
            return client_factory(transport=httpx.MockTransport(respond), **kwargs)

        with (
            patch.dict(os.environ, {"TEST_ACCOUNTS_KEY": "fixture-key"}),
            patch.object(smoke.httpx, "AsyncClient", client),
        ):
            result = await smoke._fetch_smoke_accounts("https://example.test/accounts?count=20&region=eu")
            with self.assertRaises(ValueError):
                await smoke._fetch_smoke_accounts("http://example.test/accounts")

        self.assertEqual(result, [{"fixture": True}])
        (request,) = requests
        self.assertEqual(request.headers["x-bapi-key"], "fixture-key")
        self.assertEqual(str(request.url), "https://example.test/accounts?count=1&region=eu")

    async def test_keyed_provider_rejects_redirects_and_unexpected_account_counts(self):
        smoke = _load_live_smoke_module()
        client_factory = httpx.AsyncClient
        for response, error in (
            (httpx.Response(302, headers={"Location": "https://other.test/accounts"}), httpx.HTTPStatusError),
            (httpx.Response(200, json=[{}, {}]), ValueError),
            (httpx.Response(200, json=[]), ValueError),
        ):
            requests = []

            def respond(request):
                requests.append(request)
                return response

            with (
                patch.dict(os.environ, {"TEST_ACCOUNTS_KEY": "fixture-key"}),
                patch.object(
                    smoke.httpx, "AsyncClient", return_value=client_factory(transport=httpx.MockTransport(respond))
                ),
                self.assertRaises(error),
            ):
                await smoke._fetch_smoke_accounts("https://example.test/accounts")
            self.assertEqual(len(requests), 1)

    def test_direct_script_execution_imports_checkout_package(self):
        repo_root = Path(__file__).resolve().parents[2]
        smoke_path = repo_root / "tests" / "live" / "smoke.py"
        script = f"""
import os
import runpy
import sys

repo_root = {str(repo_root)!r}
smoke_path = {str(smoke_path)!r}
sys.path = [str({str(smoke_path.parent)!r})] + [
    path for path in sys.path if path not in ("", repo_root)
]
os.environ.pop("TEST_ACCOUNTS_URL", None)
module_globals = runpy.run_path(smoke_path, run_name="aiograpi_live_smoke_test")
print(module_globals["Client"].__module__)
print(sys.modules["aiograpi"].__file__)
"""
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=repo_root,
            env=env,
            text=True,
            capture_output=True,
            check=True,
        )

        self.assertIn(str(repo_root / "aiograpi"), result.stdout)

    async def test_anonymous_public_lookup_throttle_does_not_fail_smoke(self):
        smoke = _load_live_smoke_module()
        fake_logged_client = _FakeLiveClient()

        with patch.dict(os.environ, {"TEST_ACCOUNTS_URL": "https://example.test/accounts"}):
            with patch.object(smoke, "Client", side_effect=lambda *args, **kwargs: _FakeLiveClient()):
                with patch.object(smoke, "_fetch_smoke_accounts", AsyncMock(return_value=[{"username": "example"}])):
                    with patch.object(smoke, "_login_first_usable", AsyncMock(return_value=fake_logged_client)):
                        status = await smoke.main()

        self.assertEqual(status, 0)

    async def test_login_first_usable_tries_next_account_after_login_timeout(self):
        smoke = _load_live_smoke_module()
        slow_client = _LoginClient(delay=1)
        fast_client = _LoginClient()
        accounts = [
            {
                "username": "slow",
                "password": "password",
                "client_settings": {},
                "proxy": "",
                "user_id": "1",
            },
            {
                "username": "fast",
                "password": "password",
                "client_settings": {},
                "proxy": "",
                "user_id": "2",
            },
        ]

        with patch.dict(os.environ, {"AIOGRAPI_TEST_LOGIN_TIMEOUT": "0.01"}):
            with patch.object(smoke, "Client", side_effect=[slow_client, fast_client]):
                import asyncio

                result = await asyncio.wait_for(smoke._login_first_usable(accounts), timeout=0.2)

        self.assertIs(result, fast_client)

    async def test_required_smoke_uses_private_first_high_level_paths(self):
        smoke = _load_live_smoke_module()
        fake_logged_client = _FakeLiveClient()

        with patch.dict(os.environ, {"TEST_ACCOUNTS_URL": "https://example.test/accounts"}):
            with patch.object(smoke, "Client", side_effect=lambda *args, **kwargs: _FakeLiveClient()):
                with patch.object(smoke, "_fetch_smoke_accounts", AsyncMock(return_value=[{"username": "example"}])):
                    with patch.object(smoke, "_login_first_usable", AsyncMock(return_value=fake_logged_client)):
                        with patch("sys.stdout", new=io.StringIO()) as output:
                            status = await smoke.main()

        self.assertEqual(status, 0, output.getvalue())
        smoke_output = output.getvalue()
        for required_name in [
            "saved_session_login",
            "user_info_by_username",
            "user_info",
            "username_from_user_id",
            "user_medias",
            "user_medias_paginated",
            "user_followers_extended_fields",
            "fbsearch_suggested_profiles",
            "user_following",
            "user_stories",
            "user_highlights",
        ]:
            self.assertIn(f"REQ {required_name}:", smoke_output)
        for public_name in [
            "private_v2_gql",
            "user_short_gql",
            "user_medias_gql",
        ]:
            self.assertNotIn(f"REQ {public_name}:", smoke_output)
        self.assertNotIn("AttributeError", smoke_output)

    async def test_fbsearch_required_check_uses_another_saved_account_after_primary_error(self):
        smoke = _load_live_smoke_module()
        primary = _FakeLiveClient()
        primary.username = "first"
        primary.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("secret response"))
        alternate = _FakeLiveClient()
        alternate.sessionid = "saved-session"
        alternate.private = types.SimpleNamespace(_close=AsyncMock())
        alternate.public = types.SimpleNamespace(_close=AsyncMock())
        alternate.graphql = types.SimpleNamespace(_close=AsyncMock())
        alternate.user_info_v1 = AsyncMock(return_value=types.SimpleNamespace(pk="25025320"))
        alternate.fbsearch_suggested_profiles = AsyncMock(
            return_value=[UserShort(pk="2", username="suggested", stories=[])]
        )
        reports = []
        accounts = [
            {"username": "first", "client_settings": {"authorization_data": {"sessionid": "first"}}},
            {
                "username": "second",
                "client_settings": {"authorization_data": {"sessionid": "saved-session"}},
                "proxy": "http://secret-proxy",
            },
        ]

        with patch.object(smoke, "Client", return_value=alternate) as client_factory:
            passed = await smoke._check_fbsearch_suggested_profiles(primary, accounts, reports.append)

        self.assertTrue(passed)
        client_factory.assert_called_once_with(settings=accounts[1]["client_settings"], proxy="http://secret-proxy")
        primary.fbsearch_suggested_profiles.assert_awaited_once_with("25025320")
        alternate.fbsearch_suggested_profiles.assert_awaited_once_with("25025320")
        for session in (alternate.private, alternate.public, alternate.graphql):
            session._close.assert_awaited_once()
        self.assertIn("REQ fbsearch_suggested_profiles primary: RuntimeError", reports)
        self.assertTrue(any("REQ fbsearch_suggested_profiles: len=1" in line for line in reports))
        self.assertNotIn("secret", " ".join(reports))

    async def test_fbsearch_required_check_fails_when_all_saved_accounts_fail(self):
        smoke = _load_live_smoke_module()
        primary = _FakeLiveClient()
        primary.username = "first"
        primary.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("primary secret"))
        alternate = _FakeLiveClient()
        alternate.sessionid = "saved-session"
        alternate.user_info_v1 = AsyncMock(return_value=types.SimpleNamespace(pk="25025320"))
        alternate.fbsearch_suggested_profiles = AsyncMock(side_effect=RuntimeError("alternate secret"))
        reports = []
        accounts = [
            {"username": "first", "client_settings": {}},
            {"username": "second", "client_settings": {"authorization_data": {"sessionid": "saved-session"}}},
        ]

        with patch.object(smoke, "Client", return_value=alternate):
            passed = await smoke._check_fbsearch_suggested_profiles(primary, accounts, reports.append)

        self.assertFalse(passed)
        self.assertIn("REQ fbsearch_suggested_profiles FAIL: no successful account", reports)
        self.assertNotIn("secret", " ".join(reports))
