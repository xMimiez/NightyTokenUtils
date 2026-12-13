# Token Utils V0.0.20 -multi-account session/presence manager for Nighty
# by Mime | <@957164619061932045>

# --- V0.0.20 ---
# - Updater version-verification before write (ported from VC Manager 5.3):
#   "Update Now" refuses to write unless the downloaded SCRIPT_VERSION equals
#   the version the update card announced ("Expected vX but GitHub served vY").
# - Account metadata export to CSV (formula-injection escaped) / JSON: Export
#   CSV / Export JSON buttons on the Token Management card (page 1) write
#   tokenutils_export_YYYYMMDD-HHMMSS.csv/.json to scripts/json/. Never
#   exports token values or session ids.

# --- V0.0.19 ---
# - Live Discord identity (ported from VC Manager): reads Nighty's own
#   bot.http user_agent / super_properties (browser_user_agent,
#   client_build_number) / curl_cffi impersonate target at runtime and keeps
#   the desktop profile (UA when Nighty runs an Electron UA, build number) and
#   web's build number current. Static profiles stay the fallback.
# - curl_cffi REST: direct REST calls (token verify, custom-status PATCH) go
#   through a curl_cffi AsyncSession impersonating Chrome (live target, then
#   chrome / chrome136 / chrome131 / chrome124), one persistent session per
#   account (own cookie jar). aiohttp fallback when curl_cffi is unavailable
#   or errors. Proxied calls and the gateway websocket are unchanged.
# - API v9 for REST and the gateway (?v=9&encoding=json). IDENTIFY sends
#   capabilities 30717, client_state.guild_versions and a persistent
#   per-account client_launch_id; desktop/web gateway handshakes send
#   Origin: https://discord.com.
# - New platform: VR (Discord VR on Quest, RN Android build 278014).
# - 1-click updater: the update card has "Update Now" - downloads the script,
#   checks its markers, newer version and syntax, backs the current file up
#   to json/tokenutils_v<ver>.py.bak and atomically replaces it.

# --- V0.0.18 ---
# - Custom status now sent BOTH ways, like the real Discord client: the settings
#   PATCH persists it AND the type-4 activity rides in live gateway presence
#   (IDENTIFY/op3) so other users actually see it rendered. Previously only the
#   PATCH was sent, so the status stored but never showed live to anyone.

# --- V0.0.17 ---
# - Fix: healthy tokens marked invalid when connecting through a proxy.
#   * Proxy connections never count identify-failure strikes or login
#     timeouts: Discord silently dropping/closing a flagged datacenter IP says
#     nothing about the token. Strikes only count on DIRECT connections.
#   * The 2nd-strike REST re-check (GET /users/@me) always goes DIRECT, so a
#     bad proxy can never frame a token as dead.
#   * A non-auth server close / drop / login timeout before READY through a
#     proxy marks that proxy invalid and rotates (auth-fatal 4004/4010-4014
#     still mark the token invalid, proxy or not).
# - Fix: tokens dying after a TLS profile change. The gateway session is now
#   kept, so the new TLS connection RESUMEs (op 6) instead of re-IDENTIFYing.
#   Platform changes still need a fresh IDENTIFY. Both now wait 4-7s between
#   closing the old connection and opening the new one (anti-abuse spacing).
# - "Set Status (all)" opens the full Set Status popup (emoji / custom emoji /
#   text, Clear, Save) and applies it to every account. The "Status (all)"
#   select applies online/idle/dnd to every account as soon as it changes.

# --- V0.0.16 ---
# - Dead tokens are now marked invalid deterministically instead of sitting on
#   "Reconnecting" forever:
#   * Server close codes are read again: aiohttp ends `async for` on CLOSE
#     without yielding it, so 4004 used to fall straight through to a
#     reconnect. The close code is now applied when the loop ends.
#   * Consecutive identify-failure counter: every connection that sent a fresh
#     IDENTIFY and ended without READY is a strike (reset on READY/RESUMED);
#     3 strikes = marked invalid.
#   * Mid-flight REST re-verify (GET /users/@me, the account's platform/TLS)
#     on the 2nd strike: a 401 marks the token invalid at once.
#   * A transport ERROR after login without READY counts toward the 3-strike
#     login limit (4004 racing a transport error).
#   * wake() refuses records already marked invalid.
#   * op 9 handler breaks cleanly; our own close is no longer read as Discord's.

# --- V0.0.15 ---
# - Page 2 polish: the page-1 buttons (Add Token / Add Multiple / Refresh) are
#   hidden while the Token Management card is on page 2. Done in JS with a
#   CSS display rule on their DOM nodes only; Nighty's `visible` flag is never
#   touched, so there is no Nighty re-render.
# - Removed the proxy list's own "1 / 1" counter and < > buttons (a second
#   page counter that also overlapped Add Proxy / Test All). The proxy list now
#   shows every proxy in one list.

# --- V0.0.14 ---
# - Fix: paging the Token Management card to page 2 showed "ERROR: The object
#   can not be found here." and no page-2 controls. The page switch toggled
#   Nighty's native `visible` flag at runtime, which made Nighty re-render the
#   card and trip over the CUI placeholders. Page-2 controls (Rotation select,
#   "Route accounts through proxies" switch, Add Proxy, Test All) are now HTML
#   inside the CUI proxy pager; the page switch is JS-only and never touches a
#   native element. The page-1 buttons stay visible (below the proxy manager
#   on page 2).

# --- V0.0.13 ---
# - Rotating proxy manager. The Token Management card is now paged (same
#   counter + < > chrome as the accounts table, top-right of the card):
#   page 1 = Add Token / Add Multiple / Refresh, page 2 = Rotating Proxies.
# - Proxy list (8 per page) with a Valid / Invalid / Unchecked tag and per-row
#   Test / Remove. "Add Proxy" bulk-adds one proxy per line
#   (http://[user:pass@]host:port, bare host:port, or host:port:user:pass),
#   deduped. "Test All" checks each proxy sequentially (0.3s apart) with an 8s
#   GET https://discord.com/api/v10/gateway through the proxy.
# - Rotation (Off / Round-robin / Random) + a "Route accounts through proxies"
#   switch, persisted in json/tokenutils_proxies.json. When on, every gateway
#   (re)connect and the REST calls (token verify, custom status) pick the next
#   valid proxy (tested-valid first, unchecked as fallback). A proxy that fails
#   with a connection/proxy error is marked Invalid and the attempt is retried
#   once with the next proxy (or direct when none is left). Off or no usable
#   proxy = direct connection, exactly as before.
# - Sticky per-account override: an account record's "proxy_id" (empty =
#   follow rotation) is honoured when the switch is on. No UI for it yet.

# --- V0.0.10 ---
# - Per-account platform changer, ported from VC Manager: each account can
#   identify as Desktop, Web or Mobile using VC Manager's exact real-client
#   profiles only (discord/1.0.9175 Electron desktop, Chrome 131 web,
#   Discord-Android/262205 mobile with a persistent per-account device_vendor_id).
#   No fake/made-up platforms (the Xbox/PS/VR/Android/iOS spoofing removed in
#   V0.0.2 is NOT back): these are the three genuine Discord clients, so tokens
#   survive. Changing a row's platform reconnects it fresh (a session cannot be
#   resumed across platforms - Discord invalidates it - so the session is cleared).
# - Per-account TLS fingerprint profiles: each account can present a distinct
#   JA3/JA4 fingerprint via a custom ssl.SSLContext (cipher-order variations:
#   Python default, Chrome-like, Safari-like, Firefox-like, Edge-like,
#   Android-like). The same profile is applied to the gateway websocket AND the
#   REST verify so both match per account. ALPN is pinned to http/1.1 only.
#   Changing a row's TLS profile reconnects it so the new fingerprint takes hold.
# - Rows now carry: Status select, Set Status, Platform select, TLS select,
#   Enable/Disable, details menu. Both new fields persist and default to
#   desktop/default for old records. Shown read-only in the account info modal.

# --- V0.0.11 ---
# - Custom status now applied via the real Discord settings API
#   (PATCH /users/@me/settings) instead of transient op3 activities. The old
#   op3 type-4 activity was accepted by the gateway but never persisted
#   (GET /users/@me/settings read back custom_status: null). The settings PATCH
#   persists server-side and no longer needs the gateway to be online.
# - Unicode emoji persist via emoji_name (verified live). Guild/custom emoji
#   send emoji_id + the raw emoji_name (the real client format); Discord gates
#   these behind Nitro and drops the emoji fields for non-Nitro accounts (the
#   text still sticks) - verified live against a usable guild emoji.
# - Presence activities are now always [] (custom status no longer rides in the
#   IDENTIFY/RESUME/status presence); the online/idle/dnd presence re-send stays.

# --- V0.0.12 ---
# - Update notice is now a non-modal bottom-right card (fixed div, not a
#   top-layer <dialog>/showModal), so it never covers or fights VC Manager's
#   centered update popup. No backdrop or focus trap; Escape or "Later" closes
#   it; only one card at a time; full-width at the bottom on narrow screens.
#   The render callback / Dismiss fallback is unchanged.

# --- V0.0.9 ---
# - Fix: on fresh installs the tab showed raw NTU::{...} placeholder text
#   instead of the custom cards. The UI bootstrap was sent before the webview
#   was ready, and the socket "connect" recovery hook was overwritten by other
#   connect handlers (python-socketio keeps only one per event).
# - The connect hook now uses the shared multi-listener socketio registry and
#   re-boots the custom UI once per new socket session.
# - Fallback: the idempotent UI bootstrap is re-sent every 5s for the first
#   2 minutes after load, then every 30s, so the tab heals even with no socket event.

# --- V0.0.8 ---
# - Custom status: the per-row "Set Status" button opens a popup with Emoji,
#   Custom Emoji (optional, overrides Emoji; accepts <:name:id>, <a:name:id>,
#   name:id or an emoji CDN link) and Status text. Save pushes it live through
#   gateway presence (op 3, activity type 4); Clear removes it.
# - The custom status is saved per account and rides in every IDENTIFY/RESUME
#   presence, so reconnects and online/idle/dnd changes keep it.
# - Rows show the account's custom status under the username.

# --- V0.0.7 ---
# - Status button now gives feedback: live op3 when online (toast "Status set"),
#   saved-and-deferred when offline (applies via the next IDENTIFY/RESUME presence).
# - Any 401/terminal gateway close (4004, 4010-4014) marks the token invalid
#   immediately: no reconnect attempts, no retry loop, row shows Token rejected.

# --- V0.0.6 ---
# - Fix: tokens dying on add. The V0.0.4 theory (REST verify + IDENTIFY
#   back-to-back trips anti-abuse) was wrong: VC Manager does exactly that and
#   its tokens survive. The real differences were in HOW the gateway connects.
#   Restored the REST pre-verify (GET /users/@me with build_discord_rest_headers,
#   its own 12s ClientSession) like VC Manager, so the row shows the real
#   username immediately on add and bot/primary tokens are rejected up front.
#   Gateway IDENTIFYs are now staggered 5.25s apart (was 0.5s) and the stagger
#   lock is released right after the wait instead of being held across the whole
#   websocket handshake. Handshake params aligned field-for-field with VC Manager.
#
# --- V0.0.5 ---
# - Fix: valid tokens were rejected as "not a Discord token". The syntax gate
#   is now lenient: any token of 30+ chars with three non-empty dot-separated
#   parts is accepted. The user id is still decoded from the first segment
#   when possible (any length, standard or URL-safe base64); when it cannot be
#   decoded the token is still added and the gateway IDENTIFY decides.
#
# --- V0.0.4 ---
# - Fix: adding a token no longer kills it. The add flows used to verify the
#   token with GET /users/@me and then IDENTIFY on the gateway a moment later;
#   two authentications back to back trip Discord's anti-abuse. Adding now
#   only checks the token's format (user id decoded from its first segment)
#   and the gateway IDENTIFY itself is the verification. READY fills in the
#   real username, display name and avatar. Refresh no longer calls the REST
#   API either; it re-syncs rows and reconnects dropped sessions.
# - Fix: deleting an account works on the first tap. The record is removed
#   from the JSON first and the session closes in the background. Also fixed
#   AccountSession.close() being indented outside the class (which hid
#   close/park/wake from the session object).
# - Fix: dead tokens no longer reconnect forever. A 401/403 gateway handshake
#   marks the token invalid, and three login timeouts in a row (Discord never
#   answers IDENTIFY/RESUME) do the same.
#
# --- V0.0.3 ---
# - Fix: tokens dying after disable/re-enable. Disabling now parks the
#   session (socket closed, session_id/sequence kept) and re-enabling
#   RESUMEs the gateway session (op 6) instead of sending a fresh
#   IDENTIFY — Discord's anti-abuse invalidates tokens that re-identify
#   in quick succession. Session ids persist across Nighty restarts, so
#   a reload resumes too.
#
# --- V0.0.2 ---
# - Removed platform spoofing (Android/iOS/Web/Xbox/PS/VR): Discord now detects
#   spoofed platforms and invalidates the tokens. Every session identifies as
#   the standard desktop client, matching VC Manager.
# - Per-row layout simplified: Account | Status | Controls.
# - "Set Status (all)" merges the old Apply-to-all (status-only now).
#
# --- V0.0.1 ---
# - Initial release.
# - Keep multiple Discord accounts online from one Nighty tab. Each saved token
#   opens its own gateway session (IDENTIFY op2, heartbeat op1, presence op3) and
#   reconnects on its own with exponential backoff and jitter.
# - Per-account status (online / idle / dnd), applied live through gateway
#   presence. "Set Status" and "Apply to all" write every account at once;
#   per-row controls override just that account afterwards.
# - Add one token or paste many at once. Every token is verified against
#   /users/@me before it is saved. Invalid tokens are flagged, never retried.
# - Display cards use CUI custom elements; every button, select and input a phone
#   has to tap is a native Nighty control. One stacked column, full-width cards.
# - Update notice: once per load, reads SCRIPT_VERSION from the project's main
#   branch and shows a non-modal bottom-right Later / Open repository card when a
#   newer version exists.
#   Nothing is downloaded or run. Raw tokens are never written to the log.

@nightyScript(
    name="Token Utils",
    author="Mime | <@957164619061932045>",
    description="Keep multiple accounts online with per-account status controls.",
    usage="UI tab: Token Utils"
)
def token_utils_script():
    """
    TOKEN UTILS
    -----------
    A multi-account session / presence manager for Nighty. Saved user tokens are
    kept online through their own Discord gateway sessions, each with an
    independent presence status. The whole tool lives in one custom
    Nighty tab ("Token Utils").

    Display cards are drawn with the CUI custom-element layer copied from the
    VC Manager script. Every interactive control is a native Nighty UI element so
    the tab stays usable on the mobile app.

    Secondary user tokens are stored locally in the Nighty scripts JSON directory.
    Keep that directory private. Tokens are never written to the Nighty console.
    """

    # Keep every import inside the Nighty entry point. Nighty gives scripts
    # separate global and local namespaces, which can hide module imports from
    # callbacks fired on worker threads.
    import asyncio
    import base64
    import csv
    import inspect
    import json
    import os
    import random
    import re
    import ssl
    import threading
    import time
    import uuid
    from datetime import datetime, timezone
    from html import escape as html_escape
    from pathlib import Path

    import aiohttp

    SCRIPT_VERSION = "0.0.20"
    PROJECT_URL = "https://github.com/xmimiez/NightyTokenUtils"
    VERSION_SOURCE = "https://raw.githubusercontent.com/xmimiez/NightyTokenUtils/main/tokenutils.py"
    # V0.0.19: API v9 (the version the real Discord clients use) for REST and
    # the gateway (?v=9&encoding=json).
    DISCORD_API_BASE = "https://discord.com/api/v9"
    GATEWAY_QUERY = "?v=9&encoding=json"

    LOG_PREFIX = "[Token Utils]"

    # ==================== RELOAD-SAFE RUNTIME ====================
    # Nighty replaces scripts in the same Python process. Cancel tasks and close
    # gateway sessions from the previous Token Utils load so old loops stop
    # updating the tab and old websockets do not linger.
    runtime_key = "_token_utils_runtime"
    previous_runtime = getattr(bot, runtime_key, None)
    previous_sessions = []
    if isinstance(previous_runtime, dict):
        previous_by_id = previous_runtime.get("sessions", {})
        if isinstance(previous_by_id, dict):
            previous_sessions = list(previous_by_id.values())
        for event_name, previous_listener in previous_runtime.get("listeners", ()):
            try:
                bot.remove_listener(previous_listener, event_name)
            except Exception as error:
                print(f"{LOG_PREFIX} Could not remove a stale {event_name} listener: {error}", type_="ERROR")
        for previous_task in list(previous_runtime.get("tasks", ())):
            try:
                if previous_task and not previous_task.done():
                    previous_loop = previous_task.get_loop() if hasattr(previous_task, "get_loop") else None
                    if previous_loop and previous_loop.is_running():
                        previous_loop.call_soon_threadsafe(previous_task.cancel)
                    else:
                        previous_task.cancel()
            except Exception as error:
                print(f"{LOG_PREFIX} Could not stop a stale task: {error}", type_="ERROR")

    runtime_state = {
        "tasks": set(),
        "sessions": {},
        "listeners": [],
        "backed_up_files": set(),
        "generation": uuid.uuid4().hex,
    }
    setattr(bot, runtime_key, runtime_state)
    sessions = runtime_state["sessions"]

    def safe_create_task(coro):
        """Schedule a coroutine on Nighty's loop from any thread and track it."""
        task = None
        try:
            running_loop = asyncio.get_running_loop()
        except RuntimeError:
            running_loop = None
        try:
            bot_loop = getattr(bot, "loop", None)
        except Exception:
            bot_loop = None
        try:
            if bot_loop and bot_loop.is_running():
                if running_loop is bot_loop:
                    task = bot_loop.create_task(coro)
                else:
                    # Nighty may invoke callbacks from worker threads, which may
                    # have no event loop of their own.
                    task = asyncio.run_coroutine_threadsafe(coro, bot_loop)
            elif running_loop and running_loop.is_running():
                task = running_loop.create_task(coro)
        except Exception as error:
            print(f"{LOG_PREFIX} Could not schedule task: {error}", type_="ERROR")
        if task is None:
            if inspect.iscoroutine(coro):
                coro.close()
            print(
                f"{LOG_PREFIX} Nighty has no running async loop yet. "
                "Wait for Nighty to connect, then reload the script.",
                type_="ERROR",
            )
            return None
        runtime_state["tasks"].add(task)
        if hasattr(task, "add_done_callback"):
            task.add_done_callback(lambda done: runtime_state["tasks"].discard(done))
        return task

    # Retire gateway sessions left by the previous load. A reload is not an
    # instruction to disconnect: the socket is closed but session_id and
    # sequence are kept on the record so the fresh load RESUMEs (op 6)
    # instead of re-identifying, which Discord's anti-abuse punishes.
    async def retire_previous_session(previous_session):
        try:
            previous_session._closing = True
            for task_name in ("heartbeat_task", "listener_task", "reconnect_task", "watchdog_task", "login_timeout_task"):
                task = getattr(previous_session, task_name, None)
                if task and hasattr(task, "done") and not task.done():
                    task.cancel()
            previous_ws = getattr(previous_session, "ws", None)
            if previous_ws and not previous_ws.closed:
                await previous_ws.close(code=4000)
            previous_http = getattr(previous_session, "http_session", None)
            if previous_http and not previous_http.closed:
                await previous_http.close()
            previous_tls = getattr(previous_session, "tls_rest_session", None)
            if previous_tls is not None:
                previous_session.tls_rest_session = None
                try:
                    await previous_tls.close()
                except Exception:
                    pass
        except Exception as error:
            print(f"{LOG_PREFIX} Could not retire an old session: {error}", type_="ERROR")

    for previous_session in previous_sessions:
        try:
            safe_create_task(retire_previous_session(previous_session))
        except Exception as error:
            print(f"{LOG_PREFIX} Could not close a stale session: {error}", type_="ERROR")

    # ==================== CLIENT PROFILES ====================
    # Ported verbatim from VC Manager (aboveproof/Nighty-VC-Manager). Only REAL
    # Discord client platforms are offered: desktop (Electron), web (Chrome) and
    # mobile (Discord Android). The V0.0.2 removal was about FAKE platforms
    # (Xbox/PS/VR/made-up Android/iOS props) that Discord detects and punishes.
    # These three are genuine clients with exact real properties, so - like VC
    # Manager's - the tokens survive.
    CLIENT_PROFILES = {
        "desktop": {
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) discord/1.0.9175 Chrome/128.0.6613.186 Electron/32.2.7 Safari/537.36"
            ),
            "properties": {
                "os": "Windows",
                "browser": "Discord Client",
                "release_channel": "stable",
                "client_version": "1.0.9175",
                "os_version": "10.0.22631",
                "os_arch": "x64",
                "app_arch": "x64",
                "system_locale": "en-US",
                "browser_user_agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) discord/1.0.9175 Chrome/128.0.6613.186 Electron/32.2.7 Safari/537.36"
                ),
                "browser_version": "32.2.7",
                "client_build_number": 356945,
                "native_build_number": 56903,
                "client_event_source": None,
            },
        },
        "web": {
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "properties": {
                "os": "Windows",
                "browser": "Chrome",
                "device": "",
                "system_locale": "en-US",
                "browser_user_agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                ),
                "browser_version": "131.0.0.0",
                "os_version": "10",
                "referrer": "",
                "referring_domain": "",
                "referrer_current": "",
                "referring_domain_current": "",
                "release_channel": "stable",
                "client_build_number": 356945,
                "client_event_source": None,
            },
        },
        "mobile": {
            "user_agent": "Discord-Android/262205;RNA",
            "properties": {
                "os": "Android",
                "browser": "Discord Android",
                "device": "Pixel 8 Pro",
                "system_locale": "en-US",
                "client_version": "262.5 - rn",
                "release_channel": "googleRelease",
                "device_vendor_id": str(uuid.uuid4()),
                "os_version": "14",
                "os_sdk_version": "34",
                "client_build_number": 262205,
                "client_event_source": None,
            },
        },
        # V0.0.19: Discord VR (Meta Quest), ported from VC Manager. Same RN
        # Android app build as the Quest client ships; device_vendor_id is
        # replaced per account (persisted on the record, like mobile).
        "vr": {
            "user_agent": "Discord-Android/278014;RNA",
            "properties": {
                "os": "Android",
                "browser": "Discord VR",
                "device": "Quest",
                "system_locale": "en-US",
                "has_client_mods": False,
                "client_version": "278.14 - rn",
                "release_channel": "googleRelease",
                "device_vendor_id": str(uuid.uuid4()),
                "os_version": "14",
                "os_sdk_version": "34",
                "client_build_number": 278014,
                "client_event_source": None,
            },
        },
    }

    VALID_PLATFORMS = ("desktop", "web", "mobile", "vr")
    PLATFORM_LABELS = {"desktop": "Desktop", "web": "Web", "mobile": "Mobile", "vr": "VR"}
    # Platforms that run the RN Android app: per-account device_vendor_id, no
    # browser Origin header on the gateway handshake.
    ANDROID_PLATFORMS = ("mobile", "vr")

    def normalize_platform(value):
        key = str(value or "desktop").strip().lower()
        return key if key in VALID_PLATFORMS else "desktop"

    # ==================== LIVE DISCORD IDENTITY ====================
    # V0.0.19 (ported from VC Manager's _resolve_live_discord_identity): read
    # the identity Nighty's own Discord client presents at runtime - bot.http's
    # user_agent, its super_properties (browser_user_agent, client_build_number)
    # and the curl_cffi impersonate target of its HTTP session - so the
    # desktop profile tracks the real, current client instead of a frozen
    # build. Cached per script load once live values were read; while bot.http
    # is not available yet nothing is cached and the static CLIENT_PROFILES
    # stay the fallback.
    def _resolve_live_discord_identity():
        cached = runtime_state.get("live_discord_identity")
        if isinstance(cached, dict):
            return cached
        raw_ua = ""
        build_num = None
        tls_target = "chrome"
        try:
            http_obj = getattr(bot, "http", None)
            if http_obj is not None:
                cand_ua = str(getattr(http_obj, "user_agent", "") or "").strip()
                if cand_ua and "Chrome/" in cand_ua:
                    raw_ua = cand_ua
                super_props = getattr(http_obj, "super_properties", None)
                if isinstance(super_props, dict):
                    if super_props.get("browser_user_agent") and not raw_ua:
                        sp_ua = str(super_props["browser_user_agent"]).strip()
                        if "Chrome/" in sp_ua:
                            raw_ua = sp_ua
                    bn = super_props.get("client_build_number")
                    if isinstance(bn, int) and bn > 100000:
                        build_num = bn
                for attr in ("impersonate", "_impersonate", "tls_fingerprint", "_tls_target"):
                    val = getattr(http_obj, attr, None)
                    if isinstance(val, str) and val.strip():
                        tls_target = val.strip()
                        break
                http_sess = getattr(http_obj, "_HTTPClient__session", None) or getattr(http_obj, "_session", None)
                if http_sess is not None and tls_target == "chrome":
                    s_imp = getattr(http_sess, "impersonate", None)
                    if isinstance(s_imp, str) and s_imp.strip():
                        tls_target = s_imp.strip()
        except Exception:
            pass
        chrome_major = ""
        chrome_full = ""
        if raw_ua:
            m_ver = re.search(r"Chrome/(\d+)(\.[\d.]+)?", raw_ua)
            if m_ver:
                chrome_major = m_ver.group(1)
                chrome_full = f"{chrome_major}{m_ver.group(2) or '.0.0.0'}"
                if tls_target == "chrome":
                    tls_target = f"chrome{chrome_major}"
        electron = bool(raw_ua and "Electron/" in raw_ua)
        m_el = re.search(r"Electron/([\d.]+)", raw_ua) if electron else None
        m_dc = re.search(r"discord/([\d.]+)", raw_ua, re.IGNORECASE) if electron else None
        identity = {
            "user_agent": raw_ua,
            "chrome_major": chrome_major,
            "chrome_full": chrome_full,
            "electron": electron,
            "electron_version": m_el.group(1) if m_el else "",
            "discord_version": m_dc.group(1) if m_dc else "",
            "client_build_number": build_num,
            "tls_target": tls_target,
            "live": bool(raw_ua or build_num),
        }
        if identity["live"]:
            runtime_state["live_discord_identity"] = identity
        return identity

    def get_client_profile(platform="desktop"):
        """The platform's client profile. Desktop (and web's build number) are
        refreshed from Nighty's live identity when bot.http is available:
        - desktop: live client_build_number; when Nighty itself runs an
          Electron desktop UA, that exact UA (and its discord/Electron
          versions) replace the static ones.
        - web: live client_build_number only (keeps its own Chrome UA).
        - mobile/vr: static (their own Android UA / build)."""
        plat_key = normalize_platform(platform)
        base = CLIENT_PROFILES.get(plat_key, CLIENT_PROFILES["desktop"])
        if plat_key not in ("desktop", "web"):
            return base
        ident = _resolve_live_discord_identity()
        build_num = ident.get("client_build_number")
        live_desktop_ua = plat_key == "desktop" and ident.get("electron")
        if not build_num and not live_desktop_ua:
            return base
        props = dict(base["properties"])
        profile = {"user_agent": base["user_agent"], "properties": props}
        if build_num:
            props["client_build_number"] = build_num
        if live_desktop_ua:
            profile["user_agent"] = ident["user_agent"]
            props["browser_user_agent"] = ident["user_agent"]
            if ident.get("electron_version"):
                props["browser_version"] = ident["electron_version"]
            if ident.get("discord_version"):
                props["client_version"] = ident["discord_version"]
        return profile

    # Legacy alias: a handful of call sites still reference the desktop UA directly.
    DESKTOP_USER_AGENT = CLIENT_PROFILES["desktop"]["user_agent"]

    # ==================== CURL_CFFI REST SESSIONS ====================
    # V0.0.19 (ported from VC Manager's _get_curl_cffi_async_session_cls /
    # _new_tls_rest_session / _tls_rest_call): DIRECT REST calls (token verify,
    # custom-status PATCH) go through a curl_cffi AsyncSession that
    # impersonates a real Chrome TLS/HTTP2 fingerprint (target from the live
    # identity, fallback "chrome"). Each AccountSession keeps its own
    # persistent session (self.tls_rest_session) so its cookie jar persists
    # per account. Proxied calls keep the aiohttp + ssl-context path, and the
    # gateway websocket keeps the TLS_PROFILES system. When curl_cffi is
    # missing or a curl request errors, the call falls back to aiohttp.
    TLS_TARGET_FALLBACKS = ("chrome", "chrome136", "chrome131", "chrome124")

    def _get_curl_cffi_async_session_cls():
        if "curl_cffi_cls" in runtime_state:
            return runtime_state["curl_cffi_cls"]
        cls = None
        supported = None
        try:
            from curl_cffi.requests import AsyncSession as _CurlAsyncSession
            cls = _CurlAsyncSession
            try:
                from curl_cffi.requests import BrowserType as _CurlBrowserType
                supported = {str(item.value) for item in _CurlBrowserType}
            except Exception:
                supported = None
        except Exception:
            cls = None
        runtime_state["curl_cffi_cls"] = cls
        runtime_state["curl_cffi_targets"] = supported
        return cls

    def _tls_target_candidates():
        """preferred -> chrome -> chrome136 -> chrome131 -> chrome124, minus
        targets this curl_cffi build does not know or that already failed.
        AsyncSession(impersonate=...) never validates the target itself (the
        error only comes on the first request), so it is checked here."""
        _get_curl_cffi_async_session_cls()
        supported = runtime_state.get("curl_cffi_targets")
        bad = runtime_state.setdefault("bad_tls_targets", set())
        ident = _resolve_live_discord_identity()
        preferred = runtime_state.get("working_tls_target") or ident.get("tls_target") or "chrome"
        out = []
        for cand in (preferred,) + TLS_TARGET_FALLBACKS:
            if not cand or cand in out or cand in bad:
                continue
            if cand != "chrome" and supported is not None and cand not in supported:
                continue
            out.append(cand)
        return out

    def _new_tls_rest_session():
        """(curl_cffi AsyncSession, impersonate target), or (None, None) when
        curl_cffi is unavailable."""
        cls = _get_curl_cffi_async_session_cls()
        if cls is None:
            return None, None
        for cand in _tls_target_candidates():
            try:
                sess = cls(impersonate=cand)
                runtime_state["working_tls_target"] = cand
                return sess, cand
            except Exception:
                runtime_state.setdefault("bad_tls_targets", set()).add(cand)
                continue
        return None, None

    async def _close_tls_rest_session(sess):
        if sess is None:
            return
        try:
            await sess.close()
        except Exception:
            pass

    def _curl_request_headers(headers):
        """Per-request header tweaks for curl_cffi. Chrome impersonation adds
        its own sec-ch-ua for the impersonated Chrome; for Chrome-based UAs
        those are pinned to the UA's own Chrome major so they never
        contradict the User-Agent. The Android app (mobile/VR) sends no
        browser headers, so curl's browser defaults are switched off there.
        Returns (headers, default_headers)."""
        out = dict(headers or {})
        ua = str(out.get("User-Agent") or "")
        m_ver = re.search(r"Chrome/(\d+)", ua)
        if not m_ver:
            return out, False
        major = m_ver.group(1)
        if "Electron/" in ua:
            out.setdefault("Sec-CH-UA", f'"Not?A_Brand";v="99", "Chromium";v="{major}"')
        else:
            out.setdefault("Sec-CH-UA", f'"Chromium";v="{major}", "Not(A:Brand";v="24", "Google Chrome";v="{major}"')
        out.setdefault("Sec-CH-UA-Mobile", "?0")
        out.setdefault("Sec-CH-UA-Platform", '"Windows"')
        return out, True

    async def _aiohttp_rest_call(method, url, headers, timeout_s=12, body=None, ssl_ctx=None, proxy_url=None):
        """The pre-V0.0.19 path: aiohttp with the account's TLS ssl context."""
        timeout = aiohttp.ClientTimeout(total=timeout_s)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.request(
                str(method or "GET").upper(),
                url,
                headers=headers,
                data=body,
                allow_redirects=False,
                ssl=ssl_ctx,
                proxy=proxy_url,
            ) as response:
                try:
                    payload = await response.json(content_type=None) if response.status != 204 else None
                except Exception:
                    payload = None
                return int(response.status), payload

    async def _tls_rest_call(method, url, headers, timeout_s=12, body=None, tls_session=None, tls_target=None, ssl_ctx=None):
        """DIRECT REST call: curl_cffi with Chrome TLS impersonation when
        available (tls_session = the account's persistent session; a
        short-lived one is created and closed otherwise), aiohttp fallback
        when curl_cffi is unavailable or the curl request errors. An
        unsupported impersonate target is marked bad and the next candidate
        is tried once. Returns (http_status, payload)."""
        method_l = str(method or "get").lower()
        cls = _get_curl_cffi_async_session_cls()
        if cls is not None:
            req_headers, default_headers = _curl_request_headers(headers)
            req_kwargs = {
                "headers": req_headers,
                "timeout": timeout_s,
                "allow_redirects": False,
                "default_headers": default_headers,
            }
            if body is not None:
                req_kwargs["data"] = body
            session, target = tls_session, tls_target
            for _ in range(2):
                temp = None
                if session is None:
                    temp, target = _new_tls_rest_session()
                    session = temp
                if session is None:
                    break
                try:
                    resp = await getattr(session, method_l)(url, **req_kwargs)
                    status = int(getattr(resp, "status_code", 0) or 0)
                    try:
                        payload = resp.json() if status != 204 else None
                    except Exception:
                        payload = None
                    return status, payload
                except asyncio.CancelledError:
                    raise
                except Exception as error:
                    detail = f"{type(error).__name__} {error}".lower()
                    if "impersonat" in detail:
                        if target:
                            runtime_state.setdefault("bad_tls_targets", set()).add(target)
                        if runtime_state.get("working_tls_target") == target:
                            runtime_state.pop("working_tls_target", None)
                        session = None
                        continue
                    print(
                        f"{LOG_PREFIX} curl_cffi request failed ({type(error).__name__}); using aiohttp.",
                        type_="ERROR",
                    )
                    break
                finally:
                    await _close_tls_rest_session(temp)
        return await _aiohttp_rest_call(method, url, headers, timeout_s=timeout_s, body=body, ssl_ctx=ssl_ctx)

    # ==================== TLS FINGERPRINT PROFILES ====================
    # Per-account TLS fingerprint. aiohttp accepts a custom ssl.SSLContext per
    # ws_connect() and per REST request; distinct cipher orderings yield distinct
    # JA3/JA4 fingerprints (verified on tls.peet.ws). ALPN MUST be http/1.1 only -
    # offering h2 makes Discord answer with HTTP/2 frames that break aiohttp's
    # websocket/REST handling (observed 400s). "default" uses Python's own context
    # (ssl=None -> aiohttp default), which is a distinct fingerprint in itself.
    TLS_PROFILES = {
        "default": {"label": "Python default", "ciphers": None, "alpn": ["http/1.1"]},
        "chrome": {
            "label": "Chrome (Windows)",
            "ciphers": "TLS_AES_128_GCM_SHA256:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_256_GCM_SHA384:ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256",
            "alpn": ["http/1.1"],
        },
        "safari": {
            "label": "Safari (macOS)",
            "ciphers": "TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_128_GCM_SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-ECDSA-AES128-GCM-SHA256",
            "alpn": ["http/1.1"],
        },
        "firefox": {
            "label": "Firefox",
            "ciphers": "TLS_AES_128_GCM_SHA256:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_256_GCM_SHA384:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384",
            "alpn": ["http/1.1"],
        },
        "edge": {
            # Edge-like: RSA before ECDSA (swapped from Chrome's order).
            "label": "Edge (Windows)",
            "ciphers": "TLS_AES_128_GCM_SHA256:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_256_GCM_SHA384:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES128-GCM-SHA256",
            "alpn": ["http/1.1"],
        },
        "android": {
            # Android-like: TLS 1.3 suites only plus a single ECDHE-RSA fallback.
            "label": "Android",
            "ciphers": "TLS_AES_128_GCM_SHA256:TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:ECDHE-RSA-AES128-GCM-SHA256",
            "alpn": ["http/1.1"],
        },
    }

    def normalize_tls_profile(value):
        key = str(value or "default").strip().lower()
        return key if key in TLS_PROFILES else "default"

    def tls_profile_label(value):
        return TLS_PROFILES.get(normalize_tls_profile(value), TLS_PROFILES["default"])["label"]

    # Built SSLContexts are reusable; cache them so a reconnect does not rebuild.
    _TLS_CONTEXT_CACHE = {}

    def build_tls_context(profile_key):
        """Return an ssl.SSLContext for a TLS profile, or None for Python's own
        default (profile_key "default"/unknown). None means aiohttp's default."""
        key = normalize_tls_profile(profile_key)
        profile = TLS_PROFILES[key]
        ciphers = profile.get("ciphers")
        if not ciphers:
            return None  # Python/aiohttp default context.
        if key in _TLS_CONTEXT_CACHE:
            return _TLS_CONTEXT_CACHE[key]
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = True
            ctx.verify_mode = ssl.CERT_REQUIRED
            ctx.load_default_certs()
            ctx.set_ciphers(ciphers)
            try:
                ctx.set_alpn_protocols(profile.get("alpn") or ["http/1.1"])
            except NotImplementedError:
                pass
            _TLS_CONTEXT_CACHE[key] = ctx
            return ctx
        except Exception as error:
            print(f"{LOG_PREFIX} Could not build TLS context '{key}': {error}; using default.", type_="ERROR")
            return None

    STATUS_ORDER = ["online", "idle", "dnd"]
    STATUS_LABELS = {"online": "Online", "idle": "Idle", "dnd": "DND"}
    STATUS_COLORS = {"online": "#23a55a", "idle": "#f0b232", "dnd": "#f23f43"}

    # ==================== CUSTOM STATUS ====================
    # Discord custom status = presence activity type 4. The text rides in
    # "state"; a custom emoji needs its id or Discord will not render it.
    CUSTOM_STATUS_MAX = 128
    CUSTOM_EMOJI_TAG = re.compile(r"<(a?):([A-Za-z0-9_~]+):(\d+)>")
    CUSTOM_EMOJI_PAIR = re.compile(r":?([A-Za-z0-9_~]+):(\d{15,25}):?")
    CUSTOM_EMOJI_URL = re.compile(r"cdn\.discordapp\.com/emojis/(\d{15,25})\.(png|gif|webp|jpg|jpeg)(\?[^\s]*)?", re.IGNORECASE)

    def parse_status_emoji(value):
        """One emoji input -> Discord activity emoji dict, or None when empty.
        <a:name:id> / <name:id>, name:id and emoji CDN links become custom
        emojis; anything else is sent as a unicode emoji name."""
        raw = str(value or "").strip()
        if not raw:
            return None
        match = CUSTOM_EMOJI_TAG.search(raw)
        if match:
            return {"name": match.group(2), "id": match.group(3), "animated": bool(match.group(1))}
        match = CUSTOM_EMOJI_PAIR.fullmatch(raw)
        if match:
            return {"name": match.group(1), "id": match.group(2), "animated": False}
        match = CUSTOM_EMOJI_URL.search(raw)
        if match:
            animated = match.group(2).lower() == "gif" or "animated=true" in str(match.group(3) or "").lower()
            return {"name": "emoji", "id": match.group(1), "animated": animated}
        return {"name": raw[:64]}

    def clean_status_emoji(emoji):
        """Stored emoji dict -> sanitised activity emoji, or None."""
        if not isinstance(emoji, dict):
            return None
        name = str(emoji.get("name") or "").strip()
        emoji_id = str(emoji.get("id") or "").strip()
        if not name and not emoji_id:
            return None
        cleaned = {"name": name or "emoji"}
        if emoji_id.isdigit():
            cleaned["id"] = emoji_id
            cleaned["animated"] = bool(emoji.get("animated"))
        return cleaned

    def custom_status_label(text, emoji):
        """Short row label such as "🎮 Playing Nighty" or ":blob: brb"."""
        text = str(text or "").strip()
        emoji = clean_status_emoji(emoji)
        icon = ""
        if emoji is not None:
            icon = f":{emoji['name']}:" if emoji.get("id") else emoji["name"]
        return " ".join(part for part in (icon, text) if part)

    def custom_status_activities(text, emoji):
        """Custom status as a live gateway presence activity (type 4), the way
        the real Discord client sends it in IDENTIFY and op 3 alongside the
        settings PATCH. Other users see this live activity rendered in real
        time while the account is online; the PATCH is what persists it in
        member lists and offline. Text rides in "state"; a custom emoji keeps
        its id/animated. Returns [] when there is neither text nor emoji."""
        text = str(text or "").strip()[:CUSTOM_STATUS_MAX]
        emoji = clean_status_emoji(emoji)
        if not text and emoji is None:
            return []
        activity = {"type": 4, "name": "Custom Status"}
        if text:
            activity["state"] = text
        if emoji is not None:
            activity["emoji"] = emoji
        return [activity]

    def build_identify_properties(platform="desktop", device_vendor_id=None, client_launch_id=None):
        """Properties sent in IDENTIFY (op 2) for the chosen real client profile.
        Mobile/VR carry a persistent per-account device_vendor_id (VC Manager).
        V0.0.19: client_launch_id (per-account uuid4) rides in the properties
        when given, like the real client."""
        plat_key = normalize_platform(platform)
        props = dict(get_client_profile(plat_key)["properties"])
        if plat_key in ANDROID_PLATFORMS and device_vendor_id:
            props["device_vendor_id"] = str(device_vendor_id)
        if client_launch_id:
            props["client_launch_id"] = str(client_launch_id)
        return props

    def build_discord_rest_headers(token_value, platform="desktop", json_body=False, device_vendor_id=None, client_launch_id=None):
        """REST headers with X-Super-Properties, copied from VC Manager. The
        X-Super-Properties / User-Agent follow the account's platform profile.
        V0.0.19: the desktop UA / client_build_number come from Nighty's live
        identity when available (get_client_profile)."""
        plat_key = normalize_platform(platform)
        profile = get_client_profile(plat_key)
        super_props = base64.b64encode(
            json.dumps(
                build_identify_properties(plat_key, device_vendor_id, client_launch_id),
                separators=(",", ":"),
            ).encode("utf-8")
        ).decode("ascii")
        headers = {
            "Authorization": token_value,
            "User-Agent": profile["user_agent"],
            "X-Super-Properties": super_props,
            "X-Discord-Locale": "en-US",
        }
        if json_body:
            headers["Content-Type"] = "application/json"
        return headers

    async def apply_custom_status_rest(
        token_value,
        text,
        emoji_payload,
        platform="desktop",
        device_vendor_id=None,
        tls_profile="default",
        proxy_id=None,
        client_launch_id=None,
        tls_session=None,
        tls_target=None,
    ):
        """Apply (or clear) a custom status the way the real Discord client does:
        PATCH /users/@me/settings with {"custom_status": {...}}. Verified live to
        persist server-side (the old op 3 type-4 activity was accepted by the
        gateway but read back null from GET /users/@me/settings). Unicode emoji
        ride in emoji_name as the raw emoji; guild/custom emoji send emoji_id +
        the raw emoji_name (Discord gates those behind Nitro and drops the emoji
        fields for non-Nitro accounts while keeping the text). An empty text with
        no emoji clears the status (custom_status: null). Does not need the
        gateway. 12s timeout. V0.0.19: a DIRECT call goes through curl_cffi
        (the account's persistent tls_session when given); through a proxy it
        keeps its own aiohttp ClientSession with the account's TLS ssl
        context. Returns (ok, http_status, error_message)."""
        text = str(text or "").strip()[:CUSTOM_STATUS_MAX]
        emoji = clean_status_emoji(emoji_payload)
        if not text and emoji is None:
            custom_status = None
        else:
            custom_status = {"text": text or None, "expires_at": None}
            if emoji is not None:
                custom_status["emoji_name"] = emoji["name"]
                custom_status["emoji_id"] = emoji["id"] if emoji.get("id") else None
        headers = build_discord_rest_headers(
            token_value, platform=platform, json_body=True,
            device_vendor_id=device_vendor_id, client_launch_id=client_launch_id,
        )
        tls_ctx = build_tls_context(tls_profile)
        timeout = aiohttp.ClientTimeout(total=12)
        body = json.dumps({"custom_status": custom_status})
        settings_url = f"{DISCORD_API_BASE}/users/@me/settings"

        async def attempt(proxy_url):
            if not proxy_url:
                # V0.0.19: direct -> curl_cffi Chrome TLS (aiohttp fallback).
                status, payload = await _tls_rest_call(
                    "PATCH", settings_url, headers, timeout_s=12, body=body,
                    tls_session=tls_session, tls_target=tls_target, ssl_ctx=tls_ctx,
                )
                if status == 200:
                    return True, status, ""
                message = str(payload.get("message") or "") if isinstance(payload, dict) else ""
                return False, status, message or f"Discord returned HTTP {status}."
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.patch(
                    settings_url,
                    headers=headers,
                    data=body,
                    allow_redirects=False,
                    ssl=tls_ctx,
                    proxy=proxy_url,
                ) as response:
                    status = response.status
                    if status == 200:
                        return True, status, ""
                    message = ""
                    try:
                        payload = await response.json(content_type=None)
                        if isinstance(payload, dict):
                            message = str(payload.get("message") or "")
                    except Exception:
                        message = ""
                    return False, status, message or f"Discord returned HTTP {status}."

        try:
            return await run_with_proxy(proxy_id, attempt)
        except asyncio.TimeoutError:
            return False, 0, "Request timed out."
        except Exception as error:
            return False, 0, str(error)

    async def verify_token(
        token_value,
        platform="desktop",
        device_vendor_id=None,
        tls_profile="default",
        proxy_id=None,
        direct=False,
        client_launch_id=None,
        tls_session=None,
        tls_target=None,
    ):
        """Verify a token via REST GET /users/@me before saving or opening the
        gateway, exactly like VC Manager (verify_discord_token). Returns
        (ok, payload, error_message). 12s timeout; never the gateway
        http_session. The REST request uses the account's platform headers.
        V0.0.19: a DIRECT call goes through curl_cffi with Chrome TLS
        impersonation (the account's persistent tls_session when given, a
        short-lived one otherwise; aiohttp fallback). Through a proxy it keeps
        its own aiohttp ClientSession with the account's TLS profile."""
        headers = build_discord_rest_headers(
            token_value, platform=platform, device_vendor_id=device_vendor_id,
            client_launch_id=client_launch_id,
        )
        tls_ctx = build_tls_context(tls_profile)
        timeout = aiohttp.ClientTimeout(total=12)
        me_url = f"{DISCORD_API_BASE}/users/@me"

        def interpret(status, payload):
            if status == 200 and isinstance(payload, dict) and payload.get("id"):
                if payload.get("bot"):
                    return False, None, "Bot tokens are not supported. Paste a Discord user account token."
                return True, payload, ""
            if status == 401:
                return False, None, (
                    "Discord rejected this token. Check that you copied the full user "
                    "token with no extra characters."
                )
            if status == 403:
                return False, None, "Discord refused to verify this account (HTTP 403)."
            if status == 429:
                return False, None, "Discord rate-limited token verification. Wait a minute and try again."
            return False, None, f"Discord could not verify this account (HTTP {status})."

        async def attempt(proxy_url):
            if not proxy_url:
                # V0.0.19: direct -> curl_cffi Chrome TLS (aiohttp fallback).
                status, payload = await _tls_rest_call(
                    "GET", me_url, headers, timeout_s=12,
                    tls_session=tls_session, tls_target=tls_target, ssl_ctx=tls_ctx,
                )
                return interpret(status, payload)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    me_url,
                    headers=headers,
                    allow_redirects=False,
                    ssl=tls_ctx,
                    proxy=proxy_url,
                ) as response:
                    try:
                        payload = await response.json(content_type=None)
                    except Exception:
                        payload = None
                    return interpret(response.status, payload)

        try:
            if direct:
                # Never through a proxy (V0.0.17 dead-token re-check): a bad or
                # flagged proxy must not be able to frame a token as dead.
                return await attempt(None)
            return await run_with_proxy(proxy_id, attempt)
        except asyncio.TimeoutError:
            return False, None, "Discord did not answer the token check. Check your connection and try again."
        except Exception as error:
            print(f"{LOG_PREFIX} Token verification failed: {error}", type_="ERROR")
            return False, None, "Could not reach Discord to verify this token. Check your connection, VPN, or firewall."

    def avatar_url_for(user_id, avatar_hash):
        """CDN avatar URL (gif for animated), or the embed fallback by index."""
        user_id = str(user_id or "")
        avatar_hash = str(avatar_hash or "")
        if user_id and avatar_hash:
            extension = "gif" if avatar_hash.startswith("a_") else "png"
            return f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.{extension}?size=64"
        if user_id:
            try:
                index = (int(user_id) >> 22) % 6
            except (TypeError, ValueError):
                index = 0
            return f"https://cdn.discordapp.com/embed/avatars/{index}.png"
        return "https://cdn.discordapp.com/embed/avatars/0.png"

    # ==================== DATA PERSISTENCE ====================
    TOKENS_PATH = Path(getScriptsPath()) / "json" / "tokenutils_tokens.json"
    TOKENS_PATH.parent.mkdir(parents=True, exist_ok=True)

    file_lock = getattr(bot, "_token_utils_file_lock", None)
    if file_lock is None:
        file_lock = threading.RLock()
        bot._token_utils_file_lock = file_lock

    def backup_broken_file(path):
        """Preserve an unreadable JSON file once per script generation."""
        path_key = str(path)
        if path_key in runtime_state["backed_up_files"] or not path.exists():
            return None
        runtime_state["backed_up_files"].add(path_key)
        try:
            import shutil
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            backup_path = path.with_name(f"{path.name}.corrupt-{timestamp}.backup")
            shutil.copy2(path, backup_path)
            return backup_path
        except Exception as error:
            print(f"{LOG_PREFIX} Could not back up broken file {path.name}: {error}", type_="ERROR")
            return None

    def load_tokens():
        """Thread-safe read. Returns {'tokens': [...]}; backs up broken files."""
        with file_lock:
            try:
                if TOKENS_PATH.exists():
                    with open(TOKENS_PATH, "r", encoding="utf-8") as handle:
                        data = json.load(handle)
                    if not isinstance(data, dict) or not isinstance(data.get("tokens", []), list):
                        raise ValueError("Token data must contain a tokens list")
                    data["tokens"] = [item for item in data.get("tokens", []) if isinstance(item, dict)]
                    return data
                return {"tokens": []}
            except Exception as error:
                print(f"{LOG_PREFIX} Error loading tokens: {error}", type_="ERROR")
                backup_broken_file(TOKENS_PATH)
                return {"tokens": []}

    def save_tokens(data):
        """Thread-safe atomic write. Never logs raw tokens."""
        with file_lock:
            tmp = None
            try:
                tmp = TOKENS_PATH.with_name(f"{TOKENS_PATH.name}.{uuid.uuid4().hex}.tmp")
                with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
                    json.dump(data, handle, indent=4, ensure_ascii=False)
                    handle.flush()
                    os.fsync(handle.fileno())
                last_error = None
                for attempt in range(5):
                    try:
                        os.replace(tmp, TOKENS_PATH)
                        return True
                    except PermissionError as error:
                        last_error = error
                        time.sleep(0.08 * (attempt + 1))
                # Antivirus or sync tools can block replace while allowing writes.
                with open(TOKENS_PATH, "w", encoding="utf-8", newline="\n") as handle:
                    json.dump(data, handle, indent=4, ensure_ascii=False)
                    handle.flush()
                    os.fsync(handle.fileno())
                if last_error:
                    print(f"{LOG_PREFIX} Saved tokens after a replace retry.", type_="INFO")
                return True
            except Exception as error:
                print(
                    f"{LOG_PREFIX} Error saving tokens: {error}. "
                    "Close any editor or sync tool using the JSON file, then try again.",
                    type_="ERROR",
                )
                return False
            finally:
                if tmp and tmp.exists():
                    try:
                        tmp.unlink()
                    except OSError:
                        pass

    def find_token(data, token_id):
        token_id = str(token_id or "")
        for item in data.get("tokens", []):
            if str(item.get("id") or "") == token_id:
                return item
        return None

    def update_saved_token(token_id, **changes):
        """Update one saved account in place without exposing its token."""
        token_id = str(token_id or "")
        if not token_id:
            return False
        with file_lock:
            data = load_tokens()
            item = find_token(data, token_id)
            if item is None:
                return False
            item.update(changes)
            return save_tokens(data)

    # ==================== ROTATING PROXIES ====================
    # Stored next to the tokens file: {"proxies": [...], "rotation": "off" |
    # "round" | "random", "enabled": bool}. A proxy record is
    # {"id", "proxy": "http://[user:pass@]host:port", "valid": None | True |
    # False, "last_checked": iso or ""}. Proxy URLs (which may carry
    # credentials) are never written to the log; only a masked form is shown.
    PROXIES_PATH = TOKENS_PATH.with_name("tokenutils_proxies.json")
    PROXY_ROTATION_LABELS = {"off": "Off", "round": "Round-robin", "random": "Random"}
    PROXY_TEST_URL = f"{DISCORD_API_BASE}/gateway"
    # Round-robin counter (one per script load) + rows currently being tested.
    proxy_runtime = {"rr": 0, "testing": set(), "test_all": False}

    def _default_proxy_settings():
        return {"proxies": [], "rotation": "off", "enabled": False}

    def _normalise_proxy_settings(data):
        if not isinstance(data, dict):
            raise ValueError("Proxy data must be an object")
        raw = data.get("proxies", [])
        if not isinstance(raw, list):
            raise ValueError("Proxy data must contain a proxies list")
        proxies = []
        for item in raw:
            if not isinstance(item, dict) or not str(item.get("proxy") or "").strip():
                continue
            item["id"] = str(item.get("id") or "") or uuid.uuid4().hex
            item["proxy"] = str(item.get("proxy") or "").strip()
            if item.get("valid") not in (True, False, None):
                item["valid"] = None
            item["last_checked"] = str(item.get("last_checked") or "")
            proxies.append(item)
        data["proxies"] = proxies
        if data.get("rotation") not in PROXY_ROTATION_LABELS:
            data["rotation"] = "off"
        data["enabled"] = bool(data.get("enabled", False))
        return data

    def load_proxies():
        """Thread-safe read of the proxy settings; backs up broken files."""
        with file_lock:
            try:
                if PROXIES_PATH.exists():
                    with open(PROXIES_PATH, "r", encoding="utf-8") as handle:
                        return _normalise_proxy_settings(json.load(handle))
                return _default_proxy_settings()
            except Exception as error:
                print(f"{LOG_PREFIX} Error loading proxies: {error}", type_="ERROR")
                backup_broken_file(PROXIES_PATH)
                return _default_proxy_settings()

    def save_proxies(data):
        """Thread-safe atomic write (same pattern as save_tokens)."""
        with file_lock:
            tmp = None
            try:
                tmp = PROXIES_PATH.with_name(f"{PROXIES_PATH.name}.{uuid.uuid4().hex}.tmp")
                with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
                    json.dump(data, handle, indent=4, ensure_ascii=False)
                    handle.flush()
                    os.fsync(handle.fileno())
                for attempt in range(5):
                    try:
                        os.replace(tmp, PROXIES_PATH)
                        return True
                    except PermissionError:
                        time.sleep(0.08 * (attempt + 1))
                with open(PROXIES_PATH, "w", encoding="utf-8", newline="\n") as handle:
                    json.dump(data, handle, indent=4, ensure_ascii=False)
                    handle.flush()
                    os.fsync(handle.fileno())
                return True
            except Exception as error:
                print(f"{LOG_PREFIX} Error saving proxies: {error}", type_="ERROR")
                return False
            finally:
                if tmp and tmp.exists():
                    try:
                        tmp.unlink()
                    except OSError:
                        pass

    def update_proxy_settings(**changes):
        with file_lock:
            data = load_proxies()
            data.update(changes)
            return save_proxies(data)

    def normalize_proxy_line(line):
        """One pasted line -> "scheme://[user:pass@]host:port", or "" when it is
        not a usable HTTP(S) proxy. Accepts http(s)://[user:pass@]host:port,
        bare [user:pass@]host:port (http:// is assumed) and host:port:user:pass."""
        from urllib.parse import urlsplit
        raw = str(line or "").strip().strip('"').strip("'")
        if not raw:
            return ""
        if "://" not in raw:
            parts = raw.split(":")
            if "@" not in raw and len(parts) == 4 and parts[1].isdigit():
                raw = f"{parts[2]}:{parts[3]}@{parts[0]}:{parts[1]}"
            raw = "http://" + raw
        try:
            parsed = urlsplit(raw)
            scheme = parsed.scheme.lower()
            port = parsed.port
        except ValueError:
            return ""
        if scheme not in ("http", "https") or not parsed.hostname or not port:
            return ""
        netloc = parsed.netloc.rsplit("@", 1)
        host_part = netloc[-1]
        userinfo = netloc[0] if len(netloc) == 2 else ""
        return f"{scheme}://{userinfo + '@' if userinfo else ''}{host_part}"

    def mask_proxy(proxy_url):
        """Display form with the password hidden."""
        from urllib.parse import urlsplit
        try:
            parsed = urlsplit(str(proxy_url or ""))
            netloc = parsed.netloc.rsplit("@", 1)
            if len(netloc) == 2:
                user = netloc[0].split(":", 1)[0]
                return f"{parsed.scheme}://{user}:{'*' * 4}@{netloc[1]}"
            return f"{parsed.scheme}://{netloc[0]}"
        except Exception:
            return "proxy"

    def find_proxy(data, proxy_id):
        proxy_id = str(proxy_id or "")
        for item in data.get("proxies", []):
            if item.get("id") == proxy_id:
                return item
        return None

    def set_proxy_result(proxy_id, valid):
        """Store a test/connection outcome on one proxy and repaint the list."""
        changed = False
        with file_lock:
            data = load_proxies()
            item = find_proxy(data, proxy_id)
            if item is not None:
                item["valid"] = valid
                item["last_checked"] = datetime.now(timezone.utc).isoformat()
                changed = save_proxies(data)
        if changed:
            _ui_refresh()
        return changed

    def pick_proxy(sticky_id="", exclude=()):
        """Choose the proxy for one connection. Returns (proxy_id, proxy_url) or
        (None, None) for a direct connection.
        - The "Route accounts through proxies" switch off -> direct.
        - A sticky per-account proxy_id is used when it exists and is not
          marked Invalid.
        - Otherwise rotation: "off" -> direct; "round" -> the next proxy from a
          round-robin counter; "random" -> a random one. The pool is the
          tested-valid proxies, or the unchecked ones when none are valid yet.
          No usable proxy -> direct."""
        data = load_proxies()
        if not data.get("enabled"):
            return None, None
        excluded = {str(value) for value in exclude if value}
        proxies = [item for item in data["proxies"] if item["id"] not in excluded]
        sticky_id = str(sticky_id or "")
        if sticky_id:
            for item in proxies:
                if item["id"] == sticky_id and item.get("valid") is not False:
                    return item["id"], item["proxy"]
        mode = data.get("rotation")
        if mode not in ("round", "random"):
            return None, None
        pool = [item for item in proxies if item.get("valid") is True]
        if not pool:
            pool = [item for item in proxies if item.get("valid") is None]
        if not pool:
            return None, None
        if mode == "random":
            choice = random.choice(pool)
        else:
            choice = pool[proxy_runtime["rr"] % len(pool)]
            proxy_runtime["rr"] += 1
        return choice["id"], choice["proxy"]

    _PROXY_ERROR_TYPES = tuple(
        kind for kind in (
            getattr(aiohttp, "ClientProxyConnectionError", None),
            getattr(aiohttp, "ClientHttpProxyError", None),
            getattr(aiohttp, "ClientConnectionError", None),
            ConnectionError,
            OSError,
            asyncio.TimeoutError,
        ) if isinstance(kind, type)
    )

    def is_proxy_error(error):
        """A connection-level failure while a proxy was in use. A websocket
        handshake answer (Discord itself replied) never counts."""
        if isinstance(error, aiohttp.WSServerHandshakeError):
            return False
        return isinstance(error, _PROXY_ERROR_TYPES)

    async def run_with_proxy(sticky_id, attempt):
        """Run attempt(proxy_url) through the picked proxy (None = direct). On a
        proxy/connection error the proxy is marked Invalid and the call is
        retried once with the next pick (direct when none is left)."""
        proxy_id, proxy_url = pick_proxy(sticky_id)
        try:
            return await attempt(proxy_url)
        except Exception as error:
            if not proxy_url or not is_proxy_error(error):
                raise
            print(
                f"{LOG_PREFIX} Proxy {mask_proxy(proxy_url)} failed ({type(error).__name__}); "
                "marked invalid, retrying with the next one.",
                type_="ERROR",
            )
            set_proxy_result(proxy_id, False)
            _, next_url = pick_proxy(sticky_id, exclude=(proxy_id,))
            return await attempt(next_url)

    async def test_proxy(proxy_url):
        """GET /api/v9/gateway (no auth) THROUGH the proxy. 200 = the proxy
        works and reaches Discord. 8s total. Returns (ok, detail)."""
        timeout = aiohttp.ClientTimeout(total=8)
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(PROXY_TEST_URL, proxy=proxy_url, allow_redirects=False) as response:
                    return response.status == 200, f"HTTP {response.status}"
        except asyncio.TimeoutError:
            return False, "timed out"
        except Exception as error:
            return False, type(error).__name__

    # ==================== TOKEN SYNTAX CHECK ====================
    # token_shaped is only a cheap structural pre-filter in front of the REST
    # verify (verify_token -> GET /users/@me). V0.0.4's theory that a REST
    # verify followed by a gateway IDENTIFY trips Discord's anti-abuse was wrong:
    # VC Manager does exactly that and its tokens survive. The add flow now
    # verifies over REST, then the gateway IDENTIFY (staggered 5.25s apart) keeps
    # the account online. A bad token still closes with 4004 (or a 401 handshake /
    # repeated login timeouts) and is marked invalid, with no reconnect loop.
    def token_shaped(token):
        """Structural gate only: 30+ chars and three non-empty dot-separated
        parts. Everything else is left to the gateway IDENTIFY."""
        token = str(token or "").strip()
        if len(token) < 30:
            return False
        parts = token.split(".")
        return len(parts) == 3 and all(part.strip() for part in parts)

    def token_user_id(token):
        """User id decoded from the token's first segment, or "" when it
        cannot be decoded. Never a reason to reject the token on its own."""
        parts = str(token or "").strip().split(".")
        if len(parts) != 3 or not all(parts):
            return ""
        first = parts[0].strip()
        if not 5 <= len(first) <= 32:
            return ""
        padded = first.rstrip("=") + "=" * (-len(first.rstrip("=")) % 4)
        # URL-safe first: with validate=False the standard alphabet would
        # silently drop "-"/"_" and could decode to the wrong digits.
        for altchars in (b"-_", None):
            try:
                text = base64.b64decode(padded, altchars=altchars, validate=False).decode("ascii")
            except (ValueError, TypeError):
                continue
            if text.isdigit():
                try:
                    return str(int(text))
                except ValueError:
                    continue
        return ""

    def build_record(token, payload=None):
        """Build a fresh token record. When a /users/@me payload is given (from
        verify_token) its id, username, global name and avatar are used so the
        row shows the real account immediately; otherwise placeholders stand in
        until READY fills them."""
        payload = payload if isinstance(payload, dict) else {}
        user_id = str(payload.get("id") or "") or token_user_id(token)
        username = str(payload.get("username") or "").strip()
        global_name = str(payload.get("global_name") or "").strip()
        display_name = global_name or username or "Account"
        avatar_hash = str(payload.get("avatar") or "")
        return {
            "id": uuid.uuid4().hex,
            "token": str(token),
            "name": display_name,
            "valid": True,
            "enabled": True,
            "status": "online",
            "platform": "desktop",
            "device_vendor_id": "",
            "client_launch_id": "",
            "tls_profile": "default",
            "user_id": user_id,
            "username": username or "Account",
            "display_name": display_name,
            "avatar_url": avatar_url_for(user_id, avatar_hash),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    # ==================== CUI INTEGRATION CORE ====================
    # Copied from VC Manager's CUI layer and namespaced for Token Utils so it
    # never collides with another script's CUI runtime: window.ntuCUIData, the
    # "NTU::" placeholder prefix, and the "token_utils_cui_cb" bridge callback.
    class CUI:
        registry = {}
        instances = {}
        state = {}

    def cui_new(type, name=None):
        def decorator(cls):
            e_name = name or cls.__name__
            init_params = getattr(cls, "_init_params", None)
            if init_params is None:
                try:
                    init_params = list(inspect.signature(cls.__init__).parameters.keys())
                except Exception:
                    init_params = []

            CUI.registry[e_name] = {"class": cls, "type": type, "init_params": init_params}

            if type == "callable":
                def c_method(self, **kwargs):
                    ins_id = f"ntucb_{e_name}_{id(self)}_{id(kwargs)}"
                    CUI.instances[ins_id] = {"kwargs": kwargs, "type": "callable"}
                    valid_params = CUI.registry[e_name]["init_params"]
                    filtered_kwargs = {k: v for k, v in kwargs.items() if k in valid_params}
                    cb_names = [k for k, v in filtered_kwargs.items() if callable(v)]
                    props = {k: v for k, v in filtered_kwargs.items() if not callable(v)}
                    props["hook_id"] = ins_id

                    t_ins_kwargs = {k: None for k in valid_params if k != "self"}
                    t_ins = cls(**t_ins_kwargs)
                    html_template = t_ins.html
                    create_js = t_ins.create_js() if hasattr(t_ins, "create_js") and callable(t_ins.create_js) else None
                    remove_js = t_ins.remove_js() if hasattr(t_ins, "remove_js") and callable(t_ins.remove_js) else None
                    allow_outside_click = kwargs.get("allow_outside_click", True)

                    payload = {
                        "hookId": ins_id,
                        "html": html_template,
                        "props": props,
                        "callbacks": cb_names,
                        "create_js": create_js,
                        "remove_js": remove_js,
                        "allowOutsideClick": allow_outside_click,
                    }
                    p_json = json.dumps(payload)
                    evaluate_js(f"window.ntuCUIData.renderCallable({json.dumps(p_json)})")

                setattr(Tab, e_name.lower(), c_method)
                return cls

            elif type == "element":
                class CUIElementAtts:
                    def __init__(self, **kwargs):
                        self._hook_id = f"ntuel_{e_name}_{id(self)}"
                        CUI.instances[self._hook_id] = {"kwargs": kwargs, "type": "element"}
                        if self._hook_id in CUI.state:
                            kwargs["value"] = CUI.state[self._hook_id].get("value")
                        if "value" in kwargs:
                            if self._hook_id not in CUI.state:
                                CUI.state[self._hook_id] = {}
                            CUI.state[self._hook_id]["value"] = kwargs.get("value")

                CUIElementAtts.__name__ = e_name
                setattr(UI, e_name, CUIElementAtts)
                return CUIElementAtts
        return decorator

    JS_CUI = """
    (function() {
        const PREFIX = 'NTU::';
        const cui = window.ntuCUIData = window.ntuCUIData || {};
        cui.templates = cui.templates || {};
        cui.version = 'token-utils-cui-v1';

        const removeElement = function(element) {
            if (!element) return;
            if (typeof element.remove === 'function') element.remove();
            else if (element.parentNode) element.parentNode.removeChild(element);
        };

        const processTemplate = function(template, props) {
            let result = template || '';
            Object.keys(props || {}).forEach(function(key) {
                let value = props[key];
                if (typeof value !== 'string' && typeof value !== 'number') {
                    value = JSON.stringify(value);
                }
                result = result.replace(
                    new RegExp('\\\\$\\\\{data\\\\.' + key + '\\\\}', 'g'),
                    value == null ? '' : String(value)
                );
            });
            return result;
        };

        cui.invokeCallback = async function(hookId, callbackName, value) {
            for (let attempt = 0; attempt < 20; attempt += 1) {
                const bridge = window.pywebview && window.pywebview.api;
                if (bridge && typeof bridge.customCallback === 'function') {
                    try {
                        return await bridge.customCallback('token_utils_cui_cb', hookId, callbackName, value);
                    } catch (error) {
                        throw error;
                    }
                }
                await new Promise(function(resolve) { setTimeout(resolve, 100); });
            }
            throw new Error('Nighty callback bridge is not ready');
        };

        const callbackHandler = function(hookId, callbackName) {
            return `(async (element) => {
                try {
                    await window.ntuCUIData.invokeCallback('${hookId}', '${callbackName}', element ? element.value : null);
                } catch (error) {
                    console.error('Token Utils callback failed:', error);
                }
            })(this)`;
        };

        cui.renderCallable = function(payloadJSON) {
            let payload;
            try {
                payload = JSON.parse(payloadJSON);
            } catch (error) {
                console.error('Token Utils callable payload is invalid:', error);
                return;
            }
            if (!document.body) {
                setTimeout(function() { cui.renderCallable(payloadJSON); }, 50);
                return;
            }

            let finalHTML = processTemplate(payload.html, payload.props);
            if (payload.create_js) payload.create_js = processTemplate(payload.create_js, payload.props);
            if (payload.remove_js) payload.remove_js = processTemplate(payload.remove_js, payload.props);

            (payload.callbacks || []).forEach(function(callbackName) {
                const removeLogic = payload.remove_js
                    ? `const el = document.getElementById('${payload.hookId}'); if (el) { ${payload.remove_js.replace(/element/g, 'el')}; setTimeout(() => { if (el.remove) el.remove(); else if (el.parentNode) el.parentNode.removeChild(el); }, 200); }`
                    : `const el = document.getElementById('${payload.hookId}'); if (el) { if (el.remove) el.remove(); else if (el.parentNode) el.parentNode.removeChild(el); }`;
                const handler = callbackHandler(payload.hookId, callbackName).replace('})(this)', `    ${removeLogic}\n})(this)`);
                finalHTML = finalHTML.replace(
                    new RegExp('\\\\$\\\\{' + callbackName + '\\\\}', 'g'),
                    handler
                );
            });

            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = finalHTML;
            const userRootElement = tempDiv.firstElementChild;
            const wrapper = document.createElement('div');
            wrapper.id = payload.hookId;

            if (userRootElement) {
                wrapper.style.cssText = userRootElement.style.cssText;
                wrapper.innerHTML = userRootElement.innerHTML;
            } else {
                wrapper.innerHTML = finalHTML;
            }

            const oldWrapper = document.getElementById(payload.hookId);
            if (oldWrapper) removeElement(oldWrapper);
            const targetContainer =
                document.querySelector('div[data-radix-scroll-area-viewport]') ||
                document.querySelector('div.w-full.overflow-auto._scrollbar_1gzhj_1') ||
                document.body;
            targetContainer.appendChild(wrapper);

            if (payload.create_js) {
                try {
                    new Function('element', payload.create_js)(wrapper);
                } catch (error) {
                    console.error('Token Utils create hook failed:', error);
                }
            }

            if (payload.allowOutsideClick) {
                let pressed = false;
                wrapper.addEventListener('mousedown', function(event) {
                    pressed = event.target === wrapper;
                });
                wrapper.addEventListener('mouseup', function(event) {
                    if (event.target !== wrapper || !pressed) {
                        pressed = false;
                        return;
                    }
                    try {
                        if (payload.remove_js) new Function('element', payload.remove_js)(wrapper);
                    } catch (error) {
                        console.error('Token Utils remove hook failed:', error);
                    }
                    setTimeout(function() { removeElement(wrapper); }, payload.remove_js ? 200 : 0);
                    pressed = false;
                });
            }
        };

        const normalisePlaceholderText = function(value) {
            return String(value || '')
                .replace(/^[​-‍⁠﻿]+/, '')
                .trim();
        };

        cui.findPlaceholders = function(root) {
            const firstRoot = root && root.nodeType ? root : document;
            const searchRoots = [];
            const rootSeen = typeof Set === 'function' ? new Set() : null;
            const found = [];
            const seen = typeof Set === 'function' ? new Set() : null;

            const addRoot = function(candidate) {
                if (!candidate || !candidate.nodeType) return;
                if (rootSeen && rootSeen.has(candidate)) return;
                if (rootSeen) rootSeen.add(candidate);
                searchRoots.push(candidate);
            };

            addRoot(firstRoot);
            for (let rootIndex = 0; rootIndex < searchRoots.length; rootIndex += 1) {
                const searchRoot = searchRoots[rootIndex];
                const descendants = searchRoot.querySelectorAll ? searchRoot.querySelectorAll('*') : [];
                Array.prototype.forEach.call(descendants, function(element) {
                    if (element.shadowRoot) addRoot(element.shadowRoot);
                    if (String(element.tagName || '').toLowerCase() === 'iframe') {
                        try {
                            addRoot(element.contentDocument);
                        } catch (error) {
                            // Cross-origin frames cannot contain Nighty's tab UI.
                        }
                    }
                });
            }

            searchRoots.forEach(function(searchRoot) {
                const ownerDocument = searchRoot.ownerDocument || searchRoot;
                if (!ownerDocument.createTreeWalker || typeof NodeFilter === 'undefined') {
                    const candidates = searchRoot.querySelectorAll ? searchRoot.querySelectorAll('p, span, div') : [];
                    Array.prototype.forEach.call(candidates, function(element) {
                        if (normalisePlaceholderText(element.textContent).indexOf(PREFIX) !== 0) return;
                        if (!seen || !seen.has(element)) {
                            if (seen) seen.add(element);
                            found.push(element);
                        }
                    });
                    return;
                }

                const walker = ownerDocument.createTreeWalker(
                    searchRoot,
                    NodeFilter.SHOW_TEXT,
                    {
                        acceptNode: function(node) {
                            return normalisePlaceholderText(node.nodeValue).indexOf(PREFIX) === 0
                                ? NodeFilter.FILTER_ACCEPT
                                : NodeFilter.FILTER_REJECT;
                        }
                    }
                );
                let textNode = walker.nextNode();
                while (textNode) {
                    const element = textNode.parentElement;
                    if (element && (!seen || !seen.has(element))) {
                        if (seen) seen.add(element);
                        found.push(element);
                    }
                    textNode = walker.nextNode();
                }
            });

            if (found.length === 0) {
                searchRoots.forEach(function(searchRoot) {
                    const candidates = searchRoot.querySelectorAll
                        ? searchRoot.querySelectorAll('p, span, div, pre, code')
                        : [];
                    Array.prototype.forEach.call(candidates, function(element) {
                        if (normalisePlaceholderText(element.textContent).indexOf(PREFIX) !== 0) return;
                        const childMatch = Array.prototype.some.call(
                            element.children || [],
                            function(child) {
                                return normalisePlaceholderText(child.textContent).indexOf(PREFIX) === 0;
                            }
                        );
                        if (childMatch || (seen && seen.has(element))) return;
                        if (seen) seen.add(element);
                        found.push(element);
                    });
                });
            }
            return found;
        };

        cui.injectPlaceholder = function(placeholder) {
            const raw = normalisePlaceholderText(placeholder.textContent);
            if (raw.indexOf(PREFIX) !== 0) return false;
            let data;
            try {
                data = JSON.parse(raw.slice(PREFIX.length).trim());
            } catch (error) {
                if (!placeholder.dataset || placeholder.dataset.cuiParseLogged !== 'true') {
                    console.error('Token Utils placeholder contains invalid JSON:', error, raw);
                    if (placeholder.dataset) placeholder.dataset.cuiParseLogged = 'true';
                }
                return false;
            }

            const template = cui.templates[data.type];
            if (!template) return false;
            let finalHTML = processTemplate(template, data.props || {});
            (data.callbacks || []).forEach(function(callbackName) {
                finalHTML = finalHTML.replace(
                    new RegExp('\\\\$\\\\{' + callbackName + '\\\\}', 'g'),
                    callbackHandler(data.hook, callbackName)
                );
            });

            const holder = document.createElement('div');
            holder.innerHTML = finalHTML.trim();
            const fragment = document.createDocumentFragment();
            while (holder.firstChild) fragment.appendChild(holder.firstChild);
            if (!placeholder.parentNode) return false;
            placeholder.parentNode.replaceChild(fragment, placeholder);
            return true;
        };

        cui.scanAndInject = function(root) {
            if (cui.scanning) return;
            cui.scanning = true;
            try {
                cui.findPlaceholders(root || document).forEach(function(placeholder) {
                    try {
                        cui.injectPlaceholder(placeholder);
                    } catch (error) {
                        console.error('Token Utils could not render a custom element:', error);
                    }
                });
            } finally {
                cui.scanning = false;
            }
        };

        cui.scheduleScan = function(root) {
            if (cui.scanScheduled) return;
            cui.scanScheduled = true;
            let finished = false;
            const run = function() {
                if (finished) return;
                finished = true;
                cui.scanScheduled = false;
                cui.scanAndInject(root || document);
            };
            if (typeof window.requestAnimationFrame === 'function' && document.visibilityState !== 'hidden') {
                window.requestAnimationFrame(run);
                setTimeout(run, 160);
            } else {
                setTimeout(run, 0);
            }
        };

        cui.updateTemplates = function(newTemplates) {
            Object.assign(cui.templates, newTemplates || {});
            cui.scheduleScan(document);
        };

        cui.installRecovery = function() {
            const target = document.documentElement || document.body;
            if (!target) {
                setTimeout(cui.installRecovery, 50);
                return;
            }
            if (cui.observer && typeof cui.observer.disconnect === 'function') cui.observer.disconnect();
            if (typeof MutationObserver === 'function') {
                cui.observer = new MutationObserver(function() { cui.scheduleScan(document); });
                cui.observer.observe(target, { childList: true, subtree: true, characterData: true });
            }
            if (cui.recoveryTimer) clearInterval(cui.recoveryTimer);
            cui.recoveryTimer = setInterval(function() { cui.scanAndInject(document); }, 1000);

            if (cui.recoveryHandler) {
                window.removeEventListener('load', cui.recoveryHandler);
                window.removeEventListener('pageshow', cui.recoveryHandler);
                window.removeEventListener('focus', cui.recoveryHandler);
                window.removeEventListener('online', cui.recoveryHandler);
                window.removeEventListener('popstate', cui.recoveryHandler);
                window.removeEventListener('hashchange', cui.recoveryHandler);
                window.removeEventListener('orientationchange', cui.recoveryHandler);
                window.removeEventListener('resume', cui.recoveryHandler);
                document.removeEventListener('visibilitychange', cui.recoveryHandler);
                document.removeEventListener('webkitvisibilitychange', cui.recoveryHandler);
                document.removeEventListener('readystatechange', cui.recoveryHandler);
            }
            cui.recoveryHandler = function() { cui.scheduleScan(document); };
            window.addEventListener('load', cui.recoveryHandler);
            window.addEventListener('pageshow', cui.recoveryHandler);
            window.addEventListener('focus', cui.recoveryHandler);
            window.addEventListener('online', cui.recoveryHandler);
            window.addEventListener('popstate', cui.recoveryHandler);
            window.addEventListener('hashchange', cui.recoveryHandler);
            window.addEventListener('orientationchange', cui.recoveryHandler);
            window.addEventListener('resume', cui.recoveryHandler);
            document.addEventListener('visibilitychange', cui.recoveryHandler);
            document.addEventListener('webkitvisibilitychange', cui.recoveryHandler);
            document.addEventListener('readystatechange', cui.recoveryHandler);
            cui.scheduleScan(document);
        };

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', cui.installRecovery, { once: true });
        } else {
            cui.installRecovery();
        }
    })();
    """

    # ==================== NAMESPACED STYLES + HELPERS ====================
    NTU_ACCENT = "#5865f2"
    NTU_CSS = """
    .ntu{width:100%;box-sizing:border-box;font-family:inherit;color:inherit;text-align:left;white-space:normal;line-height:1.35}
    .ntu *{box-sizing:border-box}
    .ntu-hero{position:relative;overflow:hidden;border-radius:16px;padding:18px;
      background:radial-gradient(120% 160% at 0% 0%,rgba(88,101,242,.30) 0%,rgba(88,101,242,0) 55%),
                 radial-gradient(120% 160% at 100% 100%,rgba(35,165,90,.16) 0%,rgba(35,165,90,0) 55%),rgba(255,255,255,.03);
      border:1px solid rgba(255,255,255,.08)}
    .ntu-hero:after{content:"";position:absolute;right:-60px;top:-60px;width:180px;height:180px;border-radius:50%;border:24px solid rgba(88,101,242,.08);pointer-events:none}
    .ntu-hero-top{display:flex;align-items:center;gap:14px}
    .ntu-logo{width:52px;height:52px;border-radius:14px;flex:none;overflow:hidden;display:grid;place-items:center;
      background:linear-gradient(135deg,#5865f2,#23a55a);box-shadow:0 8px 24px rgba(88,101,242,.35)}
    .ntu-logo img{width:100%;height:100%;object-fit:cover;display:block}
    .ntu-title{font-size:20px;font-weight:800;letter-spacing:-.01em;line-height:1.1;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
    .ntu-ver{font-size:11px;font-weight:800;padding:2px 9px;border-radius:999px;background:rgba(88,101,242,.18);color:#c7cdff;border:1px solid rgba(88,101,242,.4)}
    .ntu-by{font-size:12px;color:#94a3b8;margin-top:4px}
    .ntu-by b{color:#e2e8ff;font-weight:700}
    .ntu-by a{color:#c7cdff;text-decoration:none;border-bottom:1px solid rgba(199,205,255,.4)}
    .ntu-by a:hover{color:#fff}
    .ntu-hero-status{display:flex;align-items:center;gap:10px;margin-top:16px;flex-wrap:wrap}
    .ntu-pill{display:inline-flex;align-items:center;gap:7px;padding:5px 12px;border-radius:999px;font-size:12px;font-weight:800;
      color:#cbd5e1;background:rgba(148,163,184,.12);border:1px solid rgba(148,163,184,.28)}
    .ntu-dot{width:8px;height:8px;border-radius:50%;background:currentColor}
    .ntu-pill[data-state=running]{color:#4ade80;background:rgba(35,165,90,.12);border-color:rgba(35,165,90,.4)}
    .ntu-pill[data-state=running] .ntu-dot{animation:ntupulse 1.6s infinite}
    .ntu-pill[data-state=stopped]{color:#f87171;background:rgba(242,63,67,.12);border-color:rgba(242,63,67,.4)}
    @keyframes ntupulse{0%{box-shadow:0 0 0 0 rgba(74,222,128,.55)}70%{box-shadow:0 0 0 8px rgba(74,222,128,0)}100%{box-shadow:0 0 0 0 rgba(74,222,128,0)}}
    .ntu-sub{font-size:12px;color:#94a3b8}
    .ntu-sec{display:flex;align-items:center;gap:12px}
    .ntu-sec-bar{width:4px;align-self:stretch;min-height:34px;border-radius:4px;flex:none;background:linear-gradient(180deg,#5865f2,#23a55a)}
    .ntu-sec-t{font-size:16px;font-weight:800;line-height:1.2}
    .ntu-sec-s{font-size:12px;color:#94a3b8;margin-top:2px}
    .ntu-acc{position:relative;width:100%}
    .ntu-acc-top{position:absolute;top:-2px;right:0;display:inline-flex;align-items:center;gap:6px;z-index:5;
      background:rgba(20,20,26,.7);padding:3px 7px;border-radius:9px;border:1px solid rgba(255,255,255,.1)}
    .ntu-acc-counter{font-family:ui-monospace,Consolas,monospace;font-size:12px;min-width:38px;text-align:center}
    .ntu-acc-nav{width:24px;height:26px;display:inline-flex;align-items:center;justify-content:center;border:1px solid rgba(255,255,255,.14);
      background:rgba(255,255,255,.05);border-radius:7px;cursor:pointer;font-size:16px;line-height:1;color:inherit}
    .ntu-acc-nav:disabled{opacity:.4;cursor:not-allowed}
    .ntu-acc-head{display:grid;grid-template-columns:minmax(150px,1.5fr) 92px minmax(300px,2.4fr);gap:10px;
      padding:10px 12px;margin-top:34px;background:rgba(255,255,255,.06);border-radius:9px;font-size:11px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:#94a3b8}
    .ntu-acc-rows{display:flex;flex-direction:column}
    .ntu-acc-row{display:grid;grid-template-columns:minmax(150px,1.5fr) 92px minmax(300px,2.4fr);gap:10px;align-items:center;
      padding:12px;border-bottom:1px solid rgba(255,255,255,.06)}
    .ntu-acc-row[data-off="1"]{opacity:.55}
    .ntu-acc-id{display:flex;align-items:center;gap:10px;min-width:0}
    .ntu-acc-av{width:34px;height:34px;border-radius:10px;object-fit:cover;flex:0 0 auto;background:rgba(255,255,255,.08)}
    .ntu-acc-idtx{display:flex;flex-direction:column;min-width:0}
    .ntu-acc-name{font-size:14px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ntu-acc-user{font-size:11px;opacity:.6;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ntu-acc-cs{font-size:11px;color:#94a3b8;opacity:.85;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:1px}
    .ntu-modal-label{display:block;font-size:11px;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:.04em;margin:12px 0 6px}
    .ntu-tag{display:inline-flex;align-items:center;gap:6px;padding:4px 9px;border-radius:999px;font-size:11px;font-weight:700;white-space:nowrap}
    .ntu-tag .ntu-dot{width:7px;height:7px}
    .ntu-plat{font-size:12px;font-weight:600;opacity:.85}
    .ntu-ctrls{display:flex;align-items:center;gap:6px;flex-wrap:wrap;min-width:0}
    .ntu-sel{height:32px;border:1px solid rgba(255,255,255,.14);background:rgba(10,12,20,.5);color:inherit;border-radius:8px;
      padding:0 8px;font-size:12px;font-family:inherit;cursor:pointer;min-width:84px}
    .ntu-sel:focus{outline:2px solid rgba(88,101,242,.6);outline-offset:1px}
    .ntu-btn{height:32px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.06);color:inherit;border-radius:8px;
      padding:0 11px;font-size:12px;font-weight:700;cursor:pointer;white-space:nowrap}
    .ntu-btn:hover{background:rgba(255,255,255,.1)}
    .ntu-btn-on{background:rgba(35,165,90,.22);border-color:rgba(35,165,90,.45)}
    .ntu-btn-off{background:rgba(242,63,67,.16);border-color:rgba(242,63,67,.4)}
    .ntu-btn-menu{width:32px;height:32px;padding:0;display:inline-flex;align-items:center;justify-content:center;font-size:16px;flex:0 0 auto}
    .ntu-cp{position:relative;padding-right:118px;min-height:40px}
    .ntu-cp .ntu-acc-top{top:2px}
    .ntu-cp[data-page="1"] .ntu-cp-p0{display:none}
    .ntu-cp:not([data-page="1"]) .ntu-cp-p1{display:none}
    .ntu-acc-head.ntu-px-grid,.ntu-acc-row.ntu-px-row{grid-template-columns:minmax(180px,2.2fr) 110px minmax(150px,1fr)}
    .ntu-acc-head.ntu-px-grid{margin-top:0}
    [data-ntu-pghide="1"]{display:none!important;pointer-events:none!important}
    .ntu-px-str{font-family:ui-monospace,Consolas,monospace;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
    .ntu-px-ctl{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:6px 0 10px}
    .ntu-px-lbl{font-size:11px;font-weight:700;color:#94a3b8;text-transform:uppercase;letter-spacing:.04em}
    .ntu-px-sw{display:inline-flex;align-items:center;gap:8px;height:32px;padding:0 11px;border:1px solid rgba(255,255,255,.14);
      border-radius:8px;background:rgba(255,255,255,.06);font-size:12px;font-weight:700;cursor:pointer;user-select:none;white-space:nowrap}
    .ntu-px-sw input{margin:0;width:15px;height:15px;accent-color:#5865f2;cursor:pointer}
    .ntu-px-sw[data-on="1"]{background:rgba(35,165,90,.22);border-color:rgba(35,165,90,.45)}
    .ntu-px-ctl .ntu-px-sp{flex:1 1 auto}
    .ntu-btn.ntu-btn-primary,.ntu-btn.ntu-btn-primary:hover{background:linear-gradient(135deg,#5865f2,#4752c4);border-color:transparent;color:#fff}
    .ntu-btn.ntu-btn-primary:hover{filter:brightness(1.1)}
    .ntu-px-ctl .ntu-btn:disabled{opacity:.6;cursor:wait}
    .ntu-acc-empty{padding:26px;text-align:center;font-size:13px;color:#94a3b8;border:1px dashed rgba(255,255,255,.12);border-radius:10px;margin-top:4px}
    .ntu-ov{position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;
      background:rgba(0,0,0,.72);backdrop-filter:blur(5px)}
    .ntu-modal{width:min(430px,calc(100vw - 28px));max-height:calc(100vh - 36px);overflow:auto;padding:22px;background:#101214;
      border:1px solid rgba(255,255,255,.13);border-radius:14px;box-shadow:0 24px 70px rgba(0,0,0,.55);color:#e5e7eb}
    .ntu-modal h3{margin:0;font-size:18px;font-weight:800;letter-spacing:-.01em}
    .ntu-modal-note{font-size:12px;color:#94a3b8;margin:8px 0 14px;line-height:1.45}
    .ntu-modal input[type=password],.ntu-modal input[type=text],.ntu-modal textarea{width:100%;box-sizing:border-box;
      padding:11px 12px;border:1px solid rgba(255,255,255,.18);border-radius:10px;background:rgba(8,12,20,.5);color:inherit;
      font:inherit;font-size:14px;outline:none}
    .ntu-modal textarea{resize:vertical;min-height:150px;line-height:1.4}
    .ntu-modal input:focus,.ntu-modal textarea:focus{border-color:rgba(88,101,242,.8);box-shadow:0 0 0 3px rgba(88,101,242,.16)}
    .ntu-modal-err{display:none;margin-top:9px;font-size:12px;color:#fca5a5}
    .ntu-modal-prog{margin-top:10px;font-size:12px;color:#94a3b8;min-height:16px}
    .ntu-modal-row{display:flex;gap:8px;justify-content:flex-end;margin-top:16px;flex-wrap:wrap}
    .ntu-mbtn{padding:9px 14px;border-radius:9px;border:1px solid rgba(255,255,255,.14);background:transparent;color:#e5e7eb;font:inherit;font-weight:700;cursor:pointer}
    .ntu-mbtn-primary{background:linear-gradient(135deg,#5865f2,#4752c4);border-color:transparent;color:#fff}
    .ntu-mbtn-danger{color:#f23f43;border-color:rgba(242,63,67,.5)}
    .ntu-mbtn:disabled{opacity:.6;cursor:wait}
    .ntu-info-head{display:flex;align-items:center;gap:12px;margin:4px 0 14px}
    .ntu-info-av{width:52px;height:52px;border-radius:14px;object-fit:cover;background:rgba(255,255,255,.08)}
    .ntu-info-grid{display:flex;flex-direction:column;gap:9px;margin-bottom:6px}
    .ntu-info-item{display:flex;justify-content:space-between;gap:12px;font-size:13px;padding:8px 10px;border-radius:8px;background:rgba(255,255,255,.035)}
    .ntu-info-item span:first-child{color:#94a3b8}
    .ntu-info-item span:last-child{font-weight:600;text-align:right;overflow-wrap:anywhere}
    @media (max-width:900px){
      .ntu-acc-head{display:none}
      .ntu-acc-row{grid-template-columns:1fr 1fr;gap:10px 14px;margin-bottom:10px;border:1px solid rgba(255,255,255,.08);border-radius:12px}
      .ntu-acc-id{grid-column:1 / -1}
      .ntu-ctrls{grid-column:1 / -1}
      .ntu-acc-row.ntu-px-row{grid-template-columns:1fr}
    }
    @media (max-width:480px){
      .ntu-acc-row{grid-template-columns:1fr}
      .ntu-sel{flex:1 1 calc(50% - 6px)}
    }
    """

    NTU_HELPERS_JS = """
    (function(){
      var NS = window.ntuShell = window.ntuShell || {};
      var css = __NTU_CSS__;
      var st = document.getElementById('ntu-style');
      if(!st){ st = document.createElement('style'); st.id='ntu-style'; (document.head||document.documentElement).appendChild(st); }
      st.textContent = css;

      function allK(k){ return document.querySelectorAll('[data-ntu-k="'+k+'"]'); }
      function setText(k,v){ var e=allK(k); for(var i=0;i<e.length;i++){ if(e[i].textContent!==v) e[i].textContent=v; } }
      function clearEl(el){ while(el && el.firstChild) el.removeChild(el.firstChild); }

      // ---------- live values (hero + section) ----------
      var U = window.ntuUI = window.ntuUI || {};
      U.apply = function(){
        var s = U.state; if(!s) return;
        var pills = allK('pill');
        for(var i=0;i<pills.length;i++) pills[i].setAttribute('data-state', s.pill || 'stopped');
        setText('label', s.label || '');
        setText('sub', s.sub || '');
        setText('totals', s.totals || '');
        setText('proxy_sub', s.proxy_sub || '');
        if(s.card_pager_id && window.ntuCardPager) window.ntuCardPager.serverSet(s.card_pager_id, s.card_page || 0);
      };
      U.update = function(s){ U.state = s; U.apply(); };

      // ---------- accounts pager ----------
      var A = window.ntuAccounts = window.ntuAccounts || { states:{} };
      A.states = A.states || {};
      A.pageSize = 8;
      A.STATUS = [['online','Online'],['idle','Idle'],['dnd','DND']];
      A.PLATFORM = __NTU_PLATFORM_OPTIONS__;
      A.TLS = __NTU_TLS_OPTIONS__;
      A.COLORS = { online:'#23a55a', idle:'#f0b232', dnd:'#f23f43', offline:'#8a8f98' };

      A.update = function(pagerId, rows){
        var prev = A.states[pagerId] || { page:0 };
        prev.rows = Array.isArray(rows) ? rows : [];
        var totalPages = Math.max(1, Math.ceil(prev.rows.length / A.pageSize));
        prev.page = Math.min(Math.max(0, prev.page||0), totalPages-1);
        prev.sig = JSON.stringify(prev.rows) + '|' + prev.page;
        A.states[pagerId] = prev;
        A.render(pagerId);
      };
      A.move = function(pagerId, dir){
        var s = A.states[pagerId]; if(!s) return;
        var totalPages = Math.max(1, Math.ceil((s.rows||[]).length / A.pageSize));
        s.page = Math.min(Math.max(0, (s.page||0)+dir), totalPages-1);
        s.sig = JSON.stringify(s.rows) + '|' + s.page;
        A.render(pagerId);
      };
      A.rowAction = function(pagerId, rowId, action, value){
        var root = document.getElementById(pagerId); if(!root) return;
        var proxy = root.querySelector('[data-ntu-action-proxy]'); if(!proxy) return;
        var payload = JSON.stringify({ id:String(rowId||''), action:String(action||''), value: value==null?'':String(value) });
        proxy.value = payload;
        proxy.setAttribute('value', payload);
        proxy.click();
      };
      A.mkSelect = function(pairs, selected, onchange){
        var sel = document.createElement('select');
        sel.className = 'ntu-sel';
        pairs.forEach(function(p){
          var o = document.createElement('option');
          o.value = p[0]; o.textContent = p[1];
          if(p[0] === selected) o.selected = true;
          sel.appendChild(o);
        });
        sel.value = selected;
        sel.addEventListener('change', onchange);
        sel.addEventListener('click', function(e){ e.stopPropagation(); });
        return sel;
      };
      A.render = function(pagerId){
        var root = document.getElementById(pagerId); if(!root) return;
        var state = A.states[pagerId] || { rows:[], page:0 };
        var rows = Array.isArray(state.rows) ? state.rows : [];
        var totalPages = Math.max(1, Math.ceil(rows.length / A.pageSize));
        state.page = Math.min(Math.max(0, state.page||0), totalPages-1);
        root.dataset.ntuSig = state.sig || '';

        var counter = root.querySelector('[data-ntu-counter]');
        var prev = root.querySelector('[data-ntu-prev]');
        var next = root.querySelector('[data-ntu-next]');
        var body = root.querySelector('[data-ntu-rows]');
        if(!counter || !prev || !next || !body) return;
        counter.textContent = (state.page+1) + ' / ' + totalPages;
        prev.disabled = state.page === 0;
        next.disabled = state.page >= totalPages-1;
        clearEl(body);

        if(rows.length === 0){
          var empty = document.createElement('div');
          empty.className = 'ntu-acc-empty';
          empty.textContent = 'No accounts yet. Use "Add Token" or "Add Multiple" above.';
          body.appendChild(empty);
          return;
        }

        var pageRows = rows.slice(state.page*A.pageSize, (state.page+1)*A.pageSize);
        pageRows.forEach(function(item){
          var row = document.createElement('div');
          row.className = 'ntu-acc-row';
          var off = (!item.enabled || !item.online) ? '1' : '0';
          row.setAttribute('data-off', off);

          // identity
          var ident = document.createElement('div');
          ident.className = 'ntu-acc-id';
          var av = document.createElement('img');
          av.className = 'ntu-acc-av';
          av.src = item.avatar_url || '';
          av.alt = '';
          av.referrerPolicy = 'no-referrer';
          var idtx = document.createElement('div');
          idtx.className = 'ntu-acc-idtx';
          var nm = document.createElement('span');
          nm.className = 'ntu-acc-name';
          nm.textContent = item.display_name || 'Account';
          var us = document.createElement('span');
          us.className = 'ntu-acc-user';
          us.textContent = item.username ? ('@'+item.username) : (item.valid===false ? 'invalid token' : '');
          idtx.appendChild(nm); idtx.appendChild(us);
          if(item.custom_status){
            var cs = document.createElement('span');
            cs.className = 'ntu-acc-cs';
            cs.textContent = item.custom_status;
            cs.title = item.custom_status;
            idtx.appendChild(cs);
          }
          ident.appendChild(av); ident.appendChild(idtx);

          // status tag
          var tag = document.createElement('span');
          tag.className = 'ntu-tag';
          var isOnline = item.enabled && item.online;
          var tagKey = isOnline ? (item.status||'online') : 'offline';
          var color = A.COLORS[tagKey] || A.COLORS.offline;
          tag.style.color = color;
          tag.style.background = 'rgba(148,163,184,.12)';
          var tdot = document.createElement('span');
          tdot.className = 'ntu-dot';
          tdot.style.background = color;
          var tlabel = document.createElement('span');
          if(item.valid === false) tlabel.textContent = 'Invalid';
          else if(!item.enabled) tlabel.textContent = 'Disabled';
          else if(isOnline) tlabel.textContent = ({online:'Online',idle:'Idle',dnd:'DND'})[item.status] || 'Online';
          else tlabel.textContent = item.conn || 'Offline';
          tag.appendChild(tdot); tag.appendChild(tlabel);

          // controls
          var ctrls = document.createElement('div');
          ctrls.className = 'ntu-ctrls';
          var statusSel = A.mkSelect(A.STATUS, item.status || 'online', function(){
            A.rowAction(pagerId, item.id, 'status', this.value);
          });
          var setBtn = document.createElement('button');
          setBtn.type = 'button'; setBtn.className = 'ntu-btn'; setBtn.textContent = 'Set Status';
          setBtn.addEventListener('click', function(e){ e.stopPropagation(); A.rowAction(pagerId, item.id, 'custom-status', ''); });
          var platformSel = A.mkSelect(A.PLATFORM, item.platform || 'desktop', function(){
            A.rowAction(pagerId, item.id, 'platform', this.value);
          });
          platformSel.title = 'Client platform (desktop / web / mobile / VR)';
          var tlsSel = A.mkSelect(A.TLS, item.tls_profile || 'default', function(){
            A.rowAction(pagerId, item.id, 'tls', this.value);
          });
          tlsSel.title = 'TLS fingerprint profile';
          var toggleBtn = document.createElement('button');
          toggleBtn.type = 'button';
          toggleBtn.className = 'ntu-btn ' + (item.enabled ? 'ntu-btn-on' : 'ntu-btn-off');
          toggleBtn.textContent = item.enabled ? 'Disable' : 'Enable';
          toggleBtn.disabled = (item.valid === false) && !item.enabled;
          toggleBtn.addEventListener('click', function(e){ e.stopPropagation(); A.rowAction(pagerId, item.id, 'toggle', ''); });
          ctrls.appendChild(statusSel); ctrls.appendChild(setBtn);
          ctrls.appendChild(platformSel); ctrls.appendChild(tlsSel);
          ctrls.appendChild(toggleBtn);

          // menu (small, sits next to Enable/Disable)
          var menuBtn = document.createElement('button');
          menuBtn.type = 'button'; menuBtn.className = 'ntu-btn ntu-btn-menu'; menuBtn.title = 'Account details';
          menuBtn.textContent = String.fromCharCode(8942);
          menuBtn.addEventListener('click', function(e){ e.stopPropagation(); A.rowAction(pagerId, item.id, 'info', ''); });
          ctrls.appendChild(menuBtn);

          row.appendChild(ident); row.appendChild(tag); row.appendChild(ctrls);
          body.appendChild(row);
        });
      };
      A.ensure = function(){
        Object.keys(A.states).forEach(function(pid){
          var r = document.getElementById(pid);
          if(r && r.dataset.ntuSig !== (A.states[pid].sig || '')) A.render(pid);
        });
      };

      // ---------- card pager (Token Management: page 1 tokens / page 2 proxies) ----------
      // Only CUI parts tagged data-ntu-cardpage-of / data-ntu-cardpage are
      // toggled, here in JS. No native element is ever shown/hidden on a page
      // switch (a runtime visible toggle crashed Nighty's card re-render);
      // 'card-page' just tells Python which page is current.
      var C = window.ntuCardPager = window.ntuCardPager || { states:{} };
      C.states = C.states || {};
      C.get = function(id){
        var s = C.states[id];
        if(!s){ s = C.states[id] = { page:0, pages:2, localAt:0 }; }
        return s;
      };
      C.apply = function(id){
        var s = C.get(id);
        var root = document.getElementById(id);
        if(root){
          if(root.getAttribute('data-page') !== String(s.page)) root.setAttribute('data-page', String(s.page));
          var counter = root.querySelector('[data-ntu-counter]');
          var txt = (s.page+1) + ' / ' + s.pages;
          if(counter && counter.textContent !== txt) counter.textContent = txt;
          var prev = root.querySelector('[data-ntu-prev]'); if(prev) prev.disabled = s.page === 0;
          var next = root.querySelector('[data-ntu-next]'); if(next) next.disabled = s.page >= s.pages-1;
        }
        var parts = document.querySelectorAll('[data-ntu-cardpage-of="'+id+'"]');
        for(var i=0;i<parts.length;i++){
          var want = parts[i].getAttribute('data-ntu-cardpage') === String(s.page) ? '' : 'none';
          if(parts[i].style.display !== want) parts[i].style.display = want;
        }
        if(root && parts.length) C.natives(root, parts[parts.length-1], s.page !== 0);
      };
      // Page-1 native buttons (Add Token / Add Multiple / Refresh) sit after
      // our CUI parts in the same card. Their nodes are found from the lowest
      // common ancestor of the CardPager root and the last paged part (that
      // ancestor is inside the card, so the walk never leaves it): every
      // later child of it that holds no .ntu element of ours is a native
      // item. Hidden with a data attribute + CSS rule and inline display /
      // pointer-events only; the nodes stay in place, so Nighty's re-diff
      // still finds them. Nighty's `visible` flag is never touched.
      C.natives = function(root, lastPart, hide){
        var anc = [], n = root;
        while(n){ anc.push(n); n = n.parentElement; }
        var lca = lastPart, item = null;
        while(lca && anc.indexOf(lca) < 0){ item = lca; lca = lca.parentElement; }
        if(!lca || !item || lca === document.body || lca === document.documentElement) return;
        for(var sib = item.nextElementSibling; sib; sib = sib.nextElementSibling){
          if(sib.classList.contains('ntu') || sib.querySelector('.ntu')) continue;
          var on = sib.getAttribute('data-ntu-pghide') === '1';
          if(hide && !on){
            sib.setAttribute('data-ntu-pghide', '1');
            sib.style.display = 'none'; sib.style.pointerEvents = 'none';
            sib.setAttribute('aria-hidden', 'true');
          } else if(!hide && on){
            sib.removeAttribute('data-ntu-pghide');
            sib.style.display = ''; sib.style.pointerEvents = '';
            sib.removeAttribute('aria-hidden');
          }
        }
      };
      C.move = function(id, dir){
        var s = C.get(id);
        var np = Math.min(Math.max(0, s.page + dir), s.pages-1);
        if(np === s.page) return;
        s.page = np; s.localAt = Date.now();
        C.apply(id);
        A.rowAction(id, id, 'card-page', np);
      };
      C.serverSet = function(id, page){
        var s = C.get(id);
        // A local click wins for a moment so a stale push cannot snap it back
        // before Python has applied it.
        if(Date.now() - (s.localAt||0) < 2500){ C.apply(id); return; }
        s.page = Math.min(Math.max(0, parseInt(page,10) || 0), s.pages-1);
        C.apply(id);
      };
      C.ensure = function(){ Object.keys(C.states).forEach(C.apply); };

      // ---------- proxy pager ----------
      var P = window.ntuProxies = window.ntuProxies || { states:{} };
      P.states = P.states || {};
      P.COLORS = { valid:'#23a55a', invalid:'#f23f43', unchecked:'#8a8f98', testing:'#f0b232' };
      P.ROTATION = [['off','Off'],['round','Round-robin'],['random','Random']];
      P.update = function(pagerId, rows, ctl){
        var prev = P.states[pagerId] || {};
        prev.rows = Array.isArray(rows) ? rows : [];
        if(ctl && typeof ctl === 'object') prev.ctl = ctl;
        prev.sig = JSON.stringify(prev.rows);
        prev.ctlSig = JSON.stringify(prev.ctl || {});
        P.states[pagerId] = prev;
        P.renderCtl(pagerId, true);
        P.render(pagerId);
      };
      // Page-2 card controls. Rebuilt only when their state changes so an
      // open <select> is not closed by unrelated refreshes. A local click
      // marks the box dirty: the timer leaves it alone and the next server
      // push rebuilds it from the saved settings (reverts a failed save).
      P.renderCtl = function(pagerId, fromServer){
        var root = document.getElementById(pagerId); if(!root) return;
        var box = root.querySelector('[data-ntu-px-ctl]'); if(!box) return;
        var state = P.states[pagerId] || {};
        var ctl = state.ctl || { rotation:'off', enabled:false, test_all:false };
        var sig = state.ctlSig || JSON.stringify(ctl);
        var dirty = box.dataset.ntuDirty === '1';
        if(box.firstChild){
          if(dirty && !fromServer) return;
          if(!dirty && box.dataset.ntuSig === sig) return;
        }
        box.dataset.ntuSig = sig;
        box.dataset.ntuDirty = '0';
        clearEl(box);
        function act(action, value){ box.dataset.ntuDirty = '1'; A.rowAction(pagerId, pagerId, action, value); }

        var lbl = document.createElement('span');
        lbl.className = 'ntu-px-lbl'; lbl.textContent = 'Rotation';
        var rot = A.mkSelect(P.ROTATION, ctl.rotation || 'off', function(){
          act('rotation', this.value);
        });
        rot.title = 'Proxy rotation';

        var sw = document.createElement('label');
        sw.className = 'ntu-px-sw';
        sw.setAttribute('data-on', ctl.enabled ? '1' : '0');
        var cb = document.createElement('input');
        cb.type = 'checkbox'; cb.checked = !!ctl.enabled;
        cb.addEventListener('click', function(e){ e.stopPropagation(); });
        cb.addEventListener('change', function(){
          sw.setAttribute('data-on', cb.checked ? '1' : '0');
          act('route-toggle', cb.checked ? 'on' : 'off');
        });
        var swt = document.createElement('span');
        swt.textContent = 'Route accounts through proxies';
        sw.appendChild(cb); sw.appendChild(swt);

        var sp = document.createElement('span'); sp.className = 'ntu-px-sp';

        var addBtn = document.createElement('button');
        addBtn.type = 'button'; addBtn.className = 'ntu-btn ntu-btn-primary'; addBtn.textContent = 'Add Proxy';
        addBtn.addEventListener('click', function(e){ e.stopPropagation(); A.rowAction(pagerId, pagerId, 'add-proxy', ''); });
        var testBtn = document.createElement('button');
        testBtn.type = 'button'; testBtn.className = 'ntu-btn';
        testBtn.textContent = ctl.test_all ? 'Testing...' : 'Test All';
        testBtn.disabled = !!ctl.test_all;
        testBtn.addEventListener('click', function(e){
          e.stopPropagation();
          testBtn.disabled = true; testBtn.textContent = 'Testing...';
          act('test-all', '');
        });

        box.appendChild(lbl); box.appendChild(rot); box.appendChild(sw);
        box.appendChild(sp); box.appendChild(addBtn); box.appendChild(testBtn);
      };
      // All proxies in one list (no inner pager: the card header already
      // carries the page counter).
      P.render = function(pagerId){
        var root = document.getElementById(pagerId); if(!root) return;
        P.renderCtl(pagerId, false);
        var state = P.states[pagerId] || { rows:[] };
        var rows = Array.isArray(state.rows) ? state.rows : [];
        root.dataset.ntuSig = state.sig || '';

        var body = root.querySelector('[data-ntu-rows]');
        if(!body) return;
        clearEl(body);

        if(rows.length === 0){
          var empty = document.createElement('div');
          empty.className = 'ntu-acc-empty';
          empty.textContent = 'No proxies yet. Use "Add Proxy" above.';
          body.appendChild(empty);
          return;
        }

        rows.forEach(function(item){
          var row = document.createElement('div');
          row.className = 'ntu-acc-row ntu-px-row';

          var str = document.createElement('div');
          str.className = 'ntu-px-str';
          str.textContent = item.display || '';
          str.title = item.display || '';

          var key = item.testing ? 'testing' : (item.valid === true ? 'valid' : (item.valid === false ? 'invalid' : 'unchecked'));
          var color = P.COLORS[key];
          var tag = document.createElement('span');
          tag.className = 'ntu-tag';
          tag.style.color = color;
          tag.style.background = 'rgba(148,163,184,.12)';
          if(item.last_checked) tag.title = 'Last checked: ' + item.last_checked;
          var tdot = document.createElement('span');
          tdot.className = 'ntu-dot';
          tdot.style.background = color;
          var tlabel = document.createElement('span');
          tlabel.textContent = ({testing:'Testing...', valid:'Valid', invalid:'Invalid', unchecked:'Unchecked'})[key];
          tag.appendChild(tdot); tag.appendChild(tlabel);

          var ctrls = document.createElement('div');
          ctrls.className = 'ntu-ctrls';
          var testBtn = document.createElement('button');
          testBtn.type = 'button'; testBtn.className = 'ntu-btn';
          testBtn.textContent = item.testing ? 'Testing...' : 'Test';
          testBtn.disabled = !!item.testing;
          testBtn.addEventListener('click', function(e){ e.stopPropagation(); A.rowAction(pagerId, item.id, 'proxy-test', ''); });
          var rmBtn = document.createElement('button');
          rmBtn.type = 'button'; rmBtn.className = 'ntu-btn ntu-btn-off'; rmBtn.textContent = 'Remove';
          var armTimer = null;
          rmBtn.addEventListener('click', function(e){
            e.stopPropagation();
            if(rmBtn.getAttribute('data-armed') !== '1'){
              rmBtn.setAttribute('data-armed', '1'); rmBtn.textContent = 'Remove?';
              armTimer = setTimeout(function(){ rmBtn.removeAttribute('data-armed'); rmBtn.textContent = 'Remove'; }, 3000);
              return;
            }
            if(armTimer) clearTimeout(armTimer);
            rmBtn.disabled = true; rmBtn.textContent = 'Removing...';
            A.rowAction(pagerId, item.id, 'proxy-remove', '');
          });
          ctrls.appendChild(testBtn); ctrls.appendChild(rmBtn);

          row.appendChild(str); row.appendChild(tag); row.appendChild(ctrls);
          body.appendChild(row);
        });
      };
      P.ensure = function(){
        Object.keys(P.states).forEach(function(pid){
          var r = document.getElementById(pid);
          if(r) P.renderCtl(pid, false);
          if(r && r.dataset.ntuSig !== (P.states[pid].sig || '')) P.render(pid);
        });
      };

      if(NS.timer) clearInterval(NS.timer);
      NS.timer = setInterval(function(){ try { U.apply(); A.ensure(); P.ensure(); C.ensure(); } catch(e){} }, 1000);
      try { U.apply(); A.ensure(); P.ensure(); C.ensure(); } catch(e){}
    })();
    """

    def ntu_helpers_js():
        platform_options = [[key, PLATFORM_LABELS[key]] for key in VALID_PLATFORMS]
        tls_options = [[key, TLS_PROFILES[key]["label"]] for key in TLS_PROFILES]
        return (
            NTU_HELPERS_JS
            .replace("__NTU_CSS__", json.dumps(NTU_CSS))
            .replace("__NTU_PLATFORM_OPTIONS__", json.dumps(platform_options))
            .replace("__NTU_TLS_OPTIONS__", json.dumps(tls_options))
        )

    def get_cui_templates():
        templates = {}
        for name, definition in CUI.registry.items():
            if definition["type"] != "element":
                continue
            valid_params = definition["init_params"]
            empty_kwargs = {param: None for param in valid_params if param != "self"}
            try:
                templates[name] = definition["class"](**empty_kwargs).html
            except Exception as error:
                print(f"{LOG_PREFIX} Could not build template for {name}: {error}", type_="ERROR")
        return templates

    def build_cui_bootstrap_js(include_helpers=False):
        """One ordered payload so slower browsers cannot miss CUI templates."""
        scripts = [
            "(function(){if(!window.ntuCUIData||"
            "window.ntuCUIData.version!=='token-utils-cui-v1'){"
            + JS_CUI
            + "}else{window.ntuCUIData.installRecovery();}})();"
        ]
        templates = get_cui_templates()
        if templates:
            scripts.append("window.ntuCUIData.updateTemplates(" + json.dumps(templates) + ");")
        if include_helpers:
            scripts.append(ntu_helpers_js())
        scripts.append("""
            (function() {
                function restoreNTU() {
                    if (!window.ntuCUIData) return;
                    try {
                        window.ntuCUIData.installRecovery();
                        window.ntuCUIData.scanAndInject(document);
                    } catch (error) {
                        console.error('Token Utils CUI recovery failed:', error);
                    }
                }
                restoreNTU();
                [50, 150, 400, 1000, 2500, 5000].forEach(function(delay) { setTimeout(restoreNTU, delay); });
                if (!window.__ntuCUIRecoveryEvents) {
                    window.__ntuCUIRecoveryEvents = true;
                    window.addEventListener('load', restoreNTU);
                    window.addEventListener('pageshow', restoreNTU);
                    window.addEventListener('online', restoreNTU);
                    document.addEventListener('visibilitychange', restoreNTU);
                }
            })();
        """)
        return "\n".join(scripts)

    def token_utils_cui_cb(hook_id, func_name, value):
        """Bridge target for CUI element callbacks (e.g. the pager's on_action)."""
        ins_data = CUI.instances.get(hook_id)
        if not ins_data:
            return None
        try:
            cb_func = ins_data["kwargs"].get(func_name)
            if not cb_func:
                return None
            if value is None:
                try:
                    return cb_func()
                except TypeError as error:
                    if any(phrase in str(error) for phrase in ["missing", "required", "positional", "takes exactly", "takes from"]):
                        return cb_func(None)
                    raise
            try:
                return cb_func(str(value))
            except TypeError as error:
                if any(phrase in str(error) for phrase in ["takes 0", "takes no", "0 positional", "takes exactly 0"]):
                    return cb_func()
                raise
        except Exception as error:
            print(f"{LOG_PREFIX} CUI callback '{func_name}' failed: {error}", type_="ERROR")
            return None

    def patch_ui_class(cls):
        """Intercept create_ui_element for our CUI elements; leave others alone.
        Captures the pre-patch method once so our own reloads never stack."""
        if not getattr(cls, "_ntu_cuie_patched", False):
            cls._ntu_prev_cuie = cls.create_ui_element
            cls._ntu_cuie_patched = True

        def p_cuie(self, e_type, **kwargs):
            prev = cls._ntu_prev_cuie
            if hasattr(e_type, "__name__") and CUI.registry.get(e_type.__name__, {}).get("type") == "element":
                instance = e_type(**kwargs)
                ins_data = CUI.instances[instance._hook_id]
                template_props = CUI.registry[e_type.__name__]["init_params"]
                ins_kwargs = ins_data["kwargs"]
                filtered_props = {k: v for k, v in ins_kwargs.items() if k in template_props and not callable(v)}
                cb_names = [k for k, v in ins_kwargs.items() if k in template_props and callable(v)]
                payload = {
                    "type": e_type.__name__,
                    "hook": instance._hook_id,
                    "props": filtered_props,
                    "callbacks": cb_names,
                }
                dc_content = "NTU::" + json.dumps(payload)
                return prev(self, UI.Text, content=dc_content)
            return prev(self, e_type, **kwargs)

        cls.create_ui_element = p_cuie

    try:
        patch_ui_class(Group)
        patch_ui_class(Card)
    except NameError as error:
        print(f"{LOG_PREFIX} UI layout classes unavailable: {error}", type_="ERROR")

    if not getattr(Tab, "_ntu_render_patched", False):
        Tab._ntu_prev_render = Tab.render
        Tab._ntu_render_patched = True

    def ntu_render(self):
        Tab._ntu_prev_render(self)
        try:
            callback_store.register(token_utils_cui_cb)
        except Exception as error:
            print(f"{LOG_PREFIX} Could not register CUI callback: {error}", type_="ERROR")
        evaluate_js(build_cui_bootstrap_js(include_helpers=True))

    Tab.render = ntu_render

    # Forward-declared; assigned once the UI exists. reeval repaints a page that
    # reconnected and lost its browser-side runtime.
    ui_state = {"push_live": None, "push_rows": None, "push_proxies": None}

    def reeval_core():
        """Re-send the CUI bootstrap and repaint live data. Raises on failure.
        Idempotent: JS_CUI installs once (version check), later runs only
        refresh templates and re-scan for NTU:: placeholders."""
        evaluate_js(build_cui_bootstrap_js(include_helpers=True))
        if callable(ui_state["push_live"]):
            ui_state["push_live"]()
        if callable(ui_state["push_rows"]):
            ui_state["push_rows"]()
        if callable(ui_state["push_proxies"]):
            ui_state["push_proxies"]()

    def reeval():
        try:
            reeval_core()
        except Exception as error:
            print(f"{LOG_PREFIX} Could not restore the custom UI after reload: {error}", type_="ERROR")

    # A page refresh (or the first page load after Nighty boots) needs the
    # browser runtime installed again. bot._ntu_ui_reconnect always points at
    # the newest script load; older loads' trampolines call it too.
    bot._ntu_ui_reconnect = reeval

    # python-socketio keeps ONE handler per event, so a plain
    # socketio.on("connect") is silently replaced by Nighty core or any other
    # script. Use the shared multi-listener registry (same convention as
    # VC Manager / CustomUI: socketio._event_registry +
    # socketio._is_multi_listener_patched) so every connect handler runs.
    def ntu_install_multi_listener():
        if getattr(socketio, "_is_multi_listener_patched", False) or isinstance(
            getattr(socketio, "_event_registry", None), dict
        ):
            return  # Another script (or an earlier load) already patched it.
        plain_on = socketio.on
        registry = {}

        def ntu_dispatcher_for(key, message):
            def ntu_dispatch(*args, **kwargs):
                for h in list(socketio._event_registry.get(key, ())):
                    try:
                        ps = inspect.signature(h).parameters.values()
                        va = any(p.kind == p.VAR_POSITIONAL for p in ps)
                        vk = any(p.kind == p.VAR_KEYWORD for p in ps)
                        n = sum(1 for p in ps if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD))
                        names = {p.name for p in ps}
                        h(
                            *(args if va else args[:n]),
                            **(kwargs if vk else {a: b for a, b in kwargs.items() if a in names}),
                        )
                    except Exception as error:
                        print(f"SIO Registry: Error running listener for '{message}': {error}", type_="ERROR")
            return ntu_dispatch

        def ntu_patched_on(message, namespace=None):
            def deco(func):
                k = (message, namespace)
                if k not in socketio._event_registry:
                    socketio._event_registry[k] = []
                    dispatch = ntu_dispatcher_for(k, message)
                    if namespace:
                        plain_on(message, namespace=namespace)(dispatch)
                    else:
                        plain_on(message)(dispatch)
                if getattr(func, "_is_cui_con", False):
                    socketio._event_registry[k] = [
                        h for h in socketio._event_registry[k] if not getattr(h, "_is_cui_con", False)
                    ]
                if func not in socketio._event_registry[k]:
                    socketio._event_registry[k].append(func)
                return func
            return deco

        # Carry over a connect handler registered before the patch (Flask-SocketIO
        # wraps handlers with functools.wraps, so __wrapped__ is the original).
        # Without this, installing our dispatcher would evict Nighty core's own
        # connect handler. Best effort: unknown internals are left alone.
        existing = []
        try:
            server = getattr(socketio, "server", None)
            server_handlers = getattr(server, "handlers", None)
            if isinstance(server_handlers, dict):
                h = (server_handlers.get("/") or {}).get("connect")
                if callable(h):
                    existing.append(getattr(h, "__wrapped__", None))
            if not existing:
                for entry in list(getattr(socketio, "handlers", None) or ()):
                    if isinstance(entry, tuple) and len(entry) >= 3 and entry[0] == "connect" and entry[2] in (None, "/"):
                        existing.append(getattr(entry[1], "__wrapped__", None))
        except Exception:
            existing = []
        existing = [
            h for h in existing
            if callable(h) and getattr(h, "__name__", "") != "ntu_ui_connect_trampoline"
        ]

        socketio._event_registry = registry
        socketio.on = ntu_patched_on
        socketio._is_multi_listener_patched = True
        socketio._is_ntu_multi_listener_patched = True
        if existing:
            registry[("connect", None)] = []
            plain_on("connect")(ntu_dispatcher_for(("connect", None), "connect"))
            for h in existing:
                if h not in registry[("connect", None)]:
                    registry[("connect", None)].append(h)

    conn_state = getattr(bot, "_ntu_ui_conn_state", None)
    if not isinstance(conn_state, dict):
        conn_state = {"sid": None, "last": 0.0}
        bot._ntu_ui_conn_state = conn_state

    def ntu_ui_on_connect(*_args):
        """Re-boot the CUI runtime once per NEW socket session."""
        try:
            from flask import request
            sid = request.sid
        except Exception:
            sid = None
        now = time.monotonic()
        if sid is not None:
            if sid == conn_state["sid"]:
                return
            conn_state["sid"] = sid
        elif now - conn_state["last"] < 2.0:
            return
        conn_state["last"] = now
        handler = getattr(bot, "_ntu_ui_reconnect", None)
        if callable(handler):
            handler()

    ntu_ui_on_connect._ntu_ui_con = True

    try:
        ntu_install_multi_listener()
        reg = getattr(socketio, "_event_registry", None)
        if isinstance(reg, dict):
            # Drop this script's handlers from earlier loads (including the
            # V0.0.8 trampoline) so a reload never stacks duplicate reboots.
            for k in list(reg):
                if k[0] == "connect":
                    reg[k] = [
                        h for h in reg[k]
                        if not getattr(h, "_ntu_ui_con", False)
                        and getattr(h, "__name__", "") != "ntu_ui_connect_trampoline"
                    ]
        socketio.on("connect")(ntu_ui_on_connect)
        bot._ntu_ui_connect_registered = True
    except NameError:
        pass
    except Exception as error:
        print(f"{LOG_PREFIX} Could not register UI reconnect hook: {error}", type_="ERROR")

    # Fallback for when no connect event ever reaches us (the webview was not
    # ready when the script loaded and the socket hook was missed): re-send the
    # idempotent bootstrap every 5s for the first 2 minutes, then every 30s.
    # Rows are only re-pushed when the rendered pager is missing or stale, so a
    # healthy tab is never rebuilt under the user (open selects stay open).
    def heal_once():
        evaluate_js(build_cui_bootstrap_js(include_helpers=True))
        if callable(ui_state["push_live"]):
            ui_state["push_live"]()
        evaluate_js(
            "(function(id, rows){"
            "var A = window.ntuAccounts; if (!A || !A.update) return;"
            "var root = document.getElementById(id); if (!root) return;"
            "var s = A.states && A.states[id];"
            "var body = root.querySelector('[data-ntu-rows]');"
            "if (s && body && body.childNodes.length &&"
            " root.dataset.ntuSig === JSON.stringify(rows) + '|' + (s.page || 0)) return;"
            "A.update(id, rows);"
            "})(" + json.dumps(ACCOUNTS_PAGER_ID) + ", " + json.dumps(account_rows_payload()) + ")"
        )
        evaluate_js(
            "(function(id, rows){"
            "var P = window.ntuProxies; if (!P || !P.update) return;"
            "var root = document.getElementById(id); if (!root) return;"
            "var s = P.states && P.states[id];"
            "var body = root.querySelector('[data-ntu-rows]');"
            "if (s && body && body.childNodes.length &&"
            " root.dataset.ntuSig === JSON.stringify(rows) + '|' + (s.page || 0)) return;"
            "P.update(id, rows);"
            "})(" + json.dumps(PROXY_PAGER_ID) + ", " + json.dumps(proxy_rows_payload()) + ")"
        )

    async def ui_bootstrap_heal_loop():
        started = time.monotonic()
        last_error_at = 0.0
        while getattr(bot, runtime_key, None) is runtime_state:
            elapsed = time.monotonic() - started
            await asyncio.sleep(5 if elapsed < 120 else 30)
            if getattr(bot, runtime_key, None) is not runtime_state:
                return
            try:
                heal_once()
            except asyncio.CancelledError:
                raise
            except Exception as error:
                now = time.monotonic()
                if now - last_error_at >= 60:
                    last_error_at = now
                    print(f"{LOG_PREFIX} UI bootstrap re-injection failed: {error}", type_="ERROR")

    # ==================== CUI DISPLAY ELEMENTS ====================
    @cui_new(type="element")
    class Hero:
        _init_params = ["self", "version"]

        def __init__(self, version="0.0.2"):
            self.html = """
                <div class="ntu ntu-hero">
                    <div class="ntu-hero-top">
                        <div class="ntu-logo"><img src="https://i.imgur.com/KyufvdV.png" alt="Token Utils" referrerpolicy="no-referrer"></div>
                        <div>
                            <div class="ntu-title">Token Utils <span class="ntu-ver">V${data.version}</span></div>
                            <div class="ntu-by">by <b><a href="https://github.com/xmimiez" target="_blank" rel="noopener noreferrer">Mime</a></b></div>
                        </div>
                    </div>
                    <div class="ntu-hero-status">
                        <span class="ntu-sub" data-ntu-k="sub">Loading accounts...</span>
                    </div>
                </div>
            """

    @cui_new(type="element")
    class Section:
        _init_params = ["self", "title", "subtitle", "subkey"]

        def __init__(self, title="Section", subtitle="", subkey=""):
            self.html = """
                <div class="ntu ntu-sec">
                    <div class="ntu-sec-bar"></div>
                    <div>
                        <div class="ntu-sec-t">${data.title}</div>
                        <div class="ntu-sec-s" data-ntu-k="${data.subkey}">${data.subtitle}</div>
                    </div>
                </div>
            """

    @cui_new(type="element")
    class AccountsPager:
        _init_params = ["self", "pager_id", "on_action"]

        def __init__(self, pager_id=None, on_action=None):
            self.funcs = [on_action]
            self.html = """
                <div id="${data.pager_id}" class="ntu ntu-acc">
                    <div class="ntu-acc-top">
                        <span class="ntu-acc-counter" data-ntu-counter>1 / 1</span>
                        <button type="button" class="ntu-acc-nav" data-ntu-prev onclick="window.ntuAccounts.move('${data.pager_id}', -1)">&lsaquo;</button>
                        <button type="button" class="ntu-acc-nav" data-ntu-next onclick="window.ntuAccounts.move('${data.pager_id}', 1)">&rsaquo;</button>
                    </div>
                    <button type="button" data-ntu-action-proxy onclick="${on_action}" style="display:none;"></button>
                    <div class="ntu-acc-head">
                        <span>Account</span><span>Status</span><span>Controls</span>
                    </div>
                    <div class="ntu-acc-rows" data-ntu-rows></div>
                </div>
            """

    @cui_new(type="element")
    class CardPager:
        """Section header for the Token Management card with the same
        counter + < > chrome as the accounts pager (top-right). Page 0 =
        tokens, page 1 = rotating proxies (window.ntuCardPager)."""
        _init_params = ["self", "pager_id", "on_action"]

        def __init__(self, pager_id=None, on_action=None):
            self.funcs = [on_action]
            self.html = """
                <div id="${data.pager_id}" class="ntu ntu-cp">
                    <div class="ntu-acc-top">
                        <span class="ntu-acc-counter" data-ntu-counter>1 / 2</span>
                        <button type="button" class="ntu-acc-nav" data-ntu-prev onclick="window.ntuCardPager.move('${data.pager_id}', -1)" disabled>&lsaquo;</button>
                        <button type="button" class="ntu-acc-nav" data-ntu-next onclick="window.ntuCardPager.move('${data.pager_id}', 1)">&rsaquo;</button>
                    </div>
                    <button type="button" data-ntu-action-proxy onclick="${on_action}" style="display:none;"></button>
                    <div class="ntu-sec ntu-cp-p0">
                        <div class="ntu-sec-bar"></div>
                        <div>
                            <div class="ntu-sec-t">Token Management</div>
                            <div class="ntu-sec-s" data-ntu-k="totals">Loading...</div>
                        </div>
                    </div>
                    <div class="ntu-sec ntu-cp-p1">
                        <div class="ntu-sec-bar"></div>
                        <div>
                            <div class="ntu-sec-t">Rotating Proxies</div>
                            <div class="ntu-sec-s" data-ntu-k="proxy_sub">Loading...</div>
                        </div>
                    </div>
                </div>
            """

    @cui_new(type="element")
    class ProxyPager:
        """Proxy list for page 2 of the Token Management card. Same table CSS
        as AccountsPager but no pager chrome of its own (all proxies in one
        list; the CardPager header holds the page counter); rows rendered by
        window.ntuProxies. Hidden in JS (never via Nighty's visible flag)
        unless the card is on page 2.
        The page-2 controls (Rotation select, Route switch, Add Proxy, Test
        All) are HTML in [data-ntu-px-ctl], wired through the hidden action
        button like the row Test / Remove buttons."""
        _init_params = ["self", "pager_id", "card_id", "on_action"]

        def __init__(self, pager_id=None, card_id=None, on_action=None):
            self.funcs = [on_action]
            self.html = """
                <div id="${data.pager_id}" class="ntu ntu-acc" data-ntu-cardpage-of="${data.card_id}" data-ntu-cardpage="1" style="display:none;">
                    <button type="button" data-ntu-action-proxy onclick="${on_action}" style="display:none;"></button>
                    <div class="ntu-px-ctl" data-ntu-px-ctl></div>
                    <div class="ntu-acc-head ntu-px-grid">
                        <span>Proxy</span><span>Status</span><span>Controls</span>
                    </div>
                    <div class="ntu-acc-rows" data-ntu-rows></div>
                </div>
            """

    # ==================== CUI CALLABLE POPUPS ====================
    _POPUP_CB_JS = (
        "var cb=function(){var a=[].slice.call(arguments);try{var b=window.pywebview&&window.pywebview.api;"
        "if(b&&b.customCallback)return b.customCallback.apply(b,a);}catch(e){}};"
    )

    @cui_new(type="callable", name="TokenInputModal")
    class TokenInputModal:
        _init_params = ["self", "popup_id"]

        def __init__(self, popup_id=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <h3>Add Token</h3>
                        <div class="ntu-modal-note">Paste one Discord user token. It is verified before it is saved and the account comes online.</div>
                        <input data-ntu-token-input type="password" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Paste Discord token..." />
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Cancel</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-primary" data-ntu-add>Add</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var input = element.querySelector('[data-ntu-token-input]');
                var addBtn = element.querySelector('[data-ntu-add]');
                var errEl = element.querySelector('[data-ntu-err]');
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);
                function submit(){
                    var val = (input.value || '').trim().replace(/^["']|["']$/g, '');
                    if(val.length < 30){ errEl.textContent = 'That does not look like a Discord token.'; errEl.style.display = 'block'; return; }
                    errEl.style.display = 'none';
                    addBtn.disabled = true; addBtn.textContent = 'Verifying...';
                    cb('token_utils_add_token', '${data.popup_id}', val);
                }
                addBtn.addEventListener('click', submit);
                input.addEventListener('keydown', function(e){ if(e.key === 'Enter'){ e.preventDefault(); submit(); } });
                setTimeout(function(){ try { input.focus(); } catch(e){} }, 60);
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    @cui_new(type="callable", name="MultiTokenModal")
    class MultiTokenModal:
        _init_params = ["self", "popup_id"]

        def __init__(self, popup_id=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <h3>Add Multiple</h3>
                        <div class="ntu-modal-note">Paste one token per line (separate tokens with new lines). Duplicates and invalid tokens are skipped.</div>
                        <textarea data-ntu-multi rows="8" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="token-one&#10;token-two&#10;token-three"></textarea>
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <div class="ntu-modal-prog" data-ntu-progress></div>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Cancel</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-primary" data-ntu-add>Add</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var area = element.querySelector('[data-ntu-multi]');
                var addBtn = element.querySelector('[data-ntu-add]');
                var errEl = element.querySelector('[data-ntu-err]');
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);
                addBtn.addEventListener('click', function(){
                    var val = area.value || '';
                    if(!val.trim()){ errEl.textContent = 'Paste at least one token.'; errEl.style.display = 'block'; return; }
                    errEl.style.display = 'none';
                    addBtn.disabled = true; addBtn.textContent = 'Checking...';
                    cb('token_utils_add_multi', '${data.popup_id}', val);
                });
                setTimeout(function(){ try { area.focus(); } catch(e){} }, 60);
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    @cui_new(type="callable", name="AddProxyModal")
    class AddProxyModal:
        _init_params = ["self", "popup_id"]

        def __init__(self, popup_id=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <h3>Add Proxy</h3>
                        <div class="ntu-modal-note">One HTTP(S) proxy per line: http://user:pass@host:port, host:port (http:// is assumed) or host:port:user:pass. Duplicates are skipped.</div>
                        <textarea data-ntu-multi rows="8" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="http://user:pass@1.2.3.4:8080&#10;5.6.7.8:3128&#10;proxy.example.com:8000:user:pass"></textarea>
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Cancel</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-primary" data-ntu-add>Add</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var area = element.querySelector('[data-ntu-multi]');
                var addBtn = element.querySelector('[data-ntu-add]');
                var errEl = element.querySelector('[data-ntu-err]');
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);
                addBtn.addEventListener('click', function(){
                    var val = area.value || '';
                    if(!val.trim()){ errEl.textContent = 'Paste at least one proxy.'; errEl.style.display = 'block'; return; }
                    errEl.style.display = 'none';
                    addBtn.disabled = true; addBtn.textContent = 'Adding...';
                    cb('token_utils_add_proxies', '${data.popup_id}', val);
                });
                setTimeout(function(){ try { area.focus(); } catch(e){} }, 60);
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    @cui_new(type="callable", name="AccountInfoModal")
    class AccountInfoModal:
        _init_params = [
            "self", "popup_id", "account_id", "token", "username", "display_name",
            "user_id", "status_label", "platform_label", "tls_label", "avatar_url", "created",
        ]

        def __init__(self, popup_id=None, account_id=None, token=None, username=None,
                     display_name=None, user_id=None, status_label=None,
                     platform_label=None, tls_label=None, avatar_url=None, created=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <div class="ntu-info-head">
                            <img class="ntu-info-av" src="${data.avatar_url}" alt="" referrerpolicy="no-referrer">
                            <div style="min-width:0;">
                                <h3>${data.display_name}</h3>
                                <div class="ntu-modal-note" style="margin:3px 0 0;">${data.username}</div>
                            </div>
                        </div>
                        <div class="ntu-info-grid">
                            <div class="ntu-info-item"><span>User ID</span><span>${data.user_id}</span></div>
                            <div class="ntu-info-item"><span>Status</span><span>${data.status_label}</span></div>
                            <div class="ntu-info-item"><span>Platform</span><span>${data.platform_label}</span></div>
                            <div class="ntu-info-item"><span>TLS profile</span><span>${data.tls_label}</span></div>
                            <div class="ntu-info-item"><span>Added</span><span>${data.created}</span></div>
                        </div>
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <textarea data-ntu-token style="display:none;">${data.token}</textarea>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Close</button>
                            <button type="button" class="ntu-mbtn" data-ntu-copy>Copy Token</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-danger" data-ntu-del>Delete</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var errEl = element.querySelector('[data-ntu-err]');
                var copyBtn = element.querySelector('[data-ntu-copy]');
                var delBtn = element.querySelector('[data-ntu-del]');
                var tokenEl = element.querySelector('[data-ntu-token]');
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);

                function showFallback(){
                    tokenEl.style.display = 'block';
                    tokenEl.readOnly = false;
                    tokenEl.style.minHeight = '64px';
                    errEl.textContent = 'Clipboard blocked. Select all & copy the token above.';
                    errEl.style.display = 'block';
                    try { tokenEl.focus(); tokenEl.select(); } catch(e){}
                }
                copyBtn.addEventListener('click', function(){
                    var value = tokenEl.value || '';
                    if(navigator.clipboard && navigator.clipboard.writeText){
                        navigator.clipboard.writeText(value).then(function(){
                            copyBtn.textContent = 'Copied';
                            setTimeout(function(){ copyBtn.textContent = 'Copy Token'; }, 1600);
                        }).catch(showFallback);
                    } else {
                        showFallback();
                    }
                });

                var armed = false; var armTimer = null;
                delBtn.addEventListener('click', function(){
                    if(!armed){
                        armed = true;
                        delBtn.textContent = 'Delete?';
                        delBtn.classList.add('ntu-mbtn-primary');
                        armTimer = setTimeout(function(){ armed = false; delBtn.textContent = 'Delete'; delBtn.classList.remove('ntu-mbtn-primary'); }, 4000);
                        return;
                    }
                    if(armTimer) clearTimeout(armTimer);
                    delBtn.disabled = true; delBtn.textContent = 'Deleting...';
                    cb('token_utils_delete_account', '${data.popup_id}', '${data.account_id}');
                });
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    @cui_new(type="callable", name="SetStatusModal")
    class SetStatusModal:
        # User text (name, emoji, status) arrives base64-encoded in "prefill":
        # the CUI template substitution uses String.replace, which would mangle
        # "$&"-style sequences, and textContent/value avoid any HTML injection.
        _init_params = ["self", "popup_id", "account_id", "prefill"]

        def __init__(self, popup_id=None, account_id=None, prefill=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <h3>Set Status</h3>
                        <div class="ntu-modal-note" data-ntu-who style="margin:3px 0 4px;"></div>
                        <label class="ntu-modal-label">Emoji</label>
                        <input data-ntu-emoji type="text" autocomplete="off" spellcheck="false" maxlength="64" placeholder="🎮" />
                        <label class="ntu-modal-label">Custom Emoji (optional)</label>
                        <input data-ntu-cemoji type="text" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="200" placeholder="&lt;:blob:1234567890&gt; (optional, overrides emoji)" />
                        <label class="ntu-modal-label">Status text</label>
                        <input data-ntu-text type="text" autocomplete="off" maxlength="128" placeholder="Playing Nighty..." />
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Cancel</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-danger" data-ntu-clear>Clear</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-primary" data-ntu-add>Save</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var emojiIn = element.querySelector('[data-ntu-emoji]');
                var customIn = element.querySelector('[data-ntu-cemoji]');
                var textIn = element.querySelector('[data-ntu-text]');
                var whoEl = element.querySelector('[data-ntu-who]');
                var saveBtn = element.querySelector('[data-ntu-add]');
                var clearBtn = element.querySelector('[data-ntu-clear]');
                var errEl = element.querySelector('[data-ntu-err]');
                try {
                    var bin = atob('${data.prefill}');
                    var bytes = new Uint8Array(bin.length);
                    for(var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                    var pre = JSON.parse(new TextDecoder().decode(bytes)) || {};
                    whoEl.textContent = pre.who || '';
                    emojiIn.value = pre.emoji || '';
                    customIn.value = pre.custom_emoji || '';
                    textIn.value = pre.text || '';
                } catch(e){}
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);
                function submit(){
                    var emoji = (emojiIn.value || '').trim();
                    var custom = (customIn.value || '').trim();
                    var text = (textIn.value || '').trim();
                    if(!emoji && !custom && !text){ errEl.textContent = 'Add an emoji or some text.'; errEl.style.display = 'block'; return; }
                    errEl.style.display = 'none';
                    saveBtn.disabled = true; clearBtn.disabled = true; saveBtn.textContent = 'Saving...';
                    cb('token_utils_set_status', '${data.popup_id}', '${data.account_id}', emoji, custom, text);
                }
                saveBtn.addEventListener('click', submit);
                clearBtn.addEventListener('click', function(){
                    errEl.style.display = 'none';
                    saveBtn.disabled = true; clearBtn.disabled = true; clearBtn.textContent = 'Clearing...';
                    cb('token_utils_set_status', '${data.popup_id}', '${data.account_id}', '', '', '');
                });
                [emojiIn, customIn, textIn].forEach(function(inp){
                    inp.addEventListener('keydown', function(e){ if(e.key === 'Enter'){ e.preventDefault(); submit(); } });
                });
                setTimeout(function(){ try { textIn.focus(); } catch(e){} }, 60);
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    @cui_new(type="callable", name="SetAllStatusModal")
    class SetAllStatusModal:
        # Bulk twin of SetStatusModal (V0.0.17): same fields, no account_id.
        # Prefill (base64 JSON) carries the shared current status, if any.
        _init_params = ["self", "popup_id", "prefill"]

        def __init__(self, popup_id=None, prefill=None):
            self.html = """
                <div style="position:fixed;inset:0;z-index:999999;display:flex;align-items:center;justify-content:center;padding:14px;background:rgba(0,0,0,.72);backdrop-filter:blur(5px);">
                    <div class="ntu-modal">
                        <h3>Set Status (all)</h3>
                        <div class="ntu-modal-note" style="margin:3px 0 4px;">Applies to every account.</div>
                        <label class="ntu-modal-label">Emoji</label>
                        <input data-ntu-emoji type="text" autocomplete="off" spellcheck="false" maxlength="64" placeholder="🎮" />
                        <label class="ntu-modal-label">Custom Emoji (optional)</label>
                        <input data-ntu-cemoji type="text" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="200" placeholder="&lt;:blob:1234567890&gt; (optional, overrides emoji)" />
                        <label class="ntu-modal-label">Status text</label>
                        <input data-ntu-text type="text" autocomplete="off" maxlength="128" placeholder="Playing Nighty..." />
                        <div class="ntu-modal-note" data-ntu-progress style="margin-top:6px;"></div>
                        <div class="ntu-modal-err" data-ntu-err></div>
                        <div class="ntu-modal-row">
                            <button type="button" class="ntu-mbtn" data-ntu-close>Cancel</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-danger" data-ntu-clear>Clear</button>
                            <button type="button" class="ntu-mbtn ntu-mbtn-primary" data-ntu-add>Save</button>
                        </div>
                    </div>
                </div>
            """

        def create_js(self):
            return _POPUP_CB_JS + """
                element.setAttribute('data-ntu-popup', '${data.popup_id}');
                var emojiIn = element.querySelector('[data-ntu-emoji]');
                var customIn = element.querySelector('[data-ntu-cemoji]');
                var textIn = element.querySelector('[data-ntu-text]');
                var saveBtn = element.querySelector('[data-ntu-add]');
                var clearBtn = element.querySelector('[data-ntu-clear]');
                var errEl = element.querySelector('[data-ntu-err]');
                try {
                    var bin = atob('${data.prefill}');
                    var bytes = new Uint8Array(bin.length);
                    for(var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                    var pre = JSON.parse(new TextDecoder().decode(bytes)) || {};
                    emojiIn.value = pre.emoji || '';
                    customIn.value = pre.custom_emoji || '';
                    textIn.value = pre.text || '';
                } catch(e){}
                var closed = false;
                var onKey = function(e){ if(e.key === 'Escape') doClose(); };
                function doClose(){ if(closed) return; closed = true; document.removeEventListener('keydown', onKey); if(element.remove) element.remove(); }
                element.querySelectorAll('[data-ntu-close]').forEach(function(b){ b.addEventListener('click', doClose); });
                document.addEventListener('keydown', onKey);
                function submit(){
                    var emoji = (emojiIn.value || '').trim();
                    var custom = (customIn.value || '').trim();
                    var text = (textIn.value || '').trim();
                    if(!emoji && !custom && !text){ errEl.textContent = 'Add an emoji or some text.'; errEl.style.display = 'block'; return; }
                    errEl.style.display = 'none';
                    saveBtn.disabled = true; clearBtn.disabled = true; saveBtn.textContent = 'Saving...';
                    cb('token_utils_set_status_all', '${data.popup_id}', emoji, custom, text);
                }
                saveBtn.addEventListener('click', submit);
                clearBtn.addEventListener('click', function(){
                    errEl.style.display = 'none';
                    saveBtn.disabled = true; clearBtn.disabled = true; clearBtn.textContent = 'Clearing...';
                    cb('token_utils_set_status_all', '${data.popup_id}', '', '', '');
                });
                [emojiIn, customIn, textIn].forEach(function(inp){
                    inp.addEventListener('keydown', function(e){ if(e.key === 'Enter'){ e.preventDefault(); submit(); } });
                });
                setTimeout(function(){ try { textIn.focus(); } catch(e){} }, 60);
            """

        def remove_js(self):
            return "element.style.opacity = '0';"

    # ==================== ACCOUNT GATEWAY SESSION ====================
    def _ui_refresh():
        """Repaint the hero/section counters and the accounts table."""
        try:
            if callable(ui_state["push_live"]):
                ui_state["push_live"]()
            if callable(ui_state["push_rows"]):
                ui_state["push_rows"]()
            if callable(ui_state["push_proxies"]):
                ui_state["push_proxies"]()
        except Exception:
            pass

    gateway_slot = {"lock": None, "last": 0.0}

    async def wait_for_gateway_start_slot():
        """Space IDENTIFY sessions 5.25s apart without holding the lock across the
        network handshake, exactly like VC Manager (wait_for_gateway_start_slot).
        The lock is held only for the stagger sleep, then released."""
        if gateway_slot["lock"] is None:
            gateway_slot["lock"] = asyncio.Lock()
        async with gateway_slot["lock"]:
            delay = 5.25 - (time.monotonic() - gateway_slot["last"])
            if delay > 0:
                await asyncio.sleep(delay)
            gateway_slot["last"] = time.monotonic()

    class AccountSession:
        """One Discord gateway session that keeps an account online with a chosen
        presence status. Adapted from VC Manager's gateway client, trimmed to
        presence only (no voice)."""

        def __init__(self, token, record):
            record = record if isinstance(record, dict) else {}
            self.token = str(token or "").strip()
            self.record_id = str(record.get("id") or "")
            self.name = str(record.get("display_name") or record.get("name") or record.get("username") or "Account")
            self.status = str(record.get("status") or "online")
            if self.status not in STATUS_LABELS:
                self.status = "online"
            # Real-client platform (desktop/web/mobile/vr) and per-account TLS
            # fingerprint profile. Old records without these default safely.
            self.platform = normalize_platform(record.get("platform"))
            self.device_vendor_id = str(record.get("device_vendor_id") or "")
            # V0.0.19: per-account client_launch_id (IDENTIFY/super-properties)
            # and the persistent curl_cffi REST session (own cookie jar),
            # both created lazily on first need.
            self.client_launch_id = str(record.get("client_launch_id") or "")
            self.tls_rest_session = None
            self.tls_rest_target = None
            self.tls_profile = normalize_tls_profile(record.get("tls_profile"))
            self.user_id = str(record.get("user_id") or "") or None
            self.username = str(record.get("username") or "")
            self.display_name = str(record.get("display_name") or record.get("name") or "")
            self.avatar_url = str(record.get("avatar_url") or "")
            self.custom_status_text = str(record.get("custom_status_text") or "")
            self.custom_status_emoji = clean_status_emoji(record.get("custom_status_emoji"))
            # Sticky per-account proxy ("" = follow rotation) and the proxy the
            # current connection went through (None = direct).
            self.proxy_id = str(record.get("proxy_id") or "")
            self.proxy_in_use = None

            self.ws = None
            self.http_session = None
            self.session_id = str(record.get("session_id") or "") or None
            self.resume_gateway_url = str(record.get("resume_gateway_url") or "") or None
            try:
                self.sequence = int(record.get("sequence")) if record.get("sequence") is not None else None
            except (TypeError, ValueError):
                self.sequence = None

            self.listener_task = None
            self.heartbeat_task = None
            self.reconnect_task = None
            self.login_timeout_task = None
            self.watchdog_task = None

            self._closing = False
            self._starting = False
            self._parking = False
            self._reconnect_attempts = 0
            self._retry_delay = None
            self._resume_on_hello = False
            self._gateway_generation = 0
            self._heartbeat_acknowledged = True
            self._terminal_failure = False
            self._login_timeouts = 0
            # Dead-token net (V0.0.16): consecutive gateway connections that
            # sent a fresh IDENTIFY (op 2) and ended without READY. Reset on
            # READY/RESUMED; 3 strikes = marked invalid. _login_ws/_sent_identify
            # record what the current connection sent (set in _send_login,
            # cleared per connection in start_gateway). _local_close_ws marks a
            # socket we closed ourselves, so its echoed close code is not read
            # as Discord's verdict.
            self._identify_failures = 0
            self._sent_identify = False
            self._login_ws = None
            self._local_close_ws = None
            self._rest_verified_dead = False
            self._last_logged_error = ""

            self.conn_status = "Idle"
            self.last_error = ""

        # ---- status helpers ----
        def _set_conn(self, status, error=""):
            self.conn_status = str(status or "Idle")
            self.last_error = str(error or "")
            if self.last_error and self.last_error != self._last_logged_error:
                print(f"{LOG_PREFIX} {self.name}: {self.last_error}", type_="ERROR")
                self._last_logged_error = self.last_error
            elif not self.last_error and self.conn_status in ("Ready", "Connected"):
                self._last_logged_error = ""
            _ui_refresh()

        @property
        def online(self):
            return self.conn_status in ("Ready", "Connected") and not self._terminal_failure

        @staticmethod
        def _normalise_close_code(close_code):
            value = getattr(close_code, "value", close_code)
            try:
                return int(value) if value is not None else None
            except (TypeError, ValueError):
                return None

        def _close_info(self, close_code):
            """(status, message, should_reconnect, retry_delay) for a close code."""
            code = self._normalise_close_code(close_code)
            if code in (4004, 4010, 4011, 4012, 4013, 4014):
                # 4010-4014 are terminal protocol failures; treat like a dead token:
                # mark invalid, never reconnect.
                if code == 4004:
                    return ("Token rejected", "Discord rejected this token (401). It was marked invalid and will not be retried.", False, None)
                return ("Token rejected", "Discord rejected this account's gateway. It was marked invalid and will not be retried.", False, None)
            if code == 4008:
                return ("Rate limited", "Discord rate-limited this account's gateway. Waiting before retrying.", True, 300)
            if code in (4007, 4009, 4000):
                return ("Reconnecting", "", True, 5)
            return ("Reconnecting", "", True, None)

        def _clear_gateway_session(self):
            self.session_id = None
            self.sequence = None
            self.resume_gateway_url = None
            self._resume_on_hello = False
            if self.record_id:
                update_saved_token(self.record_id, session_id="", sequence="", resume_gateway_url="")

        def _gateway_transport_alive(self):
            listener_alive = bool(self.listener_task and not self.listener_task.done())
            return bool(self.ws and not self.ws.closed and listener_alive)

        @staticmethod
        def _new_http_session():
            timeout = aiohttp.ClientTimeout(total=None, sock_connect=20, sock_read=None)
            return aiohttp.ClientSession(timeout=timeout)

        @staticmethod
        def _normalise_gateway_base(value):
            from urllib.parse import urlparse
            raw = str(value or "").strip()
            if not raw:
                return "wss://gateway.discord.gg"
            try:
                parsed = urlparse(raw if "://" in raw else f"wss://{raw}")
                hostname = str(parsed.hostname or "").lower().rstrip(".")
                if parsed.scheme.lower() != "wss" or not (
                    hostname == "gateway.discord.gg" or hostname.endswith(".discord.gg")
                ):
                    return "wss://gateway.discord.gg"
                port = f":{parsed.port}" if parsed.port else ""
                path = str(parsed.path or "").rstrip("/")
                return f"wss://{hostname}{port}{path}"
            except (TypeError, ValueError):
                return "wss://gateway.discord.gg"

        # ---- presence ----
        def _presence_payload(self, status=None):
            status_value = status or self.status
            return {
                "status": status_value,
                "since": int(time.time() * 1000) if status_value == "idle" else 0,
                # Custom status is sent BOTH ways, like the real Discord client:
                # the REST settings PATCH (apply_custom_status_rest) persists it,
                # and the type-4 activity rides live in IDENTIFY/RESUME/op3 so
                # other users actually see it rendered while the account is online.
                "activities": custom_status_activities(self.custom_status_text, self.custom_status_emoji),
                "afk": status_value == "idle",
            }

        async def send_presence(self, status=None):
            if status is not None and status in STATUS_LABELS:
                self.status = status
            if self.ws and not self.ws.closed:
                try:
                    await self.ws.send_json({"op": 3, "d": self._presence_payload()})
                    return True
                except Exception as error:
                    print(f"{LOG_PREFIX} Could not update presence for {self.name}: {error}", type_="ERROR")
            return False

        # ---- platform / TLS fingerprint ----
        async def force_reconnect(self, delay=0):
            """Drop the current gateway connection and open a fresh one. Ported
            from VC Manager: cancel the reconnect loop, close the socket (4000),
            null the ws, then start the gateway again. Used when the platform or
            TLS fingerprint changes and the live connection must be rebuilt.
            delay (V0.0.17): seconds to wait between the close and the new
            connection; the row shows "Reconnecting" meanwhile."""
            self._terminal_failure = False
            self._reconnect_attempts = 0
            self._retry_delay = None
            if self.reconnect_task and not self.reconnect_task.done():
                self.reconnect_task.cancel()
            self.reconnect_task = None
            self._cancel_login_timeout()
            old_ws = self.ws
            if old_ws is not None and not old_ws.closed:
                self._local_close_ws = old_ws
                try:
                    await old_ws.close(code=4000, message=b"platform/tls change")
                except Exception:
                    pass
            if self.ws is old_ws:
                self.ws = None
            if delay and delay > 0:
                # _closing holds off the loop's own reconnect and the watchdog
                # while we wait, so nothing reconnects early.
                self._closing = True
                self._set_conn("Reconnecting")
                await asyncio.sleep(delay)
                if self.conn_status in ("Closed", "Disabled") or self._terminal_failure:
                    # Deleted/disabled (or marked dead) during the wait.
                    return False
            self._closing = False
            self._starting = False
            return await self.start_gateway()

        async def set_platform(self, platform_value):
            """Switch the account's real-client platform and reconnect fresh.
            A gateway session cannot be resumed across platforms (Discord
            invalidates it), so the stored session is cleared first."""
            plat = normalize_platform(platform_value)
            if plat == self.platform:
                return True
            self.platform = plat
            update_saved_token(self.record_id, platform=plat)
            # Resume across a different platform is invalid - force a new IDENTIFY.
            self._clear_gateway_session()
            # Spacing the re-identify away from the close so Discord's
            # anti-abuse doesn't flag the rapid reconnect.
            return await self.force_reconnect(delay=random.uniform(4, 7))

        async def set_tls_profile(self, tls_value):
            """Switch the account's TLS fingerprint profile and reconnect so the
            new ClientSession/ws_connect uses the new SSLContext. V0.0.17: the
            stored gateway session is KEPT - session_id/sequence are valid
            across transports, so the new TLS connection RESUMEs (op 6) instead
            of sending a fresh IDENTIFY right after the close (the rapid
            re-identify pattern Discord's anti-abuse punishes). Only a platform
            change needs a new session."""
            key = normalize_tls_profile(tls_value)
            if key == self.tls_profile:
                return True
            self.tls_profile = key
            update_saved_token(self.record_id, tls_profile=key)
            # Spacing the re-identify away from the close so Discord's
            # anti-abuse doesn't flag the rapid reconnect.
            return await self.force_reconnect(delay=random.uniform(4, 7))

        def _mark_invalid(self):
            update_saved_token(self.record_id, valid=False)
            _ui_refresh()

        def _fail_dead_token(self, message):
            """Terminal: mark the record invalid and stop every retry path."""
            self._terminal_failure = True
            self._cancel_login_timeout()
            self._mark_invalid()
            self._set_conn("Token rejected", message)

        def _note_identify_failure(self):
            """A connection that sent IDENTIFY ended without READY. Catches every
            dead-token variant (4004 read as a transport ERROR, silent drops,
            refused gateways): 2nd strike runs a one-shot REST check, 3rd strike
            marks the token invalid."""
            self._identify_failures += 1
            count = self._identify_failures
            print(f"{LOG_PREFIX} {self.name}: sign-in failed ({count}/3).", type_="ERROR")
            if count >= 3:
                self._fail_dead_token("Discord refused this token 3 times - marked invalid.")
            elif count == 2 and not self._rest_verified_dead:
                self._rest_verified_dead = True
                safe_create_task(self._rest_recheck_token())

        async def _rest_recheck_token(self):
            """One-shot GET /users/@me with the account's platform/TLS. A 401
            kills the session at once instead of waiting for a 3rd gateway try.
            V0.0.17: always DIRECT (never through a proxy), so a bad or flagged
            proxy can never frame a healthy token as dead."""
            try:
                tls_sess, tls_target = self.get_tls_rest_session()
                ok, _payload, error_message = await verify_token(
                    self.token,
                    platform=self.platform,
                    device_vendor_id=self.device_vendor_id or None,
                    tls_profile=self.tls_profile,
                    proxy_id=None,
                    direct=True,
                    client_launch_id=self._ensure_client_launch_id(),
                    tls_session=tls_sess,
                    tls_target=tls_target,
                )
            except Exception as error:
                print(f"{LOG_PREFIX} {self.name}: token re-check failed: {error}", type_="ERROR")
                return
            if self._terminal_failure or self._closing:
                return
            if ok:
                # REST says the token is alive: the gateway failures were not a
                # dead token. Restart the strike count (this check runs once).
                self._identify_failures = 0
                return
            if not str(error_message or "").startswith("Discord rejected this token"):
                return  # network/429/other: let the strike counter decide.
            self._fail_dead_token("Discord rejected this token (401). It was marked invalid and will not be retried.")
            if self.reconnect_task and not self.reconnect_task.done():
                self.reconnect_task.cancel()
            self.reconnect_task = None
            live_ws = self.ws
            if live_ws is not None and not live_ws.closed:
                self._local_close_ws = live_ws
                try:
                    await live_ws.close(code=1000, message=b"Token rejected")
                except Exception:
                    pass

        def _cancel_login_timeout(self):
            task = self.login_timeout_task
            if task and not task.done():
                task.cancel()
            self.login_timeout_task = None

        def _mark_ready(self):
            # New accounts are saved with "Account" placeholders (no REST
            # lookup); READY is where the real profile fields land on disk.
            update_saved_token(
                self.record_id,
                valid=True,
                name=self.display_name or self.username or "Account",
                user_id=self.user_id or "",
                username=self.username,
                display_name=self.display_name,
                avatar_url=self.avatar_url,
                session_id=self.session_id or "",
                sequence=self.sequence if self.sequence is not None else "",
                resume_gateway_url=self.resume_gateway_url or "",
            )
            self._set_conn("Ready")

        def _ensure_device_vendor_id(self):
            """Mobile/VR need a stable device_vendor_id; generate and persist one
            on first need (VC Manager keeps it per-account for the life of the
            token)."""
            if not self.device_vendor_id:
                self.device_vendor_id = str(uuid.uuid4())
                if self.record_id:
                    update_saved_token(self.record_id, device_vendor_id=self.device_vendor_id)
            return self.device_vendor_id

        def _ensure_client_launch_id(self):
            """V0.0.19: per-account client_launch_id (uuid4), generated and
            persisted on the record on first need like device_vendor_id."""
            if not self.client_launch_id:
                self.client_launch_id = str(uuid.uuid4())
                if self.record_id:
                    update_saved_token(self.record_id, client_launch_id=self.client_launch_id)
            return self.client_launch_id

        def get_tls_rest_session(self):
            """V0.0.19: the account's persistent curl_cffi AsyncSession (lazy;
            its cookie jar persists for this account across REST calls).
            Recreated when its impersonate target was marked unsupported.
            Returns (session, target) or (None, None) without curl_cffi."""
            bad = runtime_state.get("bad_tls_targets") or set()
            if self.tls_rest_session is not None and self.tls_rest_target in bad:
                safe_create_task(_close_tls_rest_session(self.tls_rest_session))
                self.tls_rest_session = None
                self.tls_rest_target = None
            if self.tls_rest_session is None:
                self.tls_rest_session, self.tls_rest_target = _new_tls_rest_session()
            return self.tls_rest_session, self.tls_rest_target

        async def close_tls_rest_session(self):
            sess = self.tls_rest_session
            self.tls_rest_session = None
            self.tls_rest_target = None
            await _close_tls_rest_session(sess)

        # ---- gateway handshake ----
        async def _send_login(self, gateway_ws):
            self._login_ws = gateway_ws
            if self._resume_on_hello and self.session_id and self.sequence is not None:
                self._sent_identify = False
                await gateway_ws.send_json({
                    "op": 6,
                    "d": {"token": self.token, "session_id": self.session_id, "seq": self.sequence},
                })
            else:
                self._sent_identify = True
                vendor_id = self._ensure_device_vendor_id() if self.platform in ANDROID_PLATFORMS else None
                # V0.0.19: modern IDENTIFY (VC Manager): capabilities 30717,
                # client_state, per-account client_launch_id in properties.
                await gateway_ws.send_json({
                    "op": 2,
                    "d": {
                        "token": self.token,
                        "capabilities": 30717,
                        "properties": build_identify_properties(
                            self.platform, vendor_id, self._ensure_client_launch_id()
                        ),
                        "presence": self._presence_payload(),
                        "compress": False,
                        "client_state": {"guild_versions": {}},
                    },
                })
            self._start_login_timeout(gateway_ws)

        def _start_login_timeout(self, gateway_ws):
            """Discord sometimes accepts the websocket but never answers IDENTIFY
            or RESUME, leaving the row stuck on "Connecting". If no READY/RESUMED
            lands within 25 seconds of the login being sent, close the socket so
            the normal reconnect path takes over."""
            async def login_timeout():
                await asyncio.sleep(25)
                if self.ws is gateway_ws and not gateway_ws.closed and not self._closing:
                    if not self.online:
                        # READY/RESUMED reset this. A dead token that never
                        # gets a 4004 still stops after three tries. V0.0.17:
                        # only DIRECT connections count - a proxy IP Discord
                        # ignores is the proxy's fault, not the token's.
                        via_proxy = self.proxy_in_use
                        if via_proxy is not None:
                            # Likely a flagged proxy IP: rotate off it.
                            set_proxy_result(via_proxy, False)
                        else:
                            self._login_timeouts += 1
                        if via_proxy is None and self._login_timeouts >= 3:
                            self._terminal_failure = True
                            self._mark_invalid()
                            self._set_conn(
                                "Token rejected",
                                "Discord never finished signing in - token marked invalid.",
                            )
                        else:
                            self._set_conn(
                                "Reconnecting",
                                "Discord did not finish signing this account in. Opening a fresh connection.",
                            )
                        self._local_close_ws = gateway_ws
                        try:
                            await gateway_ws.close(code=4000, message=b"Login timeout")
                        except Exception:
                            pass

            old = self.login_timeout_task
            if old and not old.done():
                old.cancel()
            self.login_timeout_task = safe_create_task(login_timeout())

        def _schedule_reconnect(self, delay=None):
            if self._closing or self._terminal_failure:
                return None
            existing = self.reconnect_task
            if existing and not existing.done():
                return existing

            async def reconnect_until_open():
                next_delay = max(float(delay or 0), 0.0)
                while not self._closing and not self._terminal_failure:
                    if next_delay:
                        await asyncio.sleep(next_delay)
                    if self._closing or self._terminal_failure:
                        return
                    if await self.start_gateway():
                        return
                    self._reconnect_attempts += 1
                    base_delay = min(5 * (2 ** min(self._reconnect_attempts - 1, 5)), 300)
                    next_delay = base_delay + random.uniform(0.0, min(5.0, base_delay * 0.15))

            self.reconnect_task = safe_create_task(reconnect_until_open())
            return self.reconnect_task

        def _ensure_watchdog(self):
            existing = self.watchdog_task
            if existing and not existing.done():
                return existing

            async def gateway_watchdog():
                connecting_since = None
                while not self._closing and not self._terminal_failure:
                    await asyncio.sleep(20)
                    if self._closing or self._terminal_failure:
                        return
                    if self.conn_status == "Connecting":
                        connecting_since = connecting_since or time.monotonic()
                        if time.monotonic() - connecting_since > 60:
                            connecting_since = None
                            self._set_conn(
                                "Reconnecting",
                                "This account stayed on Connecting for too long. Opening a fresh connection.",
                            )
                            stale_ws = self.ws
                            if stale_ws and not stale_ws.closed:
                                self._local_close_ws = stale_ws
                                try:
                                    await stale_ws.close(code=4000, message=b"Connecting watchdog")
                                except Exception:
                                    pass
                            continue
                    else:
                        connecting_since = None
                    if not self._gateway_transport_alive():
                        stale_ws = self.ws
                        if stale_ws and not stale_ws.closed:
                            try:
                                await stale_ws.close()
                            except Exception as error:
                                print(f"{LOG_PREFIX} Could not close stale gateway for {self.name}: {error}", type_="ERROR")
                        if self.ws is stale_ws:
                            self.ws = None
                        self._schedule_reconnect(0)

            self.watchdog_task = safe_create_task(gateway_watchdog())
            return self.watchdog_task

        @staticmethod
        def _is_auth_handshake_error(error):
            return (
                isinstance(error, aiohttp.WSServerHandshakeError)
                and getattr(error, "status", None) in (401, 403)
            )

        async def start_gateway(self):
            if self._terminal_failure:
                return False
            if self._gateway_transport_alive():
                return True
            if self.ws and not self.ws.closed:
                stale_ws = self.ws
                try:
                    await stale_ws.close()
                except Exception as error:
                    print(f"{LOG_PREFIX} Could not reset stale gateway for {self.name}: {error}", type_="ERROR")
                if self.ws is stale_ws:
                    self.ws = None
            if self._starting:
                for _ in range(150):
                    await asyncio.sleep(0.1)
                    if self._gateway_transport_alive():
                        return True
                    if not self._starting:
                        break
                return self._gateway_transport_alive()

            self._starting = True
            try:
                # Per connection: set again right after ws_connect (None = direct).
                self.proxy_in_use = None
                self._closing = False
                self._set_conn("Connecting")
                if self.http_session is None or self.http_session.closed:
                    self.http_session = self._new_http_session()
                self._resume_on_hello = bool(self.session_id and self.sequence is not None)
                # Hold the stagger lock only for the 5.25s wait, not across the
                # websocket handshake, exactly like VC Manager.
                await wait_for_gateway_start_slot()
                if self._terminal_failure:
                    # Marked dead (e.g. REST 401 re-check) while waiting.
                    return False
                # New connection: nothing sent on it yet.
                self._sent_identify = False
                self._login_ws = None

                resume_base = self._normalise_gateway_base(self.resume_gateway_url)
                gateway_bases = [resume_base]
                generic_base = "wss://gateway.discord.gg"
                if resume_base != generic_base:
                    gateway_bases.append(generic_base)

                connection_error = None
                self.ws = None
                # Rotating proxy: each (re)connect picks the next proxy (or the
                # sticky one). None = direct, exactly as before. A proxy that
                # fails at the connection level is marked invalid and the
                # connect is retried once with the next pick.
                proxy_id, proxy_url = pick_proxy(self.proxy_id)
                proxy_retried = False
                ws_headers = {"User-Agent": get_client_profile(self.platform)["user_agent"]}
                if self.platform not in ANDROID_PLATFORMS:
                    # V0.0.19: desktop/web open the gateway from the
                    # discord.com origin, like the real clients. The Android
                    # app (mobile/VR) sends no Origin.
                    ws_headers["Origin"] = "https://discord.com"
                for gateway_base in gateway_bases:
                    gateway_base = self._normalise_gateway_base(gateway_base)
                    gateway_url = f"{gateway_base.rstrip('/')}/{GATEWAY_QUERY}"
                    while True:
                        connect_kwargs = {}
                        if proxy_url:
                            connect_kwargs["proxy"] = proxy_url
                        try:
                            self.ws = await asyncio.wait_for(
                                self.http_session.ws_connect(
                                    gateway_url,
                                    heartbeat=None,
                                    autoclose=True,
                                    autoping=True,
                                    max_msg_size=0,
                                    headers=ws_headers,
                                    ssl=build_tls_context(self.tls_profile),
                                    **connect_kwargs,
                                ),
                                timeout=20,
                            )
                            self.proxy_in_use = proxy_id if proxy_url else None
                            break
                        except Exception as error:
                            if proxy_url and not proxy_retried and is_proxy_error(error):
                                proxy_retried = True
                                print(
                                    f"{LOG_PREFIX} {self.name}: proxy {mask_proxy(proxy_url)} failed "
                                    f"({type(error).__name__}); marked invalid, retrying with the next one.",
                                    type_="ERROR",
                                )
                                set_proxy_result(proxy_id, False)
                                proxy_id, proxy_url = pick_proxy(self.proxy_id, exclude=(proxy_id,))
                                continue
                            connection_error = error
                            print(
                                f"{LOG_PREFIX} {self.name} could not open {gateway_base}: "
                                f"{type(error).__name__}: {error}",
                                type_="ERROR",
                            )
                            break
                    if self.ws is not None:
                        break
                    if self._is_auth_handshake_error(connection_error):
                        # Unauthorized: another gateway host will not help.
                        break

                if self.ws is None:
                    raise connection_error or ConnectionError("Discord Gateway connection failed")

                self._gateway_generation += 1
                gateway_generation = self._gateway_generation
                gateway_ws = self.ws
                self.listener_task = safe_create_task(self._gateway_loop(gateway_ws, gateway_generation))
                if self.listener_task is None:
                    self._set_conn("Gateway failed", "Nighty could not start the account gateway task. Restart Nighty and try again.")
                    return False
                self._ensure_watchdog()
                return True
            except Exception as error:
                print(f"{LOG_PREFIX} Gateway connect failed for {self.name}: {error}", type_="ERROR")
                if self._is_auth_handshake_error(error):
                    # Dead token: mark it invalid and never reconnect.
                    self._terminal_failure = True
                    self._mark_invalid()
                    self._set_conn(
                        "Token rejected",
                        f"Discord refused this token (HTTP {getattr(error, 'status', '')}). "
                        "It was marked invalid and will not be retried.",
                    )
                else:
                    self._set_conn("Gateway failed", "Could not reach Discord. Check your connection, VPN, or firewall, then try again.")
                if self.http_session and not self.http_session.closed:
                    await self.http_session.close()
                self.http_session = None
                self.ws = None
                if not self._closing and not self._terminal_failure:
                    self._schedule_reconnect(15)
                return False
            finally:
                self._starting = False

        async def _heartbeat(self, gateway_ws, gateway_generation, interval):
            try:
                interval_seconds = max(float(interval) / 1000.0, 1.0)
                await asyncio.sleep(random.random() * interval_seconds)
                while (
                    self.ws is gateway_ws
                    and self._gateway_generation == gateway_generation
                    and not gateway_ws.closed
                ):
                    if not self._heartbeat_acknowledged:
                        self._retry_delay = 5
                        self._set_conn("Reconnecting", "Discord stopped acknowledging this account's heartbeat. Opening a fresh connection.")
                        self._local_close_ws = gateway_ws
                        await gateway_ws.close(code=4000, message=b"Heartbeat ACK timeout")
                        return
                    self._heartbeat_acknowledged = False
                    await gateway_ws.send_json({"op": 1, "d": self.sequence})
                    await asyncio.sleep(interval_seconds)
            except asyncio.CancelledError:
                pass
            except Exception as error:
                if not self._closing:
                    print(f"{LOG_PREFIX} Heartbeat stopped for {self.name}: {error}", type_="ERROR")

        def _handle_server_close(self, gateway_ws, transport_error=False, proxy_id=None, ready_seen=False):
            """Apply the socket's close code (4004 etc.) and set the row status.
            proxy_id: the proxy this connection went through (None = direct).
            Returns should_reconnect."""
            if self._terminal_failure:
                # Already marked dead (e.g. login-timeout limit): keep the
                # "Token rejected" row and stop here.
                return False
            close_code = getattr(gateway_ws, "close_code", None)
            parking = self._parking
            status, message, should_reconnect, retry_delay = self._close_info(close_code)
            code_value = self._normalise_close_code(close_code)
            auth_fatal = code_value in (4004, 4010, 4011, 4012, 4013, 4014)
            if not parking and code_value in (4007, 4009, 4000):
                self._clear_gateway_session()
            if not parking and auth_fatal:
                # Dead token even through a proxy: Discord read the token.
                self._mark_invalid()
            if (
                proxy_id
                and not auth_fatal
                and not ready_seen
                and not parking
                and not self._closing
            ):
                # V0.0.17: Discord closed/dropped a proxied connection before
                # READY - the proxy IP is likely flagged. Mark the proxy
                # invalid so the reconnect picks another (or goes direct).
                # Closes after READY (routine reconnects) leave it alone.
                print(
                    f"{LOG_PREFIX} {self.name}: Discord dropped the connection through a proxy "
                    f"(close {code_value}); proxy marked invalid, rotating.",
                    type_="ERROR",
                )
                set_proxy_result(proxy_id, False)
            if not should_reconnect:
                self._terminal_failure = True
            self._retry_delay = retry_delay
            if parking:
                # park() owns the final state; the loop must not flip the row
                # to Reconnecting or reschedule.
                return should_reconnect
            if transport_error or close_code or not self._closing:
                self._set_conn(status, message)
            return should_reconnect

        async def _gateway_loop(self, gateway_ws, gateway_generation):
            should_reconnect = True
            gateway_heartbeat_task = None
            ready_seen = False
            # The proxy THIS connection went through (None = direct). Captured
            # now: start_gateway sets proxy_in_use right before creating this
            # task, and a later connection may overwrite the attribute.
            conn_proxy = self.proxy_in_use
            try:
                async for msg in gateway_ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        data = json.loads(msg.data)
                        if data.get("s") is not None:
                            self.sequence = data["s"]
                        op = data.get("op")
                        t = data.get("t")
                        d = data.get("d")

                        if op == 10:
                            interval = d["heartbeat_interval"]
                            self._heartbeat_acknowledged = True
                            if gateway_heartbeat_task and not gateway_heartbeat_task.done():
                                gateway_heartbeat_task.cancel()
                            gateway_heartbeat_task = safe_create_task(
                                self._heartbeat(gateway_ws, gateway_generation, interval)
                            )
                            self.heartbeat_task = gateway_heartbeat_task
                            await self._send_login(gateway_ws)
                        elif op == 1:
                            await gateway_ws.send_json({"op": 1, "d": self.sequence})
                        elif op == 11:
                            self._heartbeat_acknowledged = True
                        elif t == "READY":
                            self._cancel_login_timeout()
                            self.session_id = d.get("session_id")
                            resume_url = str(d.get("resume_gateway_url") or "").strip()
                            if resume_url:
                                self.resume_gateway_url = resume_url
                            user = d.get("user") or {}
                            self.user_id = str(user.get("id")) if user.get("id") else self.user_id
                            self.username = str(user.get("username") or self.username)
                            self.display_name = str(user.get("global_name") or user.get("username") or self.display_name)
                            self.avatar_url = avatar_url_for(self.user_id, user.get("avatar"))
                            self.name = self.display_name or self.username or self.name
                            self._reconnect_attempts = 0
                            self._login_timeouts = 0
                            self._identify_failures = 0
                            ready_seen = True
                            self._mark_ready()
                        elif t == "RESUMED":
                            self._cancel_login_timeout()
                            self._reconnect_attempts = 0
                            self._login_timeouts = 0
                            self._identify_failures = 0
                            ready_seen = True
                            self._set_conn("Ready")
                            # RESUME (op 6) carries no presence: re-send the
                            # online/idle/dnd status so a change made while parked
                            # applies. (Custom status no longer rides in presence;
                            # it is applied over REST - apply_custom_status_rest.)
                            safe_create_task(self.send_presence())
                        elif op == 7:
                            self._set_conn("Reconnecting")
                            self._local_close_ws = gateway_ws
                            await gateway_ws.close()
                            break
                        elif op == 9:
                            if not bool(d):
                                self._clear_gateway_session()
                            self._retry_delay = 8
                            self._set_conn("Reconnecting")
                            # Our own close (1000) must not be read back as
                            # Discord's verdict: break now, the finally block
                            # schedules the fresh IDENTIFY.
                            self._local_close_ws = gateway_ws
                            await gateway_ws.close()
                            break
                    elif msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.CLOSE):
                        # aiohttp normally ends `async for` on these (see the
                        # else clause below); kept for safety.
                        should_reconnect = self._handle_server_close(gateway_ws, proxy_id=conn_proxy, ready_seen=ready_seen)
                        break
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        if self._terminal_failure:
                            should_reconnect = False
                            break
                        exception = gateway_ws.exception()
                        if exception and not self._closing:
                            print(f"{LOG_PREFIX} {self.name} gateway transport error: {type(exception).__name__}: {exception}", type_="ERROR")
                        # A 4004 close can race a transport error and land here
                        # with close_code None. If this connection sent its
                        # login and never became ready, count it as a failed
                        # sign-in, same 3-strike limit as the login timeout.
                        # V0.0.17: DIRECT connections only - through a proxy
                        # this is the proxy IP being dropped, not the token.
                        if (
                            conn_proxy is None
                            and not self._parking
                            and not self._closing
                            and not ready_seen
                            and not self.online
                            and self._login_ws is gateway_ws
                        ):
                            self._login_timeouts += 1
                            if self._login_timeouts >= 3:
                                self._fail_dead_token("Discord never finished signing in - token marked invalid.")
                                should_reconnect = False
                                break
                        should_reconnect = self._handle_server_close(gateway_ws, transport_error=True, proxy_id=conn_proxy, ready_seen=ready_seen)
                        break
                else:
                    # aiohttp's `async for` stops on CLOSE/CLOSED without
                    # yielding the message, so a server close (4004, 4008, ...)
                    # lands here. Before V0.0.16 this path skipped the close
                    # code entirely, so 4004 only ever reconnected.
                    if self._terminal_failure:
                        should_reconnect = False
                    elif self._local_close_ws is gateway_ws:
                        # We closed it (op 7, login timeout, heartbeat,
                        # watchdog, platform change): the closer set the status
                        # and retry delay already.
                        pass
                    else:
                        should_reconnect = self._handle_server_close(gateway_ws, proxy_id=conn_proxy, ready_seen=ready_seen)
            except asyncio.CancelledError:
                should_reconnect = False
                raise
            except Exception as error:
                print(f"{LOG_PREFIX} Gateway loop terminated for {self.name}: {error}", type_="ERROR")
                if not self.last_error:
                    self._set_conn("Gateway failed", "The account lost its Discord connection. Retrying.")
            finally:
                if not gateway_ws.closed:
                    try:
                        await gateway_ws.close()
                    except Exception as error:
                        print(f"{LOG_PREFIX} Could not close gateway for {self.name}: {error}", type_="ERROR")
                is_current_generation = (
                    self.ws is gateway_ws and self._gateway_generation == gateway_generation
                )
                if is_current_generation:
                    self.ws = None
                if gateway_heartbeat_task and not gateway_heartbeat_task.done():
                    gateway_heartbeat_task.cancel()
                if self.heartbeat_task is gateway_heartbeat_task:
                    self.heartbeat_task = None
                if self.ws is gateway_ws:
                    self._cancel_login_timeout()
                if (
                    self._gateway_generation == gateway_generation
                    and not ready_seen
                    and self._login_ws is gateway_ws
                    and self._sent_identify
                    and not self._closing
                    and not self._parking
                    and not self._terminal_failure
                    and conn_proxy is None
                ):
                    # A fresh IDENTIFY ended without READY: one strike.
                    # V0.0.17: only on DIRECT connections. Through a proxy,
                    # Discord silently dropping/closing a flagged datacenter
                    # IP is normal and says nothing about the token.
                    self._note_identify_failure()
                _ui_refresh()
                if is_current_generation and not self._closing and not self._parking and should_reconnect and not self._terminal_failure:
                    self._reconnect_attempts += 1
                    delay = self._retry_delay or min(5 * (2 ** min(self._reconnect_attempts - 1, 5)), 300)
                    delay += random.uniform(0.0, min(5.0, delay * 0.15))
                    self._retry_delay = None
                    self._schedule_reconnect(delay)

        async def close(self):
            self._closing = True
            self._parking = True
            for task in (self.heartbeat_task, self.listener_task, self.reconnect_task, self.watchdog_task, self.login_timeout_task):
                if task and not task.done():
                    task.cancel()
            if self.ws and not self.ws.closed:
                try:
                    await self.ws.close(code=1000, message=b"closing")
                except Exception as error:
                    print(f"{LOG_PREFIX} Could not close gateway for {self.name}: {error}", type_="ERROR")
            if self.http_session and not self.http_session.closed:
                await self.http_session.close()
            self.http_session = None
            await self.close_tls_rest_session()
            self.conn_status = "Closed"
            self._parking = False

        async def park(self):
            """Close the socket but keep session_id/sequence for a future RESUME.

            Used when an account is disabled: the row goes offline, but
            re-enabling resumes the gateway session (op 6) instead of
            re-identifying, which Discord's anti-abuse punishes."""
            self._closing = True
            self._parking = True
            self._cancel_login_timeout()
            for task in (self.heartbeat_task, self.listener_task, self.reconnect_task, self.watchdog_task):
                if task and not task.done():
                    task.cancel()
            if self.ws and not self.ws.closed:
                try:
                    await self.ws.close(code=4000, message=b"parked")
                except Exception as error:
                    print(f"{LOG_PREFIX} Could not park gateway for {self.name}: {error}", type_="ERROR")
            self.ws = None
            if self.http_session and not self.http_session.closed:
                await self.http_session.close()
            self.http_session = None
            self._resume_on_hello = bool(self.session_id and self.sequence is not None)
            self.conn_status = "Disabled"
            self._reconnect_attempts = 0
            self._retry_delay = None
            self._parking = False
            _ui_refresh()

        def wake(self):
            """Re-enable after park(): resume the stored gateway session.
            Refuses a record already marked invalid so a dead token is never
            re-armed."""
            record = find_token(load_tokens(), self.record_id) if self.record_id else None
            if record is not None and not record.get("valid", True):
                self._terminal_failure = True
                self._set_conn(
                    "Token rejected",
                    "This token was marked invalid. Delete it and add a fresh one.",
                )
                return False
            self._identify_failures = 0
            self._login_timeouts = 0
            self._rest_verified_dead = False
            self._closing = False
            self._terminal_failure = False
            self._starting = False
            self._reconnect_attempts = 0
            self._retry_delay = None
            self._resume_on_hello = bool(self.session_id and self.sequence is not None)
            safe_create_task(self.start_gateway())
            return True

    # ==================== SESSION MANAGEMENT ====================
    def start_session(record):
        """Create and start a gateway session for an enabled, valid record."""
        tid = str(record.get("id") or "")
        if not tid:
            return None
        if not record.get("enabled", True) or not record.get("valid", True):
            return None
        if not str(record.get("token") or "").strip():
            return None
        old = sessions.get(tid)
        if old is not None:
            # Only fully close when replacing with a fresh session (e.g. token
            # re-added); normal enable/disable goes through park()/wake().
            safe_create_task(old.close())
        session = AccountSession(record.get("token"), record)
        sessions[tid] = session
        safe_create_task(session.start_gateway())
        return session

    async def stop_session(tid, offline=True):
        """Appear offline (best effort) then park the session for RESUME.

        The session object is kept (with its session_id and sequence) so a
        later re-enable can RESUME (op 6) instead of sending a fresh
        IDENTIFY. Discord's anti-abuse invalidates tokens that fully
        re-identify in quick succession — resuming avoids that."""
        tid = str(tid or "")
        session = sessions.get(tid)
        if session is None:
            return
        if offline:
            try:
                await session.send_presence("invisible")
                await asyncio.sleep(0.2)
            except Exception:
                pass
        await session.park()

    def init_sessions():
        """Open a session for every enabled, valid token. The slot lock staggers
        the IDENTIFY handshakes 5.25s apart."""
        data = load_tokens()
        for record in data.get("tokens", []):
            if record.get("enabled", True) and record.get("valid", True):
                start_session(record)
        _ui_refresh()

    # ==================== POPUP BRIDGE HELPERS ====================
    def _popup_selector(popup_id, inner=""):
        suffix = (" " + inner) if inner else ""
        return "[data-ntu-popup=\"" + str(popup_id) + "\"]" + suffix

    def _close_popup(popup_id):
        try:
            evaluate_js(
                "(function(){var w=document.querySelector('" + _popup_selector(popup_id)
                + "'); if(w&&w.remove) w.remove();})();"
            )
        except Exception:
            pass

    def _popup_progress(popup_id, text):
        try:
            evaluate_js(
                "(function(){var e=document.querySelector('" + _popup_selector(popup_id, "[data-ntu-progress]")
                + "'); if(e) e.textContent=" + json.dumps(str(text)) + ";})();"
            )
        except Exception:
            pass

    def _popup_error(popup_id, text, add_label="Add"):
        try:
            evaluate_js(
                "(function(){var root=document.querySelector('" + _popup_selector(popup_id) + "'); if(!root) return;"
                "var e=root.querySelector('[data-ntu-err]'); if(e){ e.textContent=" + json.dumps(str(text)) + "; e.style.display='block'; }"
                "var b=root.querySelector('[data-ntu-add]'); if(b){ b.disabled=false; b.textContent=" + json.dumps(str(add_label)) + "; }"
                "var c=root.querySelector('[data-ntu-clear]'); if(c){ c.disabled=false; c.textContent='Clear'; }"
                "})();"
            )
        except Exception:
            pass

    # ==================== ADD / DELETE CALLBACKS ====================
    async def _do_add_single(popup_id, token):
        token = str(token or "").strip().strip('"').strip("'")
        if len(token) < 30 or not token_shaped(token):
            _popup_error(popup_id, "That does not look like a Discord token.")
            tab.toast("Invalid token", "Paste a full Discord token.", "ERROR")
            return
        # REST pre-verify, exactly like VC Manager: GET /users/@me before saving
        # or opening the gateway. The real username/avatar come from the payload.
        _popup_progress(popup_id, "Verifying with Discord...")
        # V0.0.19: the account's client_launch_id is born here so the verify
        # and the later IDENTIFY carry the same one.
        launch_id = str(uuid.uuid4())
        ok, payload, verr = await verify_token(token, client_launch_id=launch_id)
        if not ok:
            _popup_error(popup_id, verr)
            tab.toast("Token rejected", verr, "ERROR")
            return
        user_id = str(payload.get("id") or "") or token_user_id(token)
        primary_id = str(getattr(getattr(bot, "user", None), "id", "") or "")
        if user_id and primary_id and user_id == primary_id:
            _popup_error(popup_id, "That token belongs to your active Nighty primary account.")
            tab.toast("Not added", "That is your primary account.", "ERROR")
            return
        outcome = "added"
        record = None
        with file_lock:
            data = load_tokens()
            tokens = data.setdefault("tokens", [])
            if any(str(item.get("token") or "") == token for item in tokens):
                outcome = "duplicate"
            elif user_id and any(str(item.get("user_id") or "") == user_id for item in tokens):
                outcome = "duplicate"
            else:
                record = build_record(token, payload)
                record["client_launch_id"] = launch_id
                tokens.append(record)
                if not save_tokens(data):
                    outcome = "save_failed"
        if outcome == "duplicate":
            _close_popup(popup_id)
            tab.toast("Already added", "That account is already in the list.", "INFO")
            return
        if outcome == "save_failed":
            _popup_error(popup_id, "Could not save the token file. Try again.")
            tab.toast("Not saved", "Could not save the token file. Try again.", "ERROR")
            return
        # Verified over REST; the gateway IDENTIFY (staggered 5.25s) brings it online.
        start_session(record)
        _close_popup(popup_id)
        tab.toast("Account added", "Verified and going online. The row updates once Discord signs it in.", "SUCCESS")
        _ui_refresh()

    async def _do_add_multi(popup_id, text):
        raw_lines = [line.strip().strip('"').strip("'") for line in str(text or "").splitlines()]
        lines = [line for line in raw_lines if line]
        seen = set()
        unique = []
        for line in lines:
            if line not in seen:
                seen.add(line)
                unique.append(line)
        if not unique:
            _popup_error(popup_id, "Paste at least one token.")
            return
        data = load_tokens()
        existing_tokens = {str(item.get("token") or "") for item in data.get("tokens", [])}
        existing_users = {str(item.get("user_id") or "") for item in data.get("tokens", []) if item.get("user_id")}
        total = len(unique)
        added = 0
        skipped = 0
        new_records = []
        new_users = set()
        primary_id = str(getattr(getattr(bot, "user", None), "id", "") or "")
        verified_count = 0
        for index, token in enumerate(unique):
            _popup_progress(popup_id, f"Checking {index + 1}/{total}...")
            if not token_shaped(token) or token in existing_tokens:
                skipped += 1
                continue
            # Pace the REST verifies 0.35s apart, exactly like VC Manager's bulk
            # import. The 5.25s gateway stagger handles IDENTIFY pacing later.
            if verified_count > 0:
                await asyncio.sleep(0.35)
            verified_count += 1
            launch_id = str(uuid.uuid4())
            ok, payload, _ = await verify_token(token, client_launch_id=launch_id)
            if not ok or not isinstance(payload, dict):
                skipped += 1
                continue
            user_id = str(payload.get("id") or "") or token_user_id(token)
            if user_id and primary_id and user_id == primary_id:
                skipped += 1
                continue
            if user_id and (user_id in existing_users or user_id in new_users):
                skipped += 1
                continue
            new_record = build_record(token, payload)
            new_record["client_launch_id"] = launch_id
            new_records.append(new_record)
            if user_id:
                new_users.add(user_id)
            existing_tokens.add(token)
            added += 1

        if new_records:
            with file_lock:
                data = load_tokens()
                saved_tokens = {str(item.get("token") or "") for item in data.get("tokens", [])}
                new_records = [record for record in new_records if record["token"] not in saved_tokens]
                data.setdefault("tokens", []).extend(new_records)
                saved = save_tokens(data)
            if not saved:
                _popup_error(popup_id, "Could not save the token file. Try again.")
                tab.toast("Not saved", "Could not save the token file. Try again.", "ERROR")
                return
            added = len(new_records)
            skipped = total - added
            # start_session staggers each IDENTIFY through the gateway slot lock.
            for record in new_records:
                start_session(record)
        _close_popup(popup_id)
        tab.toast(
            "Accounts queued" if added else "Nothing added",
            f"Queued {added} account(s) to go online, skipped {skipped} invalid/duplicate.",
            "SUCCESS" if added else "INFO",
        )
        _ui_refresh()

    async def _close_deleted_session(session):
        """Background teardown for a deleted account: appear offline, then
        fully close. Never awaited by the delete callback."""
        try:
            await session.send_presence("invisible")
            await asyncio.sleep(0.2)
        except Exception:
            pass
        try:
            await session.close()
        except Exception as error:
            print(f"{LOG_PREFIX} Could not close deleted session {session.name}: {error}", type_="ERROR")

    async def _do_delete(popup_id, account_id):
        tid = str(account_id or "")
        # Remove the record from disk FIRST so no UI refresh during the slow
        # socket teardown can bring the row back.
        removed = 0
        saved = True
        with file_lock:
            data = load_tokens()
            before = len(data.get("tokens", []))
            data["tokens"] = [item for item in data.get("tokens", []) if str(item.get("id") or "") != tid]
            removed = before - len(data["tokens"])
            if removed:
                saved = save_tokens(data)
        if not saved:
            _close_popup(popup_id)
            tab.toast("Not removed", "Could not save the token file. Try again.", "ERROR")
            return
        # Deleting must fully close and drop the session, not just park it.
        session = sessions.pop(tid, None)
        if session is not None:
            session._closing = True  # stop any reconnect right away
            safe_create_task(_close_deleted_session(session))
        _close_popup(popup_id)
        if removed:
            tab.toast("Account removed", "The token was deleted.", "SUCCESS")
        else:
            tab.toast("Not removed", "That account was not found.", "ERROR")
        _ui_refresh()

    def token_utils_add_token(popup_id, token):
        safe_create_task(_do_add_single(popup_id, token))

    def token_utils_add_multi(popup_id, text):
        safe_create_task(_do_add_multi(popup_id, text))

    def token_utils_delete_account(popup_id, account_id):
        safe_create_task(_do_delete(popup_id, account_id))

    # ==================== CUSTOM STATUS CALLBACK ====================
    def _account_rest_kwargs(tid, record):
        """V0.0.19: the account's client_launch_id and its persistent curl_cffi
        REST session (when it has a live AccountSession) for a REST call."""
        session = sessions.get(str(tid or ""))
        if session is not None:
            tls_sess, tls_target = session.get_tls_rest_session()
            return {
                "client_launch_id": session._ensure_client_launch_id(),
                "tls_session": tls_sess,
                "tls_target": tls_target,
            }
        return {"client_launch_id": str(record.get("client_launch_id") or "") or None}

    async def _do_set_custom_status(popup_id, account_id, emoji, custom_emoji, text):
        tid = str(account_id or "")
        record = find_token(load_tokens(), tid)
        if record is None:
            _close_popup(popup_id)
            tab.toast("Not saved", "That account was not found.", "ERROR")
            return
        text = str(text or "").strip()
        if len(text) > CUSTOM_STATUS_MAX:
            _popup_error(popup_id, f"Status text is limited to {CUSTOM_STATUS_MAX} characters.", add_label="Save")
            return
        # The custom emoji field overrides the plain emoji field when filled.
        emoji_payload = parse_status_emoji(custom_emoji) or parse_status_emoji(emoji)
        clearing = not text and emoji_payload is None
        if not update_saved_token(tid, custom_status_text=text, custom_status_emoji=emoji_payload or ""):
            _popup_error(popup_id, "Could not save the token file. Try again.", add_label="Save")
            tab.toast("Not saved", "Could not save the token file. Try again.", "ERROR")
            return
        # Apply through the real Discord mechanism: PATCH /users/@me/settings.
        # This persists server-side (unlike the old transient op3 activity) and
        # does not need the gateway to be connected.
        try:
            ok, status_code, err = await apply_custom_status_rest(
                record.get("token"),
                text,
                emoji_payload,
                platform=normalize_platform(record.get("platform")),
                device_vendor_id=str(record.get("device_vendor_id") or "") or None,
                tls_profile=normalize_tls_profile(record.get("tls_profile")),
                proxy_id=str(record.get("proxy_id") or ""),
                **_account_rest_kwargs(tid, record),
            )
        except Exception as error:
            print(f"{LOG_PREFIX} Could not apply custom status for {record.get('name')}: {error}", type_="ERROR")
            ok, status_code, err = False, 0, str(error)
        # Keep a live session's in-memory fields in step with the saved record.
        session = sessions.get(tid)
        if session is not None:
            session.custom_status_text = text[:CUSTOM_STATUS_MAX]
            session.custom_status_emoji = clean_status_emoji(emoji_payload)
        if not ok:
            where = f" (HTTP {status_code})" if status_code else ""
            detail = err or "Discord rejected the request."
            _popup_error(popup_id, f"Discord did not apply the status{where}: {detail}", add_label="Save")
            tab.toast("Not applied", detail, "ERROR")
            return
        # Also push the live gateway presence (op3) so the type-4 activity updates
        # immediately for other users; in-memory fields were set just above.
        if session is not None:
            await session.send_presence()
        _close_popup(popup_id)
        _ui_refresh()
        if clearing:
            tab.toast("Custom status cleared", "Removed from this account.", "SUCCESS")
        else:
            tab.toast("Custom status set", f"{custom_status_label(text, emoji_payload)} is now live.", "SUCCESS")

    def token_utils_set_status(popup_id, account_id, emoji, custom_emoji, text):
        safe_create_task(_do_set_custom_status(popup_id, account_id, emoji, custom_emoji, text))

    async def _do_set_custom_status_all(popup_id, emoji, custom_emoji, text):
        """Bulk SetStatusModal (V0.0.17): save + apply one custom status (or
        clear it) on every valid account via apply_custom_status_rest."""
        text = str(text or "").strip()
        if len(text) > CUSTOM_STATUS_MAX:
            _popup_error(popup_id, f"Status text is limited to {CUSTOM_STATUS_MAX} characters.", add_label="Save")
            return
        emoji_payload = parse_status_emoji(custom_emoji) or parse_status_emoji(emoji)
        clearing = not text and emoji_payload is None
        records = [
            item for item in load_tokens().get("tokens", [])
            if item.get("valid", True) and str(item.get("id") or "") and item.get("token")
        ]
        if not records:
            _close_popup(popup_id)
            tab.toast("No accounts", "There are no valid accounts to update.", "ERROR")
            return
        succeeded = 0
        failures = []
        total = len(records)
        for index, record in enumerate(records, start=1):
            tid = str(record.get("id") or "")
            _popup_progress(popup_id, f"Applying {index}/{total}...")
            update_saved_token(tid, custom_status_text=text, custom_status_emoji=emoji_payload or "")
            try:
                ok, status_code, err = await apply_custom_status_rest(
                    record.get("token"),
                    text,
                    emoji_payload,
                    platform=normalize_platform(record.get("platform")),
                    device_vendor_id=str(record.get("device_vendor_id") or "") or None,
                    tls_profile=normalize_tls_profile(record.get("tls_profile")),
                    proxy_id=str(record.get("proxy_id") or ""),
                    **_account_rest_kwargs(tid, record),
                )
            except Exception as error:
                ok, status_code, err = False, 0, str(error)
            session = sessions.get(tid)
            if session is not None:
                session.custom_status_text = text[:CUSTOM_STATUS_MAX]
                session.custom_status_emoji = clean_status_emoji(emoji_payload)
            name = str(record.get("display_name") or record.get("name") or "Account")
            if ok:
                succeeded += 1
                # Live op3 push so the type-4 activity updates immediately; the
                # session's in-memory fields were set just above.
                if session is not None:
                    await session.send_presence()
            else:
                where = f" (HTTP {status_code})" if status_code else ""
                failures.append(name)
                print(f"{LOG_PREFIX} Custom status not applied for {name}{where}: {err}", type_="ERROR")
            if index < total:
                # Gentle spacing between accounts' settings PATCHes.
                await asyncio.sleep(random.uniform(0.4, 0.9))
        _close_popup(popup_id)
        _ui_refresh()
        if failures and not succeeded:
            tab.toast("Not applied", f"Discord did not apply the status on any of {total} accounts.", "ERROR")
        elif failures:
            verb = "cleared" if clearing else "set"
            tab.toast(
                f"Custom status {verb} for {succeeded} accounts",
                f"{len(failures)} failed: {', '.join(failures[:3])}{'...' if len(failures) > 3 else ''}",
                "ERROR",
            )
        elif clearing:
            tab.toast("Custom status cleared", f"Removed from {succeeded} accounts.", "SUCCESS")
        else:
            tab.toast(
                f"Custom status set for {succeeded} accounts",
                f"{custom_status_label(text, emoji_payload)} is now live.",
                "SUCCESS",
            )

    def token_utils_set_status_all(popup_id, emoji, custom_emoji, text):
        safe_create_task(_do_set_custom_status_all(popup_id, emoji, custom_emoji, text))

    # ==================== MODAL OPENERS ====================
    def _format_created(iso_value):
        try:
            parsed = datetime.fromisoformat(str(iso_value).replace("Z", "+00:00"))
            return parsed.strftime("%b %d, %Y")
        except Exception:
            return "Unknown"

    def open_token_input_modal():
        tab.tokeninputmodal(popup_id="ntu-pop-" + uuid.uuid4().hex)

    def open_multi_modal():
        tab.multitokenmodal(popup_id="ntu-pop-" + uuid.uuid4().hex)

    def open_account_info_modal(record):
        status = str(record.get("status") or "online")
        platform = normalize_platform(record.get("platform"))
        tls = normalize_tls_profile(record.get("tls_profile"))
        tab.accountinfomodal(
            popup_id="ntu-pop-" + uuid.uuid4().hex,
            account_id=str(record.get("id") or ""),
            token=str(record.get("token") or ""),
            username="@" + html_escape(str(record.get("username") or "unknown")),
            display_name=html_escape(str(record.get("display_name") or record.get("name") or "Account")),
            user_id=html_escape(str(record.get("user_id") or "-")),
            status_label=STATUS_LABELS.get(status, "Online"),
            platform_label=html_escape(PLATFORM_LABELS.get(platform, "Desktop")),
            tls_label=html_escape(tls_profile_label(tls)),
            avatar_url=html_escape(str(record.get("avatar_url") or avatar_url_for(record.get("user_id"), None))),
            created=html_escape(_format_created(record.get("created_at"))),
        )

    def open_set_status_modal(record):
        emoji = clean_status_emoji(record.get("custom_status_emoji"))
        plain_emoji = ""
        custom_emoji = ""
        if emoji is not None:
            if emoji.get("id"):
                prefix = "a" if emoji.get("animated") else ""
                custom_emoji = f"<{prefix}:{emoji['name']}:{emoji['id']}>"
            else:
                plain_emoji = emoji["name"]
        username = str(record.get("username") or "")
        who = str(record.get("display_name") or record.get("name") or username or "Account")
        if username:
            who = f"{who} · @{username}"
        prefill = {
            "who": who,
            "emoji": plain_emoji,
            "custom_emoji": custom_emoji,
            "text": str(record.get("custom_status_text") or ""),
        }
        tab.setstatusmodal(
            popup_id="ntu-pop-" + uuid.uuid4().hex,
            account_id=str(record.get("id") or ""),
            prefill=base64.b64encode(json.dumps(prefill, ensure_ascii=False).encode("utf-8")).decode("ascii"),
        )

    def _status_prefill_fields(record):
        """(plain_emoji, custom_emoji, text) of a record's saved custom status."""
        emoji = clean_status_emoji(record.get("custom_status_emoji"))
        plain_emoji = ""
        custom_emoji = ""
        if emoji is not None:
            if emoji.get("id"):
                prefix = "a" if emoji.get("animated") else ""
                custom_emoji = f"<{prefix}:{emoji['name']}:{emoji['id']}>"
            else:
                plain_emoji = emoji["name"]
        return plain_emoji, custom_emoji, str(record.get("custom_status_text") or "")

    def open_set_all_status_modal():
        """Bulk popup. Prefills the current status only when every valid
        account shares the same one; otherwise starts blank."""
        records = [item for item in load_tokens().get("tokens", []) if item.get("valid", True)]
        shared = {_status_prefill_fields(item) for item in records}
        plain_emoji, custom_emoji, text = shared.pop() if len(shared) == 1 else ("", "", "")
        prefill = {"emoji": plain_emoji, "custom_emoji": custom_emoji, "text": text}
        tab.setallstatusmodal(
            popup_id="ntu-pop-" + uuid.uuid4().hex,
            prefill=base64.b64encode(json.dumps(prefill, ensure_ascii=False).encode("utf-8")).decode("ascii"),
        )

    # ==================== PROXY ACTIONS ====================
    def open_add_proxy_modal():
        tab.addproxymodal(popup_id="ntu-pop-" + uuid.uuid4().hex)

    async def _do_add_proxies(popup_id, text):
        parsed = []
        bad = 0
        for line in str(text or "").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            url = normalize_proxy_line(line)
            if url:
                parsed.append(url)
            else:
                bad += 1
        if not parsed:
            _popup_error(popup_id, "No usable proxies. Use http://[user:pass@]host:port, host:port or host:port:user:pass.")
            return
        added = 0
        duplicates = 0
        saved = True
        with file_lock:
            data = load_proxies()
            existing = {item["proxy"] for item in data["proxies"]}
            for url in parsed:
                if url in existing:
                    duplicates += 1
                    continue
                existing.add(url)
                data["proxies"].append({"id": uuid.uuid4().hex, "proxy": url, "valid": None, "last_checked": ""})
                added += 1
            if added:
                saved = save_proxies(data)
        if not saved:
            _popup_error(popup_id, "Could not save the proxy file. Try again.")
            tab.toast("Not saved", "Could not save the proxy file. Try again.", "ERROR")
            return
        _close_popup(popup_id)
        skipped = []
        if duplicates:
            skipped.append(f"{duplicates} duplicate")
        if bad:
            skipped.append(f"{bad} unreadable")
        detail = ("Skipped " + ", ".join(skipped) + ". ") if skipped else ""
        tab.toast(
            f"Added {added} prox{'y' if added == 1 else 'ies'}",
            detail + ("Use Test to check them." if added else ""),
            "SUCCESS" if added else "INFO",
        )
        _ui_refresh()

    def token_utils_add_proxies(popup_id, text):
        safe_create_task(_do_add_proxies(popup_id, text))

    def set_manage_page(value):
        """Token Management card page (0 = tokens, 1 = proxies). State + JS
        only: no native element is shown/hidden here (see CARD 2)."""
        try:
            page = 1 if int(str(value or "0").strip()) == 1 else 0
        except ValueError:
            page = 0
        manage_page["page"] = page
        _ui_refresh()

    def set_proxy_rotation(value):
        choice = value if value in PROXY_ROTATION_LABELS else "off"
        if update_proxy_settings(rotation=choice):
            tab.toast("Rotation saved", f"{PROXY_ROTATION_LABELS[choice]}. Applies on each account's next connect.", "SUCCESS")
        else:
            tab.toast("Not saved", "Could not save the proxy file. Try again.", "ERROR")
        _ui_refresh()

    def set_proxy_routing(value):
        enabled = str(value or "").strip().lower() in ("on", "1", "true")
        if update_proxy_settings(enabled=enabled):
            tab.toast(
                "Proxies on" if enabled else "Proxies off",
                "Applies on each account's next connect." if enabled else "New connections go direct.",
                "SUCCESS",
            )
        else:
            tab.toast("Not saved", "Could not save the proxy file. Try again.", "ERROR")
        _ui_refresh()

    async def test_all_proxies():
        if proxy_runtime["test_all"]:
            _ui_refresh()  # clears the JS controls' optimistic state
            return
        proxy_runtime["test_all"] = True
        _ui_refresh()
        try:
            items = list(load_proxies()["proxies"])
            if not items:
                tab.toast("No proxies", "Add a proxy first.", "INFO")
                return
            good = 0
            tested = 0
            for index, item in enumerate(items):
                if index:
                    await asyncio.sleep(0.3)
                if find_proxy(load_proxies(), item["id"]) is None:
                    continue  # removed while the run was going
                ok, _ = await _run_proxy_test(item)
                tested += 1
                good += 1 if ok else 0
            tab.toast(
                "Proxy test finished",
                f"{good} valid, {tested - good} invalid of {tested}.",
                "SUCCESS" if good else "ERROR",
            )
        finally:
            proxy_runtime["test_all"] = False
            _ui_refresh()

    async def _run_proxy_test(item):
        """Test one proxy record, store the result, keep the row's Testing tag."""
        pid = item["id"]
        proxy_runtime["testing"].add(pid)
        _ui_refresh()
        try:
            ok, detail = await test_proxy(item["proxy"])
        finally:
            proxy_runtime["testing"].discard(pid)
        set_proxy_result(pid, bool(ok))
        _ui_refresh()
        return ok, detail

    async def _do_proxy_action(action, pid, value):
        pid = str(pid or "")
        item = find_proxy(load_proxies(), pid)
        if item is None:
            _ui_refresh()
            return
        if action == "proxy-test":
            if pid in proxy_runtime["testing"]:
                return
            ok, detail = await _run_proxy_test(item)
            if ok:
                tab.toast("Proxy valid", f"{mask_proxy(item['proxy'])} reaches Discord.", "SUCCESS")
            else:
                tab.toast("Proxy invalid", f"{mask_proxy(item['proxy'])}: {detail}.", "ERROR")
        elif action == "proxy-remove":
            removed = False
            with file_lock:
                data = load_proxies()
                before = len(data["proxies"])
                data["proxies"] = [entry for entry in data["proxies"] if entry["id"] != pid]
                if len(data["proxies"]) != before:
                    removed = save_proxies(data)
            _ui_refresh()
            if removed:
                tab.toast("Proxy removed", mask_proxy(item["proxy"]), "SUCCESS")
            else:
                tab.toast("Not removed", "Could not save the proxy file. Try again.", "ERROR")

    # ==================== ROW ACTION DISPATCH ====================
    async def _do_row_action(action, tid, value):
        tid = str(tid or "")
        if action == "card-page":
            set_manage_page(value)
            return
        # Page-2 card controls (HTML inside the ProxyPager).
        if action == "rotation":
            set_proxy_rotation(value)
            return
        if action == "route-toggle":
            set_proxy_routing(value)
            return
        if action == "add-proxy":
            open_add_proxy_modal()
            return
        if action == "test-all":
            await test_all_proxies()
            return
        if action.startswith("proxy-"):
            await _do_proxy_action(action, tid, value)
            return
        data = load_tokens()
        record = find_token(data, tid)
        if record is None:
            return
        session = sessions.get(tid)
        if action in ("status", "set-status"):
            new_status = value if value in STATUS_LABELS else str(record.get("status") or "online")
            update_saved_token(tid, status=new_status)
            applied = False
            if session is not None:
                session.status = new_status
                if session.ws is not None and not session.ws.closed and session.online:
                    applied = await session.send_presence()
                else:
                    # Offline/parked: the status rides in the next IDENTIFY/RESUME presence.
                    session.status = new_status
            _ui_refresh()
            if session is None:
                tab.toast("Status saved", f"{STATUS_LABELS[new_status]} saved for this account.", "INFO")
            elif applied:
                tab.toast("Status set", f"{STATUS_LABELS[new_status]} is now live.", "SUCCESS")
            else:
                tab.toast("Status saved", f"{STATUS_LABELS[new_status]} saved. It goes live when the account is online.", "INFO")
        elif action == "toggle":
            enabled = not bool(record.get("enabled", True))
            update_saved_token(tid, enabled=enabled)
            if enabled:
                session = sessions.get(tid)
                if session is not None and session.session_id and not session._terminal_failure:
                    # Parked earlier: RESUME instead of a fresh IDENTIFY so
                    # Discord's anti-abuse does not invalidate the token.
                    if session.wake() is False:
                        tab.toast("Can't enable", "This token is invalid. Delete it and add a fresh one.", "ERROR")
                else:
                    fresh = find_token(load_tokens(), tid)
                    if fresh and fresh.get("valid", True):
                        start_session(fresh)
                    else:
                        tab.toast("Can't enable", "This token is invalid. Delete it and add a fresh one.", "ERROR")
            else:
                await stop_session(tid, offline=True)
            _ui_refresh()
        elif action == "platform":
            new_plat = normalize_platform(value)
            update_saved_token(tid, platform=new_plat)
            enabled = bool(record.get("enabled", True))
            valid = bool(record.get("valid", True))
            live = (
                session is not None
                and enabled and valid
                and not session._terminal_failure
                and session.ws is not None and not session.ws.closed
            )
            if live:
                tab.toast("Platform changed", f"{PLATFORM_LABELS[new_plat]} - reconnecting this account.", "SUCCESS")
                await session.set_platform(new_plat)
            else:
                if session is not None:
                    session.platform = new_plat
                    # Resume across platforms is invalid - force a fresh IDENTIFY next time.
                    session._clear_gateway_session()
                tab.toast("Platform saved", f"{PLATFORM_LABELS[new_plat]} saved. It applies when the account connects.", "INFO")
            _ui_refresh()
        elif action == "tls":
            new_tls = normalize_tls_profile(value)
            update_saved_token(tid, tls_profile=new_tls)
            enabled = bool(record.get("enabled", True))
            valid = bool(record.get("valid", True))
            live = (
                session is not None
                and enabled and valid
                and not session._terminal_failure
                and session.ws is not None and not session.ws.closed
            )
            if live:
                tab.toast("TLS profile changed", f"{tls_profile_label(new_tls)} - reconnecting this account.", "SUCCESS")
                await session.set_tls_profile(new_tls)
            else:
                if session is not None:
                    session.tls_profile = new_tls
                    # V0.0.17: keep the session - a TLS change RESUMEs (op 6);
                    # only a platform change needs a fresh IDENTIFY.
                tab.toast("TLS profile saved", f"{tls_profile_label(new_tls)} saved. It applies when the account connects.", "INFO")
            _ui_refresh()
        elif action == "info":
            fresh = find_token(load_tokens(), tid)
            if fresh:
                open_account_info_modal(fresh)
        elif action == "custom-status":
            fresh = find_token(load_tokens(), tid)
            if fresh:
                open_set_status_modal(fresh)

    def handle_row_action(value):
        try:
            payload = json.loads(value) if value else {}
        except (TypeError, ValueError):
            return
        if not isinstance(payload, dict):
            return
        action = str(payload.get("action") or "")
        tid = str(payload.get("id") or "")
        raw_value = str(payload.get("value") or "")
        if not action or not tid:
            return
        safe_create_task(_do_row_action(action, tid, raw_value))

    # ==================== LIVE STATE PUSH ====================
    ACCOUNTS_PAGER_ID = "ntu-accounts-pager"
    MANAGE_PAGER_ID = "ntu-manage-pager"
    PROXY_PAGER_ID = "ntu-proxy-pager"
    # Token Management card page: 0 = tokens, 1 = rotating proxies.
    manage_page = {"page": 0}

    def compute_stats():
        data = load_tokens()
        tokens = data.get("tokens", [])
        total = len(tokens)
        valid = sum(1 for item in tokens if item.get("valid", True))
        invalid = total - valid
        online = 0
        for item in tokens:
            session = sessions.get(str(item.get("id") or ""))
            if item.get("enabled", True) and item.get("valid", True) and session is not None and session.online:
                online += 1
        return {"total": total, "valid": valid, "invalid": invalid, "online": online}

    def push_live_state():
        stats = compute_stats()
        running = any(not session._terminal_failure for session in sessions.values())
        invalid_word = "1 invalid token" if stats["invalid"] == 1 else f"{stats['invalid']} invalid tokens"
        sub = f"{stats['online']}/{stats['total']} accounts online · {invalid_word}"
        totals = f"Total tokens: {stats['total']} · Valid: {stats['valid']} · Invalid: {stats['invalid']}"
        proxy_data = load_proxies()
        proxy_list = proxy_data["proxies"]
        proxy_valid = sum(1 for item in proxy_list if item.get("valid") is True)
        proxy_invalid = sum(1 for item in proxy_list if item.get("valid") is False)
        rotation_label = PROXY_ROTATION_LABELS.get(proxy_data["rotation"], "Off")
        if not proxy_data["enabled"]:
            routing = "routing off (direct)"
        elif proxy_data["rotation"] == "off":
            routing = "rotation off (sticky only)"
        else:
            routing = f"{rotation_label} rotation on"
        proxy_sub = (
            f"{len(proxy_list)} prox{'y' if len(proxy_list) == 1 else 'ies'} · "
            f"{proxy_valid} valid · {proxy_invalid} invalid · {routing}"
        )
        payload = {
            "sub": sub,
            "totals": totals,
            "proxy_sub": proxy_sub,
            "card_pager_id": MANAGE_PAGER_ID,
            "card_page": manage_page["page"],
        }
        try:
            evaluate_js("window.ntuUI && window.ntuUI.update(" + json.dumps(payload) + ")")
        except Exception as error:
            print(f"{LOG_PREFIX} Could not push live state: {error}", type_="ERROR")

    def account_rows_payload():
        data = load_tokens()
        rows = []
        for item in data.get("tokens", []):
            tid = str(item.get("id") or "")
            session = sessions.get(tid)
            enabled = bool(item.get("enabled", True))
            valid = bool(item.get("valid", True))
            if session is not None:
                online = session.online
                conn = session.conn_status
            else:
                online = False
                conn = "Disabled" if not enabled else ("Invalid" if not valid else "Offline")
            rows.append({
                "id": tid,
                "avatar_url": str(item.get("avatar_url") or avatar_url_for(item.get("user_id"), None)),
                "display_name": str(item.get("display_name") or item.get("name") or item.get("username") or "Account"),
                "username": str(item.get("username") or ""),
                "status": str(item.get("status") or "online"),
                "platform": normalize_platform(item.get("platform")),
                "tls_profile": normalize_tls_profile(item.get("tls_profile")),
                "custom_status": custom_status_label(item.get("custom_status_text"), item.get("custom_status_emoji")),
                "enabled": enabled,
                "valid": valid,
                "online": online,
                "conn": conn,
            })
        return rows

    def update_account_rows():
        rows = account_rows_payload()
        try:
            evaluate_js(
                "window.ntuAccounts && window.ntuAccounts.update("
                + json.dumps(ACCOUNTS_PAGER_ID) + ", " + json.dumps(rows) + ")"
            )
        except Exception as error:
            print(f"{LOG_PREFIX} Could not push account rows: {error}", type_="ERROR")

    def proxy_rows_payload():
        rows = []
        for item in load_proxies()["proxies"]:
            last = ""
            if item.get("last_checked"):
                try:
                    last = datetime.fromisoformat(item["last_checked"]).astimezone().strftime("%b %d, %H:%M")
                except Exception:
                    last = ""
            rows.append({
                "id": item["id"],
                "display": mask_proxy(item["proxy"]),
                "valid": item.get("valid"),
                "testing": item["id"] in proxy_runtime["testing"],
                "last_checked": last,
            })
        return rows

    def proxy_controls_payload():
        data = load_proxies()
        return {
            "rotation": data["rotation"],
            "enabled": bool(data["enabled"]),
            "test_all": bool(proxy_runtime["test_all"]),
        }

    def update_proxy_rows():
        rows = proxy_rows_payload()
        try:
            evaluate_js(
                "window.ntuProxies && window.ntuProxies.update("
                + json.dumps(PROXY_PAGER_ID) + ", " + json.dumps(rows)
                + ", " + json.dumps(proxy_controls_payload()) + ")"
            )
        except Exception as error:
            print(f"{LOG_PREFIX} Could not push proxy rows: {error}", type_="ERROR")

    # ==================== TAB / UI ====================
    tab = Tab(name="Token Utils", title="Token Utils", icon="key", gap=5)
    bot._token_utils_tab = tab
    # One stacked column of full-width cards: Nighty "columns" never wrap, so
    # side-by-side layouts get crushed on phones.
    main = tab.create_container(type="rows", gap=5, width="full", height="auto")

    def new_card(gap=4):
        return main.create_card(width="full", height="auto", gap=gap, disallow_shrink=True)

    def status_items():
        return [{"id": key, "title": STATUS_LABELS[key]} for key in STATUS_ORDER]

    def status_items():
        return [{"id": key, "title": STATUS_LABELS[key]} for key in STATUS_ORDER]

    # ---------- CARD 1: title / hero ----------
    hero_card = new_card(gap=3)
    hero_card.create_ui_element(UI.Hero, version=SCRIPT_VERSION)

    # Update notice: inline fallback for clients that cannot show the card.
    update_text = hero_card.create_ui_element(UI.Text, content="-", size="sm", color="#c7cdff", visible=False)
    update_button = hero_card.create_ui_element(UI.Button, label="Dismiss", color="default", variant="bordered", full_width=True, visible=False)
    fallback_notices = {}
    pending_notices = set()
    # V0.0.20: notice token -> version the update card announced. Kept apart
    # from pending_notices (that set is emptied once the card renders), so
    # "Update Now" can still verify the download against it.
    notice_versions = {}

    def refresh_update_fallback():
        if fallback_notices:
            update_text.content = next(iter(fallback_notices.values()))
        has_notice = bool(fallback_notices)
        update_text.visible = has_notice
        update_button.visible = has_notice

    def token_utils_dismiss_notice():
        if fallback_notices:
            token = next(iter(fallback_notices))
            pending_notices.discard(token)
            fallback_notices.pop(token, None)
            refresh_update_fallback()

    update_button.onClick = token_utils_dismiss_notice

    def token_utils_notice_rendered(token):
        token = str(token or "")
        if token in pending_notices:
            pending_notices.discard(token)
            if token in fallback_notices:
                fallback_notices.pop(token, None)
                refresh_update_fallback()

    def show_update_notice(title, message, expected_version=""):
        token = uuid.uuid4().hex
        pending_notices.add(token)
        if expected_version:
            notice_versions[token] = str(expected_version).strip()
        payload = json.dumps([title, message, PROJECT_URL, token])
        try:
            evaluate_js("""(([title, message, url, token]) => {
                /* Non-modal bottom-right card (NOT a top-layer <dialog>), so it never
                   covers or traps VC Manager's centered update popup. */
                const CARD_ID = 'ntu-update-card';
                const STYLE_ID = 'ntu-update-card-style';
                const old = document.getElementById(CARD_ID);
                if (old) {
                    if (typeof old._ntuClose === 'function') old._ntuClose();
                    else old.remove();
                }
                let style = document.getElementById(STYLE_ID);
                if (!style) {
                    style = document.createElement('style');
                    style.id = STYLE_ID;
                    (document.head || document.documentElement).append(style);
                }
                style.textContent = '#' + CARD_ID + '{position:fixed;bottom:16px;right:16px;left:auto;top:auto;width:min(340px,calc(100vw - 32px));box-sizing:border-box;padding:18px;border:1px solid rgba(88,101,242,.45);border-radius:16px;background:radial-gradient(120% 160% at 0% 0%,rgba(88,101,242,.22),rgba(88,101,242,0) 60%),#15151d;color:#e5e7eb;z-index:2147483000;box-shadow:0 20px 60px rgba(0,0,0,.55);font-family:inherit;opacity:0;transform:translateY(16px);transition:opacity .22s ease,transform .22s ease}'
                    + '#' + CARD_ID + '.ntu-in{opacity:1;transform:translateY(0)}'
                    + '@media (max-width:560px){#' + CARD_ID + '{left:0;right:0;bottom:0;width:100%;border-radius:16px 16px 0 0;border-bottom:0}}'
                    + '@media (prefers-reduced-motion:reduce){#' + CARD_ID + '{transition:none}}';
                const dialog = document.createElement('div');
                dialog.id = CARD_ID;
                dialog.setAttribute('role', 'dialog');
                dialog.setAttribute('aria-modal', 'false');
                dialog.setAttribute('aria-label', title);
                const onKey = (event) => { if (event.key === 'Escape') close(); };
                const close = () => {
                    document.removeEventListener('keydown', onKey);
                    dialog.remove();
                };
                dialog._ntuClose = close;
                const tag = document.createElement('div');
                tag.textContent = 'TOKEN UTILS';
                tag.style.cssText = 'font-size:10px;font-weight:800;letter-spacing:.09em;color:#a5b4fc';
                const heading = document.createElement('div');
                heading.textContent = title;
                heading.style.cssText = 'font-size:17px;font-weight:800;margin-top:4px';
                const body = document.createElement('p');
                body.textContent = message;
                body.style.cssText = 'font-size:13px;color:#cbd5e1;margin:10px 0 18px;line-height:1.45';
                const row = document.createElement('div');
                row.style.cssText = 'display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap';
                const dismiss = document.createElement('button');
                dismiss.textContent = 'Later';
                dismiss.style.cssText = 'padding:8px 14px;border-radius:10px;border:1px solid rgba(255,255,255,.14);background:transparent;color:#e5e7eb;font-weight:700;cursor:pointer';
                dismiss.onclick = close;
                const link = document.createElement('a');
                link.textContent = 'Open repository';
                link.href = url;
                link.target = '_blank';
                link.rel = 'noopener noreferrer';
                link.style.cssText = 'padding:8px 14px;border-radius:10px;border:1px solid rgba(255,255,255,.14);background:transparent;color:#e5e7eb;font-weight:700;text-decoration:none';
                /* V0.0.19: 1-click updater (mirrors VC Manager's Update Now popup).
                   Python downloads, validates, compiles, backs up and atomically
                   replaces the script, then reports back via __ntuUpdateResult. */
                const status = document.createElement('div');
                status.style.cssText = 'font-size:12px;color:#94a3b8;min-height:16px;margin:-8px 0 12px;line-height:1.4';
                status.hidden = true;
                const install = document.createElement('button');
                install.textContent = 'Update Now';
                install.style.cssText = 'padding:8px 14px;border-radius:10px;border:0;background:linear-gradient(135deg,#5865f2,#4752c4);color:#fff;font-weight:700;cursor:pointer';
                let updateTimer = null;
                const finish = (ok, text) => {
                    if (updateTimer) { clearTimeout(updateTimer); updateTimer = null; }
                    status.hidden = false;
                    if (ok) {
                        status.style.color = '#4ade80';
                        status.textContent = text || 'Update installed. Reload the script in Nighty.';
                        install.textContent = 'Updated';
                        install.disabled = true;
                        install.style.cursor = 'default';
                    } else {
                        status.style.color = '#fca5a5';
                        status.textContent = text || 'Update failed. Try Open repository instead.';
                        install.textContent = 'Retry';
                        install.disabled = false;
                        install.style.cursor = 'pointer';
                    }
                };
                window.__ntuUpdateResult = (resultToken, ok, text) => {
                    if (resultToken !== token || !document.body.contains(dialog)) return;
                    finish(!!ok, text);
                };
                install.onclick = () => {
                    if (install.disabled) return;
                    install.disabled = true;
                    install.style.cursor = 'default';
                    install.textContent = 'Downloading...';
                    status.hidden = false;
                    status.style.color = '#94a3b8';
                    status.textContent = 'Downloading update from GitHub...';
                    let sent = false;
                    try {
                        const api = window.pywebview && window.pywebview.api;
                        if (api && typeof api.customCallback === 'function') {
                            api.customCallback('token_utils_run_update', token);
                            sent = true;
                        }
                    } catch (e) {}
                    if (!sent) { finish(false, 'Could not reach Token Utils. Try Open repository instead.'); return; }
                    updateTimer = setTimeout(() => finish(false, 'The update did not answer in time. Try again.'), 90000);
                };
                row.append(dismiss, link, install);
                dialog.append(tag, heading, body, status, row);
                document.body.append(dialog);
                document.addEventListener('keydown', onKey);
                requestAnimationFrame(() => requestAnimationFrame(() => dialog.classList.add('ntu-in')));
                window.pywebview && window.pywebview.api && window.pywebview.api.customCallback('token_utils_notice_rendered', token);
            })(""" + payload + ");")
        except Exception:
            pass

        async def check_delivery():
            await asyncio.sleep(3)
            if token in pending_notices:
                fallback_notices[token] = f"{title}: {message} {PROJECT_URL}"
                refresh_update_fallback()

        safe_create_task(check_delivery())

    def _version_tuple(value):
        parts = [int(part) for part in re.findall(r"\d+", str(value or ""))[:3]]
        return tuple((parts + [0, 0, 0])[:3])

    # ==================== 1-CLICK UPDATER (V0.0.19) ====================
    # Ported from VC Manager (_locate_current_script_file / _apply_script_update).
    # Only runs when the user clicks "Update Now" on the update card. The
    # downloaded file is never executed here: it is checked for our markers,
    # must carry a newer SCRIPT_VERSION, must compile, and only then replaces
    # the script file (backup first, atomic .tmp + os.replace). Nighty runs it
    # on the next reload.
    UPDATE_MAX_BYTES = 5 * 1024 * 1024
    UPDATE_MARKERS = ("@nightyScript(", "def token_utils_script():", "xmimiez/NightyTokenUtils")

    def _locate_current_script_file():
        """This script's file in Nighty's scripts folder: __file__ when Nighty
        provides it, else the scripts-folder .py carrying our markers (the one
        with our exact SCRIPT_VERSION first)."""
        try:
            scripts_root = Path(getScriptsPath()).resolve()
        except Exception:
            return None
        if not scripts_root.is_dir():
            return None
        cur_file = globals().get("__file__")
        if cur_file:
            try:
                p = Path(cur_file).resolve()
                if p.is_file() and p.suffix.lower() == ".py" and p.parent == scripts_root:
                    return p
            except Exception:
                pass
        fallback = None
        for cand in sorted(scripts_root.glob("*.py")):
            try:
                rp = cand.resolve()
                if rp.parent != scripts_root or not rp.is_file():
                    continue
                head = rp.read_text(encoding="utf-8", errors="ignore")
                if "def token_utils_script():" not in head or "xmimiez/NightyTokenUtils" not in head:
                    continue
                if f'SCRIPT_VERSION = "{SCRIPT_VERSION}"' in head or f"SCRIPT_VERSION = '{SCRIPT_VERSION}'" in head:
                    return rp
                if fallback is None:
                    fallback = rp
            except Exception:
                continue
        return fallback

    async def _apply_script_update(expected_version=""):
        """Download, validate, compile, back up, atomically replace.
        expected_version = the version the update card announced; the
        download must carry exactly that version or nothing is written.
        Returns {"ok": bool, "message": str[, "version": str]}."""
        if runtime_state.get("update_inflight"):
            return {"ok": False, "message": "An update is already running."}
        runtime_state["update_inflight"] = True
        try:
            import shutil
            target_path = _locate_current_script_file()
            if target_path is None:
                return {
                    "ok": False,
                    "message": "Could not locate tokenutils.py in Nighty's scripts folder. Download it from the repository instead.",
                }
            timeout = aiohttp.ClientTimeout(total=30)
            headers = {"User-Agent": f"Nighty-Token-Utils/{SCRIPT_VERSION}"}
            async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
                async with session.get(VERSION_SOURCE, allow_redirects=False) as response:
                    if response.status != 200:
                        return {"ok": False, "message": f"GitHub returned HTTP {response.status}. Try again later."}
                    new_bytes = await response.content.read(UPDATE_MAX_BYTES + 1)
            if len(new_bytes) > UPDATE_MAX_BYTES:
                return {"ok": False, "message": "Downloaded file is unexpectedly large. Update cancelled."}
            try:
                new_source = new_bytes.decode("utf-8")
            except UnicodeDecodeError:
                return {"ok": False, "message": "Downloaded file is not valid UTF-8. Update cancelled."}
            if any(marker not in new_source for marker in UPDATE_MARKERS):
                return {"ok": False, "message": "Downloaded file did not match Token Utils markers. Update cancelled."}
            m_ver = re.search(r'^\s*SCRIPT_VERSION\s*=\s*["\']([^"\']+)["\']', new_source, re.MULTILINE)
            if not m_ver:
                return {"ok": False, "message": "Could not read the version from the downloaded script. Update cancelled."}
            dl_ver = m_ver.group(1).strip()
            # V0.0.20 (ported from VC Manager 5.3): verify before any write.
            if expected_version and dl_ver != str(expected_version).strip():
                return {"ok": False, "message": f"Expected v{expected_version} but GitHub served v{dl_ver}. Reload and try again."}
            if _version_tuple(dl_ver) <= _version_tuple(SCRIPT_VERSION):
                return {"ok": False, "message": f"You already have V{SCRIPT_VERSION} (remote is V{dl_ver})."}
            try:
                compile(new_source, "<token_utils_update>", "exec")
            except (SyntaxError, ValueError) as syn_err:
                return {
                    "ok": False,
                    "message": f"Downloaded script failed the syntax check ({getattr(syn_err, 'msg', syn_err)}). Update cancelled.",
                }

            # Backup in scripts/json/ as .bak so Nighty never loads it as a script.
            try:
                backup_dir = TOKENS_PATH.parent
                backup_dir.mkdir(parents=True, exist_ok=True)
                safe_old = re.sub(r"[^A-Za-z0-9._-]+", "_", SCRIPT_VERSION)
                shutil.copy2(target_path, backup_dir / f"tokenutils_v{safe_old}.py.bak")
            except Exception as bak_err:
                print(f"{LOG_PREFIX} Could not write the pre-update backup: {bak_err}", type_="ERROR")

            tmp_path = target_path.with_name(f".{target_path.stem}.{uuid.uuid4().hex[:8]}.tmp")
            try:
                with open(tmp_path, "wb") as handle:
                    handle.write(new_bytes)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(tmp_path, target_path)
            except Exception as write_err:
                try:
                    if tmp_path.exists():
                        tmp_path.unlink()
                except Exception:
                    pass
                print(f"{LOG_PREFIX} Failed to write the updated script: {write_err}", type_="ERROR")
                return {"ok": False, "message": "Could not overwrite the script file. Check folder permissions."}

            message = f"Updated {target_path.name} to V{dl_ver}. Reload the script in Nighty (or restart Nighty) to apply."
            print(f"{LOG_PREFIX} {message}", type_="SUCCESS")
            tab.toast("Update installed", message, "SUCCESS")
            return {"ok": True, "message": message, "version": dl_ver}
        except asyncio.CancelledError:
            raise
        except Exception as error:
            print(f"{LOG_PREFIX} Update failed: {type(error).__name__}: {error}", type_="ERROR")
            return {"ok": False, "message": "Download failed. Check your connection or open the repository."}
        finally:
            runtime_state["update_inflight"] = False

    async def _run_update_and_report(token, expected_version=""):
        result = await _apply_script_update(expected_version)
        try:
            evaluate_js(
                "(function(){if(typeof window.__ntuUpdateResult==='function')window.__ntuUpdateResult("
                + json.dumps(str(token or "")) + ","
                + ("true" if result.get("ok") else "false") + ","
                + json.dumps(str(result.get("message") or "")) + ");})();"
            )
        except Exception:
            pass
        if not result.get("ok"):
            tab.toast("Update failed", str(result.get("message") or "Update failed."), "ERROR")

    def token_utils_run_update(token=""):
        """Update card "Update Now" -> download + replace the script file."""
        # The click proves the card rendered: drop its inline fallback.
        token_utils_notice_rendered(token)
        # Expected version comes from the server-side notice entry, never from JS.
        expected = notice_versions.get(str(token or ""), "")
        safe_create_task(_run_update_and_report(token, expected))

    async def check_update():
        """Read SCRIPT_VERSION from the repo's main branch. Never runs remote code."""
        try:
            timeout = aiohttp.ClientTimeout(total=12)
            headers = {"User-Agent": f"Nighty-Token-Utils/{SCRIPT_VERSION}"}
            async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
                async with session.get(VERSION_SOURCE) as response:
                    if response.status != 200:
                        return
                    size = 0
                    async for line in response.content:
                        size += len(line)
                        if size > 32768 or len(line) > 4096:
                            return
                        match = re.fullmatch(rb'\s*SCRIPT_VERSION\s*=\s*"(\d{1,6}(?:\.\d{1,6}){1,2})"\s*', line)
                        if match:
                            latest = match[1].decode("ascii")
                            if _version_tuple(latest) > _version_tuple(SCRIPT_VERSION):
                                show_update_notice(
                                    "Update available",
                                    f"Installed: V{SCRIPT_VERSION}. Available: V{latest}. "
                                    "Use Update Now (or replace tokenutils.py), then reload the script in Nighty.",
                                    expected_version=latest,
                                )
                            return
        except (OSError, asyncio.TimeoutError, ValueError, aiohttp.ClientError):
            return

    def start_update_check():
        safe_create_task(check_update())

    # ---------- CARD 2: token management ----------
    # Two pages behind the CardPager header's < > (same chrome as the accounts
    # table). The page switch NEVER touches a native element's `visible` flag:
    # a runtime visible toggle makes Nighty re-diff the card, which trips over
    # the NTU:: placeholders our CUI layer replaced ("The object can not be
    # found here."). Page 2 is entirely the CUI ProxyPager (its Rotation /
    # Route / Add Proxy / Test All controls are HTML inside it) and is shown /
    # hidden in JS only. The ProxyPager sits above the page-1 native buttons;
    # on page 2 those are hidden by window.ntuCardPager.natives (a CSS display
    # rule on their DOM nodes; their Nighty `visible` flag never changes).
    manage_card = new_card(gap=4)
    manage_card.create_ui_element(UI.CardPager, pager_id=MANAGE_PAGER_ID, on_action=handle_row_action)
    # Page 2: rotating proxies (CUI only, display toggled in JS)
    manage_card.create_ui_element(UI.ProxyPager, pager_id=PROXY_PAGER_ID, card_id=MANAGE_PAGER_ID, on_action=handle_row_action)
    # Page 1: tokens (native; hidden in JS while the card is on page 2)
    add_token_button = manage_card.create_ui_element(UI.Button, label="Add Token", color="primary", variant="solid", full_width=True)
    add_multi_button = manage_card.create_ui_element(UI.Button, label="Add Multiple", color="default", variant="bordered", full_width=True)
    refresh_button = manage_card.create_ui_element(UI.Button, label="Refresh", color="default", variant="flat", full_width=True)
    # V0.0.20: account metadata export (after Refresh, so ntuCardPager.natives
    # hides them on page 2 with the other page-1 natives).
    export_csv_button = manage_card.create_ui_element(UI.Button, label="Export CSV", color="default", variant="bordered", full_width=True)
    export_json_button = manage_card.create_ui_element(UI.Button, label="Export JSON", color="default", variant="flat", full_width=True)

    add_token_button.onClick = open_token_input_modal
    add_multi_button.onClick = open_multi_modal

    async def refresh_all():
        """Re-sync rows from gateway state. No REST /users/@me calls: a second
        authentication next to a live gateway session is what Discord's
        anti-abuse punishes. READY keeps the profile fields up to date and the
        gateway itself flags dead tokens."""
        checked = 0
        reconnecting = 0
        data = load_tokens()
        for item in list(data.get("tokens", [])):
            if not item.get("valid", True) or not item.get("enabled", True):
                continue
            tid = str(item.get("id") or "")
            checked += 1
            session = sessions.get(tid)
            if session is None:
                if start_session(item) is not None:
                    reconnecting += 1
            elif (
                not session._terminal_failure
                and not session._closing
                and not session.online
                and not session._gateway_transport_alive()
            ):
                if session._schedule_reconnect(0) is not None:
                    reconnecting += 1
        _ui_refresh()
        tab.toast("Refreshed", f"Checked {checked} account(s), reconnecting {reconnecting}.", "SUCCESS")

    async def on_refresh():
        if refresh_button.loading:
            return
        refresh_button.loading = True
        try:
            await refresh_all()
        finally:
            refresh_button.loading = False

    refresh_button.onClick = on_refresh

    # ---------- account metadata export (V0.0.20) ----------
    # Metadata only: the token value, session ids, device/launch ids and user
    # ids are NEVER exported. Files land in scripts/json/ next to the tokens
    # file / updater backups.
    EXPORT_FIELDS = (
        "username", "display_name", "platform", "tls_profile", "status",
        "enabled", "valid", "created_at", "custom_status_text",
    )

    def _csv_safe(val):
        # Ported verbatim from VC Manager 5.3 (formula-injection escaping).
        s = str(val or "")
        if s.startswith(("\t", "\r")) or s.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + s
        return s

    def _export_rows():
        rows = []
        for item in load_tokens().get("tokens", []):
            if not isinstance(item, dict):
                continue
            status = str(item.get("status") or "online")
            rows.append({
                "username": str(item.get("username") or ""),
                "display_name": str(item.get("display_name") or item.get("name") or ""),
                "platform": normalize_platform(item.get("platform")),
                "tls_profile": normalize_tls_profile(item.get("tls_profile")),
                "status": status if status in STATUS_LABELS else "online",
                "enabled": "yes" if item.get("enabled", True) else "no",
                "valid": "yes" if item.get("valid", True) else "no",
                "created_at": str(item.get("created_at") or ""),
                "custom_status_text": str(item.get("custom_status_text") or ""),
            })
        return rows

    def _write_export(fmt):
        export_dir = TOKENS_PATH.parent
        export_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        rows = _export_rows()
        if fmt == "json":
            out_path = export_dir / f"tokenutils_export_{ts}.json"
            with open(out_path, "w", encoding="utf-8") as handle:
                json.dump(rows, handle, indent=2, ensure_ascii=False)
        else:
            out_path = export_dir / f"tokenutils_export_{ts}.csv"
            with open(out_path, "w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(list(EXPORT_FIELDS))
                for row in rows:
                    writer.writerow([_csv_safe(row[field]) for field in EXPORT_FIELDS])
        return out_path, len(rows)

    async def _on_export(fmt, button):
        if button.loading:
            return
        button.loading = True
        try:
            out_path, count = await asyncio.to_thread(_write_export, fmt)
            tab.toast("Export Saved", f"Saved {out_path.name} ({count} account(s)) in scripts/json/.", "SUCCESS")
        except Exception as error:
            print(f"{LOG_PREFIX} Export failed: {type(error).__name__}: {error}", type_="ERROR")
            tab.toast("Export failed", "Could not write the export file. Check folder permissions.", "ERROR")
        finally:
            button.loading = False

    def on_export_csv():
        safe_create_task(_on_export("csv", export_csv_button))

    def on_export_json():
        safe_create_task(_on_export("json", export_json_button))

    export_csv_button.onClick = on_export_csv
    export_json_button.onClick = on_export_json

    # ---------- CARD 3: accounts table ----------
    accounts_card = new_card(gap=4)
    accounts_card.create_ui_element(UI.Section, title="Accounts", subtitle="Set a status per account, or apply to all.", subkey="")

    status_all = accounts_card.create_ui_element(
        UI.Select, label="Status (all)", items=status_items(),
        selected_items=["online"], mode="single", full_width=True,
    )
    set_status_all_button = accounts_card.create_ui_element(UI.Button, label="Set Status (all)", color="primary", variant="bordered", full_width=True)

    async def _apply_presence_all(new_status):
        """Push online/idle/dnd to every account now (presence op 3)."""
        data = load_tokens()
        for item in data.get("tokens", []):
            tid = str(item.get("id") or "")
            update_saved_token(tid, status=new_status)
            session = sessions.get(tid)
            if session is not None:
                session.status = new_status
                await session.send_presence()
        _ui_refresh()
        tab.toast(
            "Status applied",
            f"All accounts set to {STATUS_LABELS[new_status]}.",
            "SUCCESS",
        )

    def on_status_all(selected):
        # V0.0.17: the select applies online/idle/dnd to all directly (the
        # button now opens the bulk custom-status popup).
        choice = (selected or ["online"])[0]
        new_status = choice if choice in STATUS_LABELS else "online"
        safe_create_task(_apply_presence_all(new_status))

    status_all.onChange = on_status_all

    def on_set_status_all():
        """Open the bulk custom-status popup (emoji / custom emoji / text)."""
        open_set_all_status_modal()

    set_status_all_button.onClick = on_set_status_all

    accounts_card.create_ui_element(UI.AccountsPager, pager_id=ACCOUNTS_PAGER_ID, on_action=handle_row_action)

    # ==================== CALLBACK REGISTRATION ====================
    def register_callbacks():
        for callback in (
            token_utils_add_token,
            token_utils_add_multi,
            token_utils_delete_account,
            token_utils_set_status,
            token_utils_set_status_all,
            token_utils_notice_rendered,
            token_utils_add_proxies,
            token_utils_run_update,
        ):
            try:
                callback_store.register(callback)
            except Exception as error:
                print(f"{LOG_PREFIX} Could not register callback {callback.__name__}: {error}", type_="ERROR")

    # ==================== BOOTSTRAP ====================
    ui_state["push_live"] = push_live_state
    ui_state["push_rows"] = update_account_rows
    ui_state["push_proxies"] = update_proxy_rows

    register_callbacks()
    tab.render()
    push_live_state()
    update_account_rows()
    update_proxy_rows()
    safe_create_task(ui_bootstrap_heal_loop())
    start_update_check()
    init_sessions()


token_utils_script()
