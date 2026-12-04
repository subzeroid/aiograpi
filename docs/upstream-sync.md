# Upstream sync policy

`aiograpi` is the async port of `instagrapi`. Package versions remain independent, but every sync release records the `instagrapi` tag it has been ported through.

The current recorded upstream synchronization baseline is:

```text
instagrapi 3.2.26
```

In aiograpi 2.1.0, the optional [uTLS transport](usage-guide/utls.md) ports the strict native TLS/HTTP2 engine, verified source installer and HTTP/2 peer validation from instagrapi 3.1.0 through an asynchronous HTTPX boundary. Curl remains the default. The documentation Git identity correction was already ported, including aiograpi's tag-push fallback.

Aiograpi 2.1.25 tracks instagrapi 3.2.26 and includes the SDK-owned public curl adapter.

Aiograpi 2.1.24 tracks instagrapi 3.2.25 and recovers matching place identities after a legacy location search returns HTTP 404.

The review of instagrapi 3.2.24 required no runtime change. The upstream [email signup fix](https://github.com/subzeroid/instagrapi/pull/2992) removes an extra JSON decode step. Aiograpi already returned the decoded eligibility response.

Aiograpi 2.1.23 records synchronization through instagrapi 3.2.23 and includes the sanitized USDID registration diagnostic.

Aiograpi 2.1.22 records synchronization through instagrapi 3.2.22 and preserves web story location stickers that omit the location name.

Aiograpi 2.1.21 records synchronization through instagrapi 3.2.21 and adds optional playback progress to `clip_seen()`.

Aiograpi 2.1.20 records synchronization through instagrapi 3.2.20 and keeps carousels in Top GraphQL search when individual user tags have invalid coordinates.

Aiograpi 2.1.19 records synchronization through instagrapi 3.2.19 and adds `web_search_users()` for typed web account search.

Aiograpi 2.1.18 records synchronization through instagrapi 3.2.18 and adds `media_search_top_gql_chunk()` for mobile Top GraphQL pagination.

Aiograpi 2.1.17 records synchronization through instagrapi 3.2.17 and adds `media_search_top_gql()` for typed media from the first page of the mobile Top GraphQL search.

Aiograpi 2.1.16 records synchronization through instagrapi 3.2.16 and retains the initial CAA evidence when legacy fallback fails. Its diagnostic exports a shareable summary.

Instagrapi 3.2.15's linked additional-profile feature was ported from aiograpi 2.1.15, so no additional async runtime port is needed. The shared parser is identical; async transport options and cancellation-safe cleanup remain native to aiograpi. The synchronous release documents unsuccessful live creation attempts; this does not replace the separate async validation evidence.

Aiograpi 2.1.15 originally shipped the linked additional-profile creation flow while recording the instagrapi 3.2.14 baseline. `create_secondary_account()` returns a separate session while retaining the main client.

Aiograpi 2.1.14 records synchronization through instagrapi 3.2.14. Awaited `create_note()` uses the text-only Inbox Tray GraphQL operation to preserve emoji, with the existing audience argument and typed `Note` return.

Aiograpi 2.1.13 records synchronization through instagrapi 3.2.13. Music Note creation now includes the root-field and pando request headers while retaining the existing operation and payload.

Aiograpi 2.1.12 records synchronization through instagrapi 3.2.12. Awaited `direct_send()` shares one request-local navigation chain between the header and body and supports inbox attribution while retaining existing values and the historical default chain. This request-shape fix does not guarantee recovery from Direct restrictions.

Aiograpi 2.1.11 records synchronization through instagrapi 3.2.11. USDID key IDs derive from the public key without rotating saved identities. Awaited media search distinguishes malformed or missing grids from valid empty results and stops repeated cursors; server-side search availability is unchanged.

Aiograpi 2.1.10 records synchronization through instagrapi 3.2.10. Awaited `comment_likers_v1()` and `comment_likers()` use the private endpoint and return raw user dictionaries with optional amount truncation. Explicit GraphQL helpers and cursors remain unchanged.

Aiograpi 2.1.9 records synchronization through instagrapi 3.2.9. Awaited batched user stories use the modern XDT web GraphQL query with at most 25 IDs per request, per-user limits, normalized story media identifiers and independent owner objects.

Aiograpi 2.1.8 records synchronization through instagrapi 3.2.8. Awaited typed web stories use the modern GraphQL query with authenticated `fb_dtsg` bootstrap and normalized Story metadata. Saved sessions are injected into GraphQL requests and cleared on reset; private/default story routes and raw legacy helpers remain unchanged.

Aiograpi 2.1.7 records synchronization through instagrapi 3.2.7. Complete matching private location identity bypasses legacy name search during PK resolution and location serialization. Explicit provider sources and missing coordinates are preserved; name-only and incomplete-identity fallback remain separate.

Aiograpi 2.1.6 records synchronization through instagrapi 3.2.6. Authenticated collection reads stay on private/mobile or existing app GraphQL routes, failures propagate, and fallback cursors retain their endpoint. Public story batches preserve every response. Explicit legacy contracts and unvalidated location replacements remain separate.

Aiograpi 2.1.5 uses modern queries for automatic public profile lookups and direct public media retrieval, with private-first selection and caches preserved. It records synchronization through instagrapi 3.2.5. Query IDs remain unchanged; explicit legacy compatibility and operation-specific fallbacks remain available.

Aiograpi 2.1.4 isolates legacy web-profile request headers so later public requests retain their configured headers after success or failure. It records synchronization through instagrapi 3.2.4. Modern profile GraphQL methods and IDs are unchanged; this does not resolve legacy endpoint rate limits.

Aiograpi 2.1.3 ports the password encryption-key lookup to `launcher/sync/`. It reads response headers independently of JSON parsing, automatic timeout retries and challenge handling, and retains response diagnostics when keys are missing. Anonymous live key retrieval validates this lookup; it does not establish successful login. Dependency constraints and the Android pin are unchanged.

Aiograpi 2.1.2 allows Pydantic 2.14 on non-Android interpreters and records synchronization through instagrapi 3.2.2. Android retains the 2.12.5 pin; the matching native repost guidance and dependency metadata are already present.

Aiograpi 2.1.1 includes the standalone [async login diagnostic](usage-guide/login-migration.md#shareable-login-diagnostics) added in [#524](https://github.com/subzeroid/aiograpi/pull/524). It includes the exact error-dialog reference labels added upstream between 3.1.0 and 3.2.0; these references do not establish credential validity or login success. This release also reports unmeasured private bandwidth as `-1.000` speed and zero byte/time counters, preserving explicit request and upload header overrides.

The [instagrapi 3.1.0 to 3.2.0 review](https://github.com/subzeroid/instagrapi/compare/3.1.0...3.2.0) required no additional client runtime port: Python 3.11+, Pillow >=13,<14 and the strict runtime dependency audit already shipped in aiograpi 2.1.0. The maintenance review recorded the 3.2.0 baseline and aligned the test-only setuptools and Ruff pins without a separate package release. Aiograpi 2.1.1 records synchronization through instagrapi 3.2.1; the matching bandwidth fix and pinned PyPI publisher are already present.

Aiograpi 2.1.0 includes cookie-only session identity restoration and the documentation Git identity correction prepared for unpublished 2.0.23. Aiograpi 2.0.22 added compatible typed `needs_upgrade` errors while preserving the existing CAA fallback behavior. It does not establish recovery from CAA responses without a session. Aiograpi 2.0.21 added configurable and persistent public/non-LSD GraphQL User-Agent profiles while retaining existing route defaults. Aiograpi 2.0.20 preserves the disabled automatic challenge default, reports built-in prompt EOF as `ChallengeRequired`, accepts existing challenge callback metadata and awaits asynchronous generic exception hooks. Aiograpi 2.0.19 deduplicates follower/following iterators by user ID while preserving first-seen data and server order. Aiograpi 2.0.18 corrected the private header lifetime. The TLS 1.3 minimum, Android 449 profile with saved 448 support, authorization-header cleanup and CAA context-pairing correction shipped in 2.0.17. Earlier ports are shown below.

| instagrapi release | aiograpi release | Ported behavior |
| --- | --- | --- |
| 3.0.0 | 2.0.0 | CAA login and private `curl_cffi` HTTP/2 by default; explicit `login_legacy()` and saved transport choices remain supported. |
| 3.0.1 | 2.0.1 | Configured uploads return without a follow-up `qe/expose/` request. |
| 3.0.2 | 2.0.2 | Current Reels response parsing, amount limits, cursor progress, and string media-ID stop markers. |
| 3.0.3 | 2.0.3 | Private GraphQL follow-list fallback and typed errors when Instagram explicitly requests CAA-to-legacy fallback. |
| 3.0.4 | 2.0.4 | FBNS authentication survives settings round trips; this fix originated in aiograpi. |
| 3.0.5 | 2.0.5 | Updated private GraphQL follower/following document IDs. |
| 3.0.6–3.0.7 | 2.0.6 | Current Reels configure payloads, story rich text, upload-status and video-resource helpers, and the default Android `448.0.0.0.20` profile. |
| 3.0.8 | 2.0.7 | Per-client caches and Highlights amount limits. |
| 3.0.0 (omitted fallback from #2792) | 2.0.8 | Retry legacy `needs_upgrade` errors through CAA, forwarding the verification code and preserving the original error and diagnostics if CAA returns no session. |
| 3.0.9 | 2.0.8 | Separate HTTP helper timeouts from request pacing. |
| 3.0.10 | 2.0.9 | Normalize nullable media crosspost and coauthor fields; retain the existing typed CAA fallback errors. |
| 3.0.11 | 2.0.10 | Reuse the saved session for related profiles and update the shared web profile query, variables, and short-profile headers. |
| 3.0.12 | 2.0.11 | Require curl-adapter 1.2.3 for optional public curl response-body compatibility with urllib3 2.8. |
| 3.0.13 | 2.0.12 | Normalize carousel resource IDs in app profile timeline responses before extraction. |
| 3.0.14 | 2.0.13 | Restore the optional public curl media-info PostRoot query; the instagrapi login diagnostic helper change is sync-only. |
| 3.0.15 | 2.0.14 | Extract literal CAA profile-code contexts from nested static server parameters while preserving operand positions. |
| 3.0.16 | 2.0.15 | Normalize raw Highlight owners before validation, preserving relationship values and story order. |
| 3.0.17 | Not applicable | The requests-response HTTP-status fix and per-attempt login diagnostic helper are sync-specific; native async responses already preserve HTTP status. |
| 3.0.18 | 2.0.17 (prepared in unpublished 2.0.16) | Pair CAA two-step contexts with their parameter keys, preserve scalar positions, and match exact quoted app references. |
| 3.0.19 | 2.0.17 | Clear stale account routing and claim headers on authorization reset while preserving device identity and valid-session reuse. |
| 3.0.20 | 2.0.17 | Use the native Android 449 profile, retain saved 448 settings, and preserve the existing CAA login payload. |
| 3.0.21 | 2.0.17 | Require TLS 1.3 for private curl requests while retaining hybrid/classical groups and HTTP/2. The original standalone diagnostic and development-tool changes were outside that runtime port. |
| 3.0.22 | 2.0.18 | Reuse one runtime Pigeon ID per client, omit fabricated SALT defaults, and preserve explicit header overrides. Documentation service links and app-profile guidance are sync-specific. |
| 3.0.23 | 2.0.19 | Follower/following iterators yield unique user IDs and count unique users toward `amount`, preserving first-seen data and server order. |
| 3.0.24 | 2.0.20 | Compatible challenge handling controls and actionable built-in prompt EOF errors; async callback metadata and awaited generic hooks retain the disabled automatic handling default. |
| 3.0.25 | 2.0.21 | Configurable independent/shared public and non-LSD GraphQL User-Agent profiles, settings persistence and case-insensitive per-call overrides; existing defaults retained. |
| 3.0.26 | 2.0.22 | Typed HTTP 400 `needs_upgrade` errors with existing `UnknownError` compatibility and CAA fallback behavior preserved. |
| 3.1.0 | 2.1.0 | Optional strict uTLS/native peer validation with explicit verified builds, HTTPX async deadlines, cancellation and draining shutdown; curl default retained. The standalone async diagnostic was added separately in #524 after this release. |
| 3.2.0 | Development main (package version 2.1.0) | Python 3.11+, Pillow >=13,<14 and the strict runtime dependency audit were already present; the async diagnostic includes the upstream error-dialog references. Update the recorded baseline and test-only tool pins without a new runtime port or package release. |
| 3.2.1 | 2.1.1 | Unmeasured-bandwidth defaults, standalone async login diagnostic, recorded upstream baseline and pinned PyPI publisher. |
| 3.2.2 | 2.1.2 | Pydantic 2.14 support on non-Android interpreters, the preserved Android 2.12.5 pin and matching native repost guidance. |
| 3.2.3 | 2.1.3 | Private launcher password-key retrieval with header-only error handling and sanitized async diagnostic coverage. |
| 3.2.4 | 2.1.4 | Request-scoped legacy web-profile headers on success and failure; existing modern profile methods and IDs preserved. |
| 3.2.5 | 2.1.5 | Modern automatic public profile and media routing with preserved private-first selection and caches. |
| 3.2.6 | 2.1.6 | Authenticated collection routing, preserved failures, endpoint-owned media cursors and complete public story batches. |
| 3.2.7 | 2.1.7 | Complete private location identity bypass with preserved provider precedence and nullable coordinates. |
| 3.2.8 | 2.1.8 | Typed modern web stories, authenticated GraphQL token bootstrap, saved-session injection and reset cleanup. |
| 3.2.9 | 2.1.9 | Modern batched user stories with 25-ID requests, per-user limits and normalized media identifiers. |
| 3.2.10 | 2.1.10 | Private comment-likers endpoint, awaited raw user dictionaries and optional amount truncation; explicit GraphQL helpers retained. |
| 3.2.11 | 2.1.11 | Public-key-derived USDID key IDs, explicit media-search grid errors and repeated-cursor termination. |
| 3.2.12 | 2.1.12 | Request-local Direct navigation header/body alignment, optional custom chains and inbox attribution; historical default chain retained. |
| 3.2.13 | 2.1.13 | Music Note root-field and pando request headers; existing operation and payload retained. |
| 3.2.14 | 2.1.14 | Text Note emoji preservation through Inbox Tray GraphQL; audience and typed return preserved. |
| 3.2.14 | 2.1.15 | Original release baseline, plus linked additional-profile creation with separate sessions. |
| 3.2.15 | main (after 2.1.15) | Reconciled the synchronous port of the existing additional-profile feature. |
| 3.2.16 | 2.1.16 | Preserve the initial CAA evidence after a failed legacy fallback, with a shareable diagnostic summary. |
| 3.2.17 | 2.1.17 | First-page mobile Top GraphQL media search and batched response updates. |
| 3.2.18 | 2.1.18 | Cursor-based mobile Top GraphQL media search. |
| 3.2.19 | 2.1.19 | Typed account results from the Instagram web search box. |

See the [login migration guide](usage-guide/login-migration.md) for the current defaults and compatibility options. From aiograpi 2.0.3, `login()` follows an explicit fallback instruction returned by Instagram; it does not retry every failed CAA login through the legacy endpoint.

The `login_legacy()` fix in 2.0.8 applies only to a `needs_upgrade` error, including differences in letter case or surrounding whitespace. Unrelated `UnknownError` responses still propagate directly, and typed CAA failures and async cancellation retain their existing behavior.

`aiograpi 1.0.x` established the SemVer async baseline through `instagrapi 2.7.17`, including Bloks login fallback
updates, backup-code 2FA, email and phone helper work, password reset helpers, album per-slide usertags, comment
pin/unpin endpoint fixes, username normalization, private GraphQL followers helpers, Story music upload helpers,
scheduled feed uploads, professional account conversion helpers, coauthor upload helpers, and the private media-info lookup fix for video
downloads.

`aiograpi 1.1.0` continues the mirror through `instagrapi 2.8.2`. It adds experimental async Realtime MQTT/MQTToT,
Direct message sync and lightweight Direct MQTT actions, async FBNS push MQTT with token registration and persisted
device-auth state, phone confirmation-code support, followed hashtag helpers, feed-media share-to-story, opaque Bloks
challenge context handling, and clearer Reel/clip upload failure details.

`aiograpi 1.2.x` continues the mirror through `instagrapi 2.8.19`. It adds Direct media share to existing threads, Direct message request privacy exceptions, private-first high-level user/media/story lookups for authenticated clients, sessionid username recovery via private profile stream, clear manual handling for Bloks redirect checkpoints, confirmed Reel Facebook destination normalization, hashtag private section fixes, private business contact field mapping, story metadata extraction, and private incomplete-read retry handling.

`aiograpi 1.3.0` continues the mirror through `instagrapi 2.9.0`. It adds the experimental modern CAA email signup flow via `signup_caa_email(...)`, the `graphql_www` Bloks app wrapper used by registration, and per-request private headers/domain routing so Bloks friendly names do not leak onto unrelated private requests.

`aiograpi 1.3.1` continues the baseline through `instagrapi 2.9.1` and adds the async `user_suggested_profiles(...)` convenience helper for composing chaining and expanded suggestion details.

`aiograpi 1.4.15` continues the baseline through `instagrapi 2.10.14` and adds async story poll voting via `story_poll_vote(...)` plus private `Story.polls` extraction for story poll sticker ids, questions, options, and vote state.

`aiograpi 1.5.0` continues the baseline through `instagrapi 2.11.0` and ports the `user_follow(...)` action-count/cache semantics fix so duplicate follow attempts return `False` when the relationship already exists or is pending.

`aiograpi 1.6.0` continues the baseline through `instagrapi 2.12.0` and ports typed preservation for v2-only `UserShort` fields in private GraphQL follow-list payloads, including `friendship_status` and normalized `latest_reel_media`.

`aiograpi 1.12.14` continues the baseline through `instagrapi 2.18.18`. Its HTTPX transport already exposes the final HTTP response directly, so exhausted `429` responses map to `ClientThrottledError` or `PleaseWaitFewMinutes` without leaking urllib3 retry errors or adding a second transport retry layer.

The `instagrapi` 2.18.19 transport port introduced optional native async private HTTP/2 through `curl_cffi` in aiograpi 1.12.15, preserving HTTPX request preparation, redirects and cookies. The private transport API, saved settings, guarded CAA/saved-session live tests and real TLS/HTTP2 CI coverage were mirrored; default login routing remained unchanged in that release. aiograpi 1.12.16 recorded the 2.18.20 TLS group update. The aiograpi 2.0.0 defaults supersede those earlier opt-in instructions.

## Release policy

- Use one `aiograpi` feature release for a large upstream sync.
- Keep patch releases for urgent fixes after that sync lands.
- Mention the upstream range in GitHub, PyPI, and Telegram release notes.

For the 2026-05 sync, the public releases are `aiograpi 0.9.0` and newer.
`aiograpi 0.9.0` synced through `instagrapi 2.5.18`, and subsequent `aiograpi 0.9.x` patch releases continued that baseline through `instagrapi 2.6.8`, plus targeted maintenance ports. `aiograpi 1.0.x` recorded the SemVer async baseline through `instagrapi 2.7.17`; `aiograpi 1.1.0` records the MQTT/FBNS baseline through `instagrapi 2.8.2`; `aiograpi 1.2.x` records the follow-up high-level/private-first, Reel Facebook destination, hashtag, metadata, and private incomplete-read retry baseline through `instagrapi 2.8.19`; `aiograpi 1.3.0` records the CAA signup baseline through `instagrapi 2.9.0`; `aiograpi 1.3.1` records the suggested-profiles helper baseline through `instagrapi 2.9.1`; `aiograpi 1.3.16` records the Reel mashup-info helper baseline through `instagrapi 2.9.16`; `aiograpi 1.3.17` records the bookmarked music helper baseline through `instagrapi 2.9.17`; `aiograpi 1.3.18` records the address book suggestions helper baseline through `instagrapi 2.9.18`; `aiograpi 1.3.19` records the typed address book helper baseline through `instagrapi 2.9.19`; `aiograpi 1.4.0` records the challenge api-path normalization baseline through `instagrapi 2.10.0`; `aiograpi 1.4.1` records the canonical track not-found baseline through `instagrapi 2.10.1`; `aiograpi 1.4.2` records the XDT sidecar media-info baseline through `instagrapi 2.10.2`; `aiograpi 1.4.3` records the account-edit exception mapping baseline through `instagrapi 2.10.3`; `aiograpi 1.4.4` records the `UserShort.stories` regression baseline through `instagrapi 2.10.4`; `aiograpi 1.4.5` records the typed suggested-profiles helper baseline through `instagrapi 2.10.5`; `aiograpi 1.4.6` records the collection cursor fallback regression baseline through `instagrapi 2.10.6`; `aiograpi 1.4.7` records the Windows thumbnail-handle upload cleanup baseline through `instagrapi 2.10.7`; `aiograpi 1.4.8` records the Bloks redirect challenge resume baseline through `instagrapi 2.10.8`; `aiograpi 1.4.9` records the coauthor upload helper baseline through `instagrapi 2.10.9`; `aiograpi 1.4.10` records the public comments helper baseline through `instagrapi 2.10.10`; `aiograpi 1.4.11` records the public-first photo download baseline through `instagrapi 2.10.11`; `aiograpi 1.4.12` keeps that baseline and fixes sessionless legacy signup requests in the async port; `aiograpi 1.4.13` records the Clips seen-state helper baseline through `instagrapi 2.10.12`; `aiograpi 1.4.14` records the Reel topics/upload auth baseline through `instagrapi 2.10.13`; `aiograpi 1.4.15` records the story poll vote baseline through `instagrapi 2.10.14`; `aiograpi 1.5.0` records the user-follow action-count/cache baseline through `instagrapi 2.11.0`; `aiograpi 1.6.0` records the v2 `UserShort` field preservation baseline through `instagrapi 2.12.0`.

## Porting rules

- Preserve the async public API.
- Convert `instagrapi` imports to `aiograpi`.
- Await network-bound methods such as `private_request`, `public_request`, and
  `public_graphql_request`.
- Keep pure helpers synchronous.
- Add or port regression tests before behavior changes when practical.
- Run Ruff, regression tests, docs build, and package build before tagging.

## Automated release tracking

The `Upstream Sync Tracker` workflow checks GitHub's latest stable `instagrapi` release every day at 06:17 UTC. It compares that tag with `__upstream_instagrapi_version__` and creates one durable sync issue when the upstream version is newer. Existing issues are matched by exact title across open and closed states, so a closed or superseded tracker is not recreated daily.

Maintainers can also run the workflow with an explicit tag through `workflow_dispatch` or send the existing `repository_dispatch` event with `event_type` `instagrapi_release` and `client_payload.tag` set to a stable three-component `X.Y.Z` tag, such as `2.18.19`. All modes record:

- previous `instagrapi` baseline;
- new `instagrapi` tag;
- compare URL;
- checklist of changed files and release-note items.

GitHub schedules are best-effort. They run from the default branch, can be delayed or dropped during high Actions load, and are disabled for public repositories after 60 days without repository activity. Manual dispatch can replace delayed or dropped scheduled runs. If GitHub disables the workflow after 60 days of inactivity, maintainers must first re-enable it in Actions or with `gh workflow enable upstream-sync.yml`, then dispatch it.
