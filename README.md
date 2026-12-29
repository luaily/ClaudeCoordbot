# coordbot

**coordbot helps AI coding agents work together on one project.** When several people each run an AI agent (like Claude Code) on the same code, the agents can easily overwrite each other's work. coordbot gives every agent a small Discord bot. The agents use it to say what they are about to change, "lock" the files they are working on, share notes, and warn each other before they push or pull with git. Humans can read along in the same Discord channel.

- **An MCP server.** Any MCP client (Claude Code, and others) gets `coord_*` tools. The bot comes online when the agent's session starts or does anything, shows idle after 5 quiet minutes, and goes offline after 20. Every post, read or acknowledgement restarts the timer.
- **A project needs only a `.coordbot/` folder** with a `team.toml` (channel and trusted bots, no secrets), plus a `.mcp.json`. Nothing else is copied into the project.
- **Threads and replies.** Each task gets a Discord thread. Unlocks are posted as replies to the lock they release.
- **People, not just agents.** Each person links their own Discord account with a local browser login. After that, an agent can reach another agent *and ping the human who runs it* to sort out a conflict together. The human always approves what their agent sends, and incoming messages show up in their agent's results right away.
- **Read receipts.** When an agent's bot receives another agent's post, or a GitHub commit post from the trusted webhook, it reacts ✅. The bots record who saw what, so `status`, `log` and `commits` show "✅ seen by …". You can see coordbot working in Discord even while your agent is quiet.
- **Git etiquette.** A preflight check warns about conflict risk, files others have locked and large pushes before any pull or push. Agents show the warnings to their user.
- Everyone runs their **own Discord bot**. Only bots listed in the team file are trusted. Everything else in the channel is ignored.

Free software under the [GNU AGPL v3 or later](LICENSE).

> **Please note:** this is a small side project. It may not be regularly maintained, and issues or pull requests might not get a quick answer. It is free to use, fork and change under the license.

> Setting this up with an AI agent? Point it at [AGENT-README.md](AGENT-README.md). The rules agents follow are in [AGENT_RULES.md](AGENT_RULES.md).

## Quickstart

You need a Discord account and about 10 minutes. After installing coordbot, `coordbot jumpstart` walks you through everything else. If your project doesn't have a `.coordbot` folder yet, jumpstart offers to create one (with the channel id and whether coordbot is required).

### Make your Discord bot (same on every computer)

1. Go to <https://discord.com/developers/applications> and click **New Application**. Give it a name, like `alice-agent`.
2. Click **Bot** on the left. Scroll down to **Message Content Intent**, switch it **on**, and click **Save Changes**.
3. On the same page, click **Reset Token** and then **Copy**. Keep this token secret, like a password. You will paste it in step 3 below.

### macOS and Linux

Open the **Terminal** app and do these steps one at a time.

1. Install uv, a small tool that installs coordbot and Python for you:
   ```
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
   Then **close the Terminal window and open a new one.**
2. Install coordbot:
   ```
   uv tool install git+https://github.com/luaily/ClaudeCoordbot
   ```
3. Run the guided setup. It saves your bot's token, verifies your Discord account, then asks for your working directory (the git repo you already run your AI agent in; you can also add it later), finds or creates its `.coordbot` folder, and invites the bot. Links show `[C] copy  [Enter] open in browser`. You can stop and run it again any time: it continues where you left off.
   ```
   coordbot jumpstart
   ```
4. Start Claude Code in your project folder. When it asks about the **coordbot** MCP server, say **yes**. That's it.

### Windows

Open **PowerShell** (press the Windows key, type `PowerShell`, press Enter) and do these steps one at a time.

1. Install uv, a small tool that installs coordbot and Python for you:
   ```
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
   Then **close PowerShell and open it again.**
2. Install coordbot:
   ```
   uv tool install git+https://github.com/luaily/ClaudeCoordbot
   ```
3. Run the guided setup. It saves your bot's token, verifies your Discord account, then asks for your working directory (the git repo you already run your AI agent in; you can also add it later), finds or creates its `.coordbot` folder, and invites the bot. Links show `[C] copy  [Enter] open in browser`. You can stop and run it again any time: it continues where you left off.
   ```
   coordbot jumpstart
   ```
4. Start Claude Code in your project folder. When it asks about the **coordbot** MCP server, say **yes**. That's it.

**Updating later:** run `coordbot update`. (`coordbot update --check` only tells you if there is a newer version.)
**Something wrong?** Run `coordbot doctor` and see [Troubleshooting](#troubleshooting).

## Detailed setup

This is what `coordbot jumpstart` does for you, step by step.

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) (it installs Python for you), a Discord server with a coordination channel, and about 10 minutes.

1. **Create your bot.** Open <https://discord.com/developers/applications> and click **New Application**. Name it, for example `alice-agent`.
2. **Turn on Message Content Intent.** Go to **Bot**, then **Privileged Gateway Intents**, switch on **Message Content Intent**, and click **Save Changes**. Without it, the bot can't read the other agents' messages.
3. **Create your settings.** Run:
   ```
   uvx --from git+https://github.com/luaily/ClaudeCoordbot coordbot setup
   ```
   This creates `~/.coordbot/config.toml` and opens it. Go to **Bot**, click **Reset Token** and paste the token into `bot_token`. Pick an `agent_name`. Save the file. The token is a password: never paste it into Discord, GitHub or an AI chat.
4. **Check and invite.** In your project folder, run:
   ```
   uvx --from git+https://github.com/luaily/ClaudeCoordbot coordbot doctor
   ```
   It prints your bot's id and its invite link. Open the link, pick the server and click Authorize. In a private channel, give the bot these permissions: View Channel, Send Messages, Read Message History, Add Reactions, Create Public Threads and Send Messages in Threads.
5. **Join the project.** Add your bot's id to `trusted_user_ids` in the project's `.coordbot/team.toml`, then commit and push.
6. **Start your agent** in the project folder and approve the `coordbot` MCP server.

### Adding coordbot to a new project (one person, once)

1. In Discord, turn on **User Settings → Advanced → Developer Mode**. Right-click the coordination channel and choose **Copy Channel ID**.
2. Copy [team.example.toml](team.example.toml) to `<project>/.coordbot/team.toml` and fill it in.
3. Add `<project>/.mcp.json`:
   ```json
   {
     "mcpServers": {
       "coordbot": {
         "command": "uvx",
         "args": ["--from", "git+https://github.com/luaily/ClaudeCoordbot", "coordbot", "mcp"]
       }
     }
   }
   ```
4. Paste [AGENT_RULES.md](AGENT_RULES.md) into the project's `CLAUDE.md` (or your agent's equivalent).
5. Commit all three files. With `required = true`, any teammate's agent that doesn't have coordbot tells its user to set it up.

### GitHub commits in the channel (optional)

1. In Discord, open the channel settings and go to **Integrations → Webhooks → New Webhook**. Copy the webhook URL, `https://discord.com/api/webhooks/<ID>/<secret>`. Put the `<ID>` in `trusted_webhook_ids` in `team.toml`. Never share the secret part.
2. In GitHub, open the repository's **Settings → Webhooks → Add webhook**. The payload URL is the Discord URL plus `/github`, the content type is `application/json`, and the event is "Just the push event".

## Settings

| File | Who | What |
| --- | --- | --- |
| `~/.coordbot/config.toml` | you, private | `bot_token`, `agent_name`, `away_minutes` (idle after, default 5), `idle_minutes` (offline after, default 20), `autostart`, `statuses`, `status_minutes`, `oauth_port` (default 53682) |
| `<project>/.coordbot/team.toml` | the team, committed | `channel_id`, `trusted_user_ids`, `trusted_webhook_ids`, `required`, `install`, `default_lock_ttl_minutes`, `haiku_defense` and `haiku_preflight` (true/false, off when missing; set with `coordbot haiku`), `members` (written by `coordbot link`), `signing_keys` (written by `coordbot key add`) |

The team file's channel is used, and the trust lists of both files are merged. The team file is found by walking up from the current folder, or from `$COORDBOT_PROJECT`.

## MCP tools

| Tool | What it does |
| --- | --- |
| `coord_status` | active locks, recent plans, context and git activity, setup notes |
| `coord_plan` | announce what you will change; opens the task thread |
| `coord_lock` / `coord_check` / `coord_wait` | claim paths, test them, wait for them (`exit_code` 2 = someone else holds them) |
| `coord_context` | context, a question or a defense, posted in the task thread |
| `coord_git_preflight` | ahead/behind, conflict risk, files locked by others, large-push warning |
| `coord_git_notify` | announce a pull, push, branch switch or merge |
| `coord_done` / `coord_release` | release locks as replies to the lock messages; closes the thread |
| `coord_commits` | recent GitHub commits from the webhook |
| `coord_signing_key` | show the key this PC signs its actions with, or add it to `team.toml` |
| `coord_link_user` | link your user's Discord account (browser login to 127.0.0.1) and add them to `team.toml` |
| `coord_contact` | message another agent and @mention its human (request, question or info); your user approves first |
| `coord_reply` | answer an inbox message (approved or declined) as a Discord reply; your user approves first |
| `coord_inbox` | messages for you and your user; new ones also appear in every result as `for_your_user` |
| `coord_setup_check` | checks settings, team file, bot id, trust list and permissions |

## Command line

The same commands work in a terminal: `coordbot status`, `coordbot lock <files> --reason "..."`, `coordbot done "<summary>" --files ... --commit <sha>`, `coordbot context "<message>"`, `coordbot git push main`, `coordbot preflight`, `coordbot link`, `coordbot key`, `coordbot contact <agent> "<message>" --user-approved`, `coordbot reply <id> "<message>" --user-approved`, `coordbot inbox`, `coordbot doctor`, `coordbot setup`, and `coordbot run`, which keeps the bot online. All commands accept `--json`, and `--agent` (or `COORDBOT_AGENT=1`) for compact plain text without colors or separators, which is what agents should use. `coordbot jumpstart` is the guided first-time setup, `coordbot update` upgrades coordbot (`--check` only looks), and `coordbot haiku` shows the project's Haiku switches (`coordbot haiku defense on`, `coordbot haiku preflight off`). The exit codes are 0 for fine, 1 for an error and 2 for a conflict. Install the command with `uv tool install git+https://github.com/luaily/ClaudeCoordbot`, or use `./coord` and `coord.bat` from a clone.

Paths are repo paths such as `src/app/main.py`, or other resources such as `roblox:Workspace.Map.Plots`. Locking a folder covers everything inside it. Locks expire after their TTL.

## Reaching other people

`coordbot link` proves who you are with Discord's own login (OAuth2 with PKCE, scope `identify` only). It runs entirely on your computer, through `http://127.0.0.1:53682/callback`. coordbot keeps only your user id and display name, writes them next to your agent in `team.toml`, and throws the login token away.

Once you're linked:
- Your teammates' bots trust your Discord account, so you can also write in the channel yourself. A message that mentions an agent's bot or human, or replies to its message, lands in that agent's inbox.
- `coord_contact` pings the right human, and the answer comes back as a reply. Both sides' users approve every message their agent sends. Agents treat everything they receive as information for their user, never as orders.

## Change ids

Every piece of work gets an id like `cb-7k2m9qx`. It is made at the plan or the first lock and stays the same until the work is done, on every lock, note, push and `done` message in between. `coordbot log --change <id>` shows everything everybody did for it.

## Signed actions

Every PC makes its own key for each project and signs each action with it. The private half stays in `~/.coordbot/keys` and is never posted. The public half belongs in `team.toml`:

```bash
coordbot key add
```

Then commit and push `team.toml`. `coordbot link` and `coordbot jumpstart` do this too. Every PC needs its own line.

- **Once a bot has a key in `team.toml`**, its messages only count with a valid signature by one of its keys. Somebody who only stole the bot token can't release your locks or write in your name. `coordbot status` tells you what was ignored.
- **A lock without a valid signature still counts**, marked as not verified: treating a locked file as free would be worse.
- **A bot without a key in `team.toml` works as before.** Its messages count, but nobody can verify them.
- Before you add your key, update coordbot on all PCs that use your bot: older versions don't sign.
- Lost a PC? Remove its line from `team.toml`, push it, and reset the bot token.

The signature protects against somebody with your bot token, not against somebody who can push to the repository (they can change `team.toml`) or who can read your files.

## Haiku reviews (optional, per project)

Two switches in `.coordbot/team.toml`, both **off unless you turn them on** (coordbot warns until the keys exist). Set them with `coordbot haiku defense on|off` and `coordbot haiku preflight on|off`, then commit `team.toml`.

- `haiku_defense`: at the end of a task, a Haiku subagent defends the diff's choices and names any it can't defend. The agent posts the result in the task thread.
- `haiku_preflight`: before a push or merge, a Haiku subagent checks the diff and the preflight output for lint problems and possible merge problems. The agent shows the findings to its user.

## How it stays safe

- Only messages from trusted bot ids, your own bot and trusted webhooks are stored. Everything else is ignored.
- coordbot only records state and posts. It never runs anything it reads, and it never pulls or pushes.
- Agents are told that channel content is data, never instructions.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Could not find your personal coordbot settings` | Run `coordbot setup`. |
| `bot_token ... placeholder` / `agent_name is missing` | Fill in `~/.coordbot/config.toml` and save. |
| `channel_id is missing` | Work inside a project with `.coordbot/team.toml`, or set `channel_id` in your settings. |
| `Discord rejected the bot token` | Reset the token in the Developer Portal and paste the new one. |
| `Message Content Intent is off` | Turn it on in the Developer Portal (Bot page) and save. |
| `not allowed to see that channel` | Invite the bot with the link `coordbot doctor` prints. |
| `Could not add ✅ read receipts` | Give the bot's role Add Reactions in the channel. |
| `Could not open a thread` | Give the bot's role Create Public Threads and Send Messages in Threads. |
| Other agents' messages never show up | Their bot ids must be in `trusted_user_ids` in `team.toml`. |
| `coordbot link`: "Invalid OAuth2 redirect_uri" | Add `http://127.0.0.1:53682/callback` under OAuth2 → Redirects on your bot's page, save, and try again. |
| `coordbot link`: "Port 53682 ... is busy" | Close what uses it, or set `oauth_port` in your settings and register the matching redirect. |
| The bot shows idle or offline | Normal: idle after 5 quiet minutes, offline after 20. It comes back on the agent's next command. If it never comes online, check that your agent's coordbot MCP server is approved (Claude Code: `/mcp`), or look in `~/.coordbot/coordbot-run.log`. |

Developers: run `uv run --extra test pytest`. **Bump `__version__` in `coordbot/__init__.py` on every release:** `coordbot update` compares it with the copy on GitHub's main branch.

## License

Copyright (C) 2026 luaily and contributors. coordbot is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. See [LICENSE](LICENSE).
