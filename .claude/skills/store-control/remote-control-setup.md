# Remote Control setup for the freight folder

Remote Control keeps a Claude Code session running on the owner's own computer and lets the owner drive it from the
Claude app on the phone or from claude.ai. It starts **on that computer**, never from a cloud session.

Two ways to use `/store-control` from the phone:

- **A cloud session** on claude.ai/code with this repository. Nothing has to stay switched on at home. The Loyverse token is
  a credential saved on the cloud environment. This is the more reliable choice for the store refresh.
- **Remote Control** of the freight folder on the owner's computer. Use it when the work needs files or programs that
  exist only on that computer.

## A. In a cloud session

Say in one line that Remote Control starts on the owner's computer, not in this session. Then:

1. If the `list_computer_folders` tool exists, call it. If the freight folder is listed and online, call
   `request_computer_folder` with that entry; the owner approves on their device. If a folder is listed under
   "cannot be used", give its explanation. If the computer is offline, ask the owner to open Claude there and try again.
2. If no folder is listed, the owner chooses folders in the Claude desktop app: Settings, Claude Code, Remote Control.
   Say that page may not offer a way to add folders, and that the work can always be done in a session on that computer.
3. Carry on with everything that does not need the computer; never stand in for its files with made-up results.

## B. Requirements

- A claude.ai Pro, Max, Ultra, Team or Enterprise plan; on Team or Enterprise an Owner must switch on Remote Control in
  the Claude Code admin settings. API keys are not supported.
- Signed in with the claude.ai account (`/login`, or `claude auth login`). A long-lived `CLAUDE_CODE_OAUTH_TOKEN` or an
  `ANTHROPIC_API_KEY` stops it; remove them.
- Not available with Bedrock, Google Cloud, Microsoft Foundry or a custom `ANTHROPIC_BASE_URL`;
  `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` also disables it.
- The folder must be trusted: the first run asks `Trust <folder>? [y/N]`; answer `y`. The home folder itself cannot be used.
- The computer stays on and the `claude` process keeps running.

## C. Windows

1. Install Python 3 from python.org (tick "Add python.exe to PATH") and Git for Windows.
2. Install Claude Code (or the Claude desktop app) and sign in with the claude.ai account.
3. Get the repository and this branch, in a folder that is not the home folder itself:
   `git clone https://github.com/ahmed6980/freight` then, inside it,
   `git checkout claude/americas-stores-purchasing-bawpnd` (later: `git pull`).
4. PDFs: `py -3 -m pip install --user reportlab`.
5. Loyverse token: see "Loyverse token" below.
6. Start: open a terminal in the freight folder and run `claude remote-control --name "America's Stores"` (short:
   `claude rc`). Answer `y` to "Enable Remote Control?" and to the folder trust question. Press the spacebar to show a
   QR code. Alternatively, inside a running session type `/remote-control` (or `/rc`), or in the desktop app's Code tab
   use `/remote-control` or the Remote Control setting.
7. Keep it running: Settings, System, Power: screen and sleep "Never" while plugged in.

## D. Mac

1. Install Python 3 (python.org or `brew install python`) and the Xcode command-line tools (`xcode-select --install`, for git).
2. Install Claude Code (or the Claude desktop app) and sign in with the claude.ai account.
3. `git clone https://github.com/ahmed6980/freight`, then `cd freight` and `git checkout claude/americas-stores-purchasing-bawpnd`.
4. PDFs: `python3 -m pip install --user reportlab` (with Homebrew Python, if pip refuses, use a virtual environment:
   `python3 -m venv .venv && .venv/bin/pip install reportlab`, and run storectl with `.venv/bin/python`).
5. Loyverse token: see below.
6. Start: in the freight folder, `caffeinate -dimsu claude remote-control --name "America's Stores"` (`caffeinate`
   keeps the Mac awake while it runs). Answer `y` to both questions; press the spacebar for the QR code.

## E. From the phone

Open the Claude app, go to **Code**, open the session named "America's Stores" (or scan the QR code), and type
`/store-control`, `/store-control status` or `/store-control refresh`. One session at a time: two refreshes at once are
refused by the run lock.

## Loyverse token

The token gives full access to the Loyverse account (Loyverse has no read-only tokens); `storectl` only reads with it.
Create a dedicated access token in Loyverse Back Office (look for Integrations, Access tokens), and revoke any token
that was ever pasted into a chat.

- **Windows:** Start, type "environment variables", "Edit the environment variables for your account", New: name
  `LOYVERSE_TOKEN`, value the token. Close and reopen the terminal or the desktop app. Do not type it into PowerShell,
  which keeps a history file.
- **Mac:** store it in the Keychain: `security add-generic-password -a "$USER" -s loyverse-token -w` (it prompts for
  the value), then add to `~/.zshrc`:
  `export LOYVERSE_TOKEN="$(security find-generic-password -a "$USER" -s loyverse-token -w 2>/dev/null)"`.
- **Cloud session:** the token is a network credential saved on the cloud environment for host `api.loyverse.com`
  (the skill offers the secure form). It never appears in the session.
- Never put it in a file in the repository, in `.claude/settings.local.json`, or in a chat message.

## F. If it does not connect

| Message | Fix |
|---|---|
| "Workspace not trusted" | run `claude remote-control` in a terminal in the folder and answer `y` |
| "requires a claude.ai subscription" | `claude auth login`; remove `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` |
| "requires a full-scope login token" | remove `CLAUDE_CODE_OAUTH_TOKEN`, `claude auth login`, restart |
| "disabled by your organization's policy" | an Owner enables Remote Control in the admin settings |
| disconnected | if `claude` is still running it reconnects on its own; a stopped server resumes with `claude remote-control --continue` within about four hours |

Current documentation: https://code.claude.com/docs/en/remote-control
