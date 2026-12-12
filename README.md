<div align="center">

# Nighty Token Utils

Keeps every Discord account you add online from one Nighty tab, with per-token status and platform controls.

[![script version](https://img.shields.io/badge/script%20version-0.0.1-5865F2?style=flat-square)](./tokenutils.py)
[![NightyScript](https://img.shields.io/badge/NightyScript-5.1-111827?style=flat-square)](https://github.com/aboveproof/nighty-docs)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](https://github.com/aboveproof/nighty-docs/blob/main/docs/python-runtime.md)
[![License](https://img.shields.io/badge/license-MIT-227c57?style=flat-square)](./LICENSE)

</div>

## About

Token Utils adds a **Token Utils** tab to Nighty. Each saved token opens its own gateway session (IDENTIFY, heartbeat, presence) and stays connected with its own reconnect logic, so the account shows as online. Every token is verified against `/users/@me` before it is saved; invalid tokens are flagged and never retried.

Each account gets its own presence status (online, idle or DND) and spoofed platform. Platform properties follow [PlatformSpoofer](https://github.com/neoarz/PlatformSpoofer): Android, iOS, Desktop, Web, Xbox, PlayStation or VR. Changing a platform re-identifies that session so Discord shows the new client.

> [!WARNING]
> Nighty is a Discord selfbot. Running a user token in an automated client can violate Discord's Terms of Service and may put accounts at risk. This project is not affiliated with Discord or Nighty. You are responsible for how you use it.

## Features

| Area | What it does |
| --- | --- |
| Token onliner | Each token keeps its own gateway session with heartbeat, resume, exponential-backoff reconnect and a watchdog. |
| Adding tokens | Add one token in a password-masked popup, or paste many at once (one per line) with a live progress line while each is verified. |
| Validation | `GET /users/@me` before saving; duplicates and rejected tokens are reported, invalid tokens are flagged, never retried. |
| Per-token status | Online, idle or DND per account, applied through gateway presence. |
| Per-token platform | All PlatformSpoofer platforms; changing it re-identifies the session. |
| Apply to all | Write one status and platform to every token at once; per-row controls override it afterwards. |
| Accounts table | Paged table (8 per page) with a live Online / Offline / Invalid tag per token, per-row dropdowns, Set Status, Enable/Disable and a **&#8942;** menu. |
| &#8942; menu | Account details, copy token to clipboard (editable-textarea fallback if the clipboard is blocked) and a two-tap red Delete. |
| Refresh | Re-verifies every valid token and updates all counters and rows. |
| Update notice | Reads `SCRIPT_VERSION` from this repository's main branch and shows a Later / Open repository dialog when a newer version exists. |

The dashboard cards are custom (CUI) elements; every button, select and input a phone has to tap is a native Nighty control, laid out as one stacked column so nothing overflows on the mobile app.

## Requirements and installation

1. Use a working [Nighty](https://nighty.one/) installation with scripting enabled. The script runs inside Nighty's Python runtime, not as a standalone Python program.
2. Download [`tokenutils.py`](./tokenutils.py) and place it in `%APPDATA%\nighty selfbot\data\scripts\` on Windows.
3. Load or reload the script in Nighty and open the **Token Utils** tab.
4. Press **Add Token** (or **Add Multiple**), paste your tokens, and they come online.

### Updates

Once per load, the script makes an unauthenticated request to read `SCRIPT_VERSION` from the `main` branch of [xmimiez/NightyTokenUtils](https://github.com/xmimiez/NightyTokenUtils). A newer version opens a notice showing both versions, with **Later** and **Open repository** actions. Updates are manual: nothing is installed or executed from GitHub. If the repository is unreachable, Token Utils still works without update notices.

## Local data

Token Utils creates this file under Nighty's scripts directory:

```
json/tokenutils_tokens.json    Saved tokens with their settings and cached profile info
```

Do not commit or share this file. It contains usable Discord account tokens in plain text.

## Behavior and limits

- Keeping an account online means holding a gateway session open with its token. Discord may rate-limit or disconnect sessions; Token Utils reconnects with backoff but cannot bypass account locks, verification or bans.
- Platform spoofing changes what client the session identifies as; it does not change anything else about the account.
- The dashboard cards are custom (CUI) elements. On Nighty's mobile app they may not render; all settings still work there.
- The script depends on private Nighty and Discord behavior. Client or API updates can break individual features.

## Security

- Treat every Discord token as a password.
- Keep Nighty's script-data directory private.
- Never post `tokenutils_tokens.json` in an issue or support channel.
- Review the script before loading updates from a fork.

## Credits

- [xMimiez](https://github.com/xMimiez) (`Mime | @n0_.q3`)

The update workflow is inspired by [Nighty Giveaway Joiner](https://github.com/xmimiez/Nighty-Giveaway-Joiner). See also the [NightyScript documentation](https://github.com/aboveproof/nighty-docs).

## License

Nighty Token Utils is licensed under the [MIT License](./LICENSE).
