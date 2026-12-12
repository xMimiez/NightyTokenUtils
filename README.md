# NightyTokenUtils

**Token Utils V0.0.1** — a [Nighty](https://nighty.one) script that keeps multiple Discord accounts online from one tab.

## Features
- **Token onliner** — each saved token opens its own gateway session (IDENTIFY op2, heartbeat op1, presence op3) and reconnects on its own with exponential backoff.
- **Per-token status** — set each account to online, idle or DND.
- **Per-token platform** — appear as Android, iOS, Desktop, Web, Xbox, PlayStation or VR (platform properties from [PlatformSpoofer](https://github.com/neoarz/PlatformSpoofer)). Changing the platform re-identifies the session.
- **Apply to all** — write one status + platform to every token at once; per-row controls override it afterwards.
- **Token management** — add one token (password-masked popup) or paste many at once, one per line. Every token is verified against `/users/@me` before it is saved; invalid tokens are flagged and never retried.
- **Accounts table** — paged (8 per page), live Online / Offline / Invalid tag per token, copy-to-clipboard with editable fallback, two-tap delete.
- **Update notice** — reads `SCRIPT_VERSION` from this repo's main branch and shows a Later / Open repository dialog when a newer version exists. Nothing is downloaded or run.

## Install
1. Open Nighty → Scripts → New script.
2. Paste the contents of [`tokenutils.py`](tokenutils.py) and save it as `tokenutils.py`.
3. Enable the script and open the **Token Utils** tab.

> Tokens are stored locally in Nighty's scripts JSON directory. Keep that directory private.

## Author
**Mime** — [github.com/xmimiez](https://github.com/xmimiez)
