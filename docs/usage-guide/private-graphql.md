# Private GraphQL & doc_id endpoints

Instagram is migrating off the legacy `query_hash` / `query_id` GraphQL
scheme onto a `doc_id`-based mobile GraphQL surface
(`i.instagram.com/graphql/query`) and onto a parallel public-host
PolarisProfilePageContentQuery family
(`www.instagram.com/graphql/query/`).

aiograpi exposes both as **base helpers** (so you can call any registered
query) and as **named convenience wrappers** (`user_info_v2_gql`,
`private_graphql_followers_list`, etc.).

## When to use what

| Scenario | Method |
|---|---|
| Profile by `user_id`, logged-in friendly | `Client.user_info_v2_gql(user_id)` |
| Profile by `username`, logged-in friendly | `Client.user_info_by_username_v2_gql(username)` |
| Streamed profile envelope by `user_id` | `Client.user_stream_by_id_v1(user_id)` |
| Streamed profile envelope by `username` | `Client.user_stream_by_username_v1(username)` |
| Flat (merged) profile dict by `user_id` | `Client.user_stream_by_id_flat(user_id)` |
| Flat (merged) profile dict by `username` | `Client.user_stream_by_username_flat(username)` |
| Web-scraper-style profile via private host | `Client.user_web_profile_info_v1(username)` |
| "Suggested for you" convenience wrapper | `Client.user_suggested_profiles(user_id, expand_suggestion=False)` |
| "Suggested" profiles by user_id (chaining) | `Client.chaining(user_id)` |
| Suggested-profile expanded details | `Client.fetch_suggestion_details(user_id, chained_ids)` |
| Similar businesses by user's category | `Client.discover_recommended_accounts_for_category_v1(user_id)` |
| Related profiles via legacy GraphQL `edge_chaining`, reusing the saved session when available | `Client.user_related_profiles_gql(user_id)` |
| HEAD a public URL (resolve short-link redirects without body) | `Client.public_head(url, follow_redirects=False)` |
| Audio/track clips-pivot stream | `Client.track_stream_info_by_id(track_id, max_id="")` |
| Media info via discover/media_metadata fallback | `Client.media_info_v2(media_id)` |
| Lightweight offensive-comment check (raw payload) | `Client.media_check_offensive_comment_v2(media_id, comment)` |
| Followers list (mobile-app surface) | `Client.private_graphql_followers_list(user_id, rank_token, order=None)` |
| Followers list typed helper (mobile-app surface) | `Client.user_followers_private_gql(user_id, amount=0, rank_token=None, order=None)` |
| Following list (mobile-app surface) | `Client.private_graphql_following_list(user_id, rank_token, order=None)` |
| Profile reels stream | `Client.private_graphql_clips_profile(target_user_id)` |
| Direct inbox tray digest | `Client.private_graphql_inbox_tray_for_user(user_id)` |
| Realtime region hints | `Client.private_graphql_realtime_region_hint()` |
| Top audio trends categories | `Client.private_graphql_top_audio_trends_eligible_categories()` |
| Memories pog (story memories pog in home tray) | `Client.private_graphql_memories_pog()` |
| Mark inbox tray as seen | `Client.private_graphql_update_inbox_tray_last_seen()` |
| Account search in the web search box | `Client.web_search_users(query)` |
| Search keyword typeahead | `Client.fbsearch_keyword_typeahead(query)` |
| Search typeahead stream | `Client.fbsearch_typeahead_stream(query)` |
| Typeahead users (flattened) | `Client.fbsearch_typehead(query)` |
| Top media search | `Client.media_search(query, amount=27)` |
| First page of mobile Top GraphQL media search | `Client.media_search_top_gql(query, amount=0)` |
| Paginated mobile Top GraphQL media search | `Client.media_search_top_gql_chunk(query, cursor=None)` |
| Generic SERP fetch (top / user / clips / popular) | `Client.fbsearch_item(item_id, search_surface, query)` |
| Accounts SERP (v2) | `Client.fbsearch_accounts_v2(query, page_token=None)` |
| Reels SERP (v2) | `Client.fbsearch_reels_v2(query, reels_max_id=None, rank_token=None)` |
| Top blended SERP (v2) | `Client.fbsearch_topsearch_v2(query, next_max_id=None, reels_max_id=None, rank_token=None)` |
| Per-user feed stream | `Client.feed_user_stream_item(item_id)` |
| Bulk comments digest | `Client.media_comment_infos(media_ids)` |

All of the above are convenience wrappers around two primitives:

- `Client.public_doc_id_graphql_request(doc_id, variables)` — public host (`www.instagram.com/graphql/query/`). Non-LSD requests use the existing iPhone Instagram-app `User-Agent` by default; configure `public_graphql_user_agent` or set it to `None` to follow the web UA. `include_lsd=True` uses the web UA. See [User-Agent configuration](public-transport.md#user-agent-configuration) for per-call overrides and saved settings. The helper forwards logged-in cookies (`sessionid`, `ds_user_id`) so doc_ids that need authenticated context still work.
- `Client.private_graphql_query_request(friendly_name, root_field_name, variables, client_doc_id)`
   — mobile host (`i.instagram.com/graphql/query`). Uses the
  authenticated `self.private` session so all standard mobile
  headers/cookies apply.

## Using the named wrappers

```python
from aiograpi import Client

cl = Client()
await cl.login(USERNAME, PASSWORD, verification_code="123456")

# v2 GraphQL profile fetch — preferred over user_info_by_username_gql
# when you're logged in (the legacy api/v1/users/web_profile_info/
# endpoint is increasingly flaky for authenticated callers).
user = await cl.user_info_by_username_v2_gql("instagram")
print(user.username, user.pk, user.follower_count)

# Followers via the mobile-app GraphQL surface. rank_token is a UUID
# that IG generates per follow-list session.
import uuid
rank_token = str(uuid.uuid4())
data = await cl.private_graphql_followers_list(
    user_id="25025320",
    rank_token=rank_token,
    order="date_followed_latest",
)
# Returns the raw GraphQL envelope: {"data": {...}, "status": "ok", ...}.
# Schema is large and varies — pick what you need from data["data"].

users = await cl.user_followers_private_gql(
    user_id="25025320",
    amount=50,
    rank_token=rank_token,
    order="date_followed_latest",
)

# Search typeahead
hits = await cl.fbsearch_keyword_typeahead("python")
for hit in hits["list"]:
    print(hit.get("title") or hit.get("user", {}).get("username"))

# v2 SERP endpoints — same surfaces the IG app uses for the Top /
# Accounts / Reels tabs. Return raw payloads (users / items /
# pagination tokens) — caller decides what to extract.
top = await cl.fbsearch_topsearch_v2("python")
accounts = await cl.fbsearch_accounts_v2("python")
reels = await cl.fbsearch_reels_v2("python")
media_hits = await cl.media_search("python", amount=3)
top_media_hits = await cl.media_search_top_gql("python", amount=3)

# Pagination: pass the cursor from the previous response back in.
more_accounts = await cl.fbsearch_accounts_v2(
    "python", page_token=accounts.get("next_page_token")
)
```

Top GraphQL pagination returns media and an opaque cursor. Pass the cursor with the same query and authenticated session. A page can be empty when more pages are available. Stop when the cursor is `None`.

```python
medias, cursor = await cl.media_search_top_gql_chunk("python")
while cursor is not None:
    page, cursor = await cl.media_search_top_gql_chunk("python", cursor)
    medias.extend(page)
```

`media_search()` raises `PrivateError` when the response omits `media_grid`, returns `null`, or has a malformed grid or sections payload. A valid empty grid still returns `[]`. The exception also propagates on later pages instead of returning partial results. Repeated pagination cursor pairs stop further requests. These checks do not guarantee that Instagram will return search results.

If `media_search()` fails with `Missing media_grid in fbsearch/top_serp response`, use `media_search_top_gql()` for the first page of mobile Top search. To paginate, start a separate search with `media_search_top_gql_chunk(query, cursor=None)`. The original REST response is tracked in [instagrapi #2961](https://github.com/subzeroid/instagrapi/issues/2961).

### Web account search

With an authenticated session loaded, fetch account suggestions as `UserShort` objects. A blank query raises `ValueError`.

```python
accounts = await cl.web_search_users("python")
```

### When legacy web search returns HTTP 404

`web_search_topsearch()` uses the legacy `i.instagram.com/api/v1/web/search/topsearch/` route. That route can return HTTP 404. `web_search_topsearch_hashtags()` calls the same helper. See [instagrapi #2994](https://github.com/subzeroid/instagrapi/issues/2994) for the observed responses.

Use `fbsearch_topsearch_flat()` to retrieve accounts and hashtags together. It returns a flat list of raw entries.

```python
entries = await cl.fbsearch_topsearch_flat("python")
accounts = [entry["user"] for entry in entries if "user" in entry]
hashtags = [entry["hashtag"] for entry in entries if "hashtag" in entry]
```

Use `web_search_users()` for typed web accounts, `search_hashtags()` for typed hashtags, and `fbsearch_places()` for mobile place search. See the [Location guide](location.md) for place lookup details.

## Calling unwrapped doc_ids directly

Prefer `user_short_gql()` or `user_info_v2_gql()` for typed profile results. Both use the current web profile query and its required Relay variables; `user_info_by_username_v2_gql()` resolves a username before using the same query.

When calling a captured `doc_id` directly, supply all variables required by that query:

```python
# Public host (PolarisProfilePageContentQuery family)
data = await cl.public_doc_id_graphql_request(
    doc_id="28036671149327607",  # PolarisProfilePageContentQuery
    variables={
        "id": "25025320",
        "render_surface": "PROFILE",
        "enable_integrity_filters": True,
        "__relay_internal__pv__PolarisCannesGuardianExperienceEnabledrelayprovider": True,
        "__relay_internal__pv__PolarisCASB976ProfileEnabledrelayprovider": False,
        "__relay_internal__pv__PolarisWebSchoolsEnabledrelayprovider": False,
        "__relay_internal__pv__PolarisRepostsConsumptionEnabledrelayprovider": False,
        "__relay_internal__pv__PolarisShortDramaEnabledrelayprovider": False,
    },
)
user_data = data["user"]

# Mobile host (XDT-prefixed root fields)
result = await cl.private_graphql_query_request(
    friendly_name="MyCustomQuery",
    root_field_name="xdt_my_custom_root",
    variables={"some_id": "123"},
    client_doc_id="123456789012345678901234567890",
)
```

## doc_id rotation

**IG rotates registered queries.** A `doc_id` that worked today may stop
working tomorrow without notice — the server just returns HTTP 400.
Every named wrapper ships a default `client_doc_id` captured from a
working mobile-app session, but you can override per-call:

```python
await cl.private_graphql_followers_list(
    user_id="25025320",
    rank_token=rank_token,
    order="date_followed_latest",
    client_doc_id="<freshly captured doc_id>",
)
```

If a wrapper starts failing with HTTP 400, the first thing to try is
re-capturing the `doc_id` against a current Instagram-app build (Charles
+ a rooted device, or an mitm proxy on a simulator).

## Streaming responses

Some doc_ids — notably `ClipsProfileQuery` — have a `should_stream_response`
/ `use_stream` / `use_defer` / `stream_use_customized_batch` family of
flags that, when `True`, make IG return a multi-document NDJSON envelope
(`{...}\n{...}\n{...}`). aiograpi's wrappers default these to `False` so
the response is a single JSON that `response.json()` can parse:

```python
# Default — single-JSON, easy to parse:
data = await cl.private_graphql_clips_profile(target_user_id="25025320")
clips = data["data"]["xdt_user_clips_graphql"]["edges"]

# Raw stream — you parse it yourself from response.text:
# (would need to subclass and pass should_stream_response=True in
# variables, then read self.last_response.text and split on document
# boundaries.)
```

## Exception handling

Both primitives map HTTP failure modes onto the canonical
[`aiograpi.exceptions`](../exceptions.md) hierarchy. Wrap calls in the
exception clauses you'd use anywhere else:

```python
from aiograpi.exceptions import (
    ClientBadRequestError,        # 400 — usually stale doc_id
    ClientUnauthorizedError,      # 401 — session expired
    ClientForbiddenError,         # 403 — endpoint requires login or geo
    ClientThrottledError,         # 429 — rate-limited
    UserNotFound,                 # for user_info_*_v2_gql when the
                                  #   target doesn't exist
    ClientGraphqlError,           # GraphQL-level error in the response
                                  #   body (status != "ok" or no "data")
)

try:
    user = await cl.user_info_by_username_v2_gql("missing_user")
except UserNotFound:
    # IG returned a valid response but no matching user.
    pass
except ClientBadRequestError:
    # Most often: a rotated doc_id. Re-capture from a current app build.
    pass
except ClientGraphqlError as e:
    # The endpoint returned a structured GraphQL error.
    print("GraphQL error:", e)
```

## How this maps to upstream and prior art

- **`public_doc_id_graphql_request`** is the aiograpi equivalent of
  instaloader's `InstaloaderContext.doc_id_graphql_query` (introduced in
  instaloader 4.13, see PR
  [#2652](https://github.com/instaloader/instaloader/pull/2652) — the
  "Fix obtaining Profiles when logged in" fix that aiograpi 0.5.0
  ported).
- **`private_graphql_query_request`** mirrors the wrapper pattern from
  the `chapi` client. The 13 chapi-ported methods landed in aiograpi
  0.6.0; live-verified in 0.6.2 / 0.6.4.
- The default `client_doc_id` values for FollowersList, FollowingList,
  ClipsProfileQuery, and InboxTrayRequestForUser are captures from
  chapi's reference invocations.

See the [Migration Guide](../migration.md) for the breaking changes
that led to these methods, and the
[CHANGELOG](https://github.com/subzeroid/aiograpi/blob/main/CHANGELOG.md)
for per-release detail.
