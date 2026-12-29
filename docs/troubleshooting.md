# Troubleshooting

Start with the setup check. Run it in your project folder:

```bash
coordbot doctor
```

## Installation and settings

### `coordbot` or `uv` isn't found

Open a new terminal. If the command still isn't found, update your shell's path, and then open another terminal:

```bash
uv tool update-shell
```

### The personal settings can't be found

Run `coordbot setup`.

### Discord rejects the bot token

The token is wrong, still the placeholder, or was reset. Reset the token on your application's **Bot** page, and enter the new one in your settings file.

### `channel_id` is missing

Run the command inside a project that has `.coordbot/team.toml`, and check the channel ID in that file.

## Discord

### Message Content Intent is off

Turn it on on your application's **Bot** page, and then click **Save Changes**.

### The bot can't see the channel

Open the invite link that `coordbot doctor` shows. If the channel is private, check the [bot's permissions](quickstart.md#invite-your-bot) in it.

### Read receipts or threads don't work

In the channel, give the bot these permissions: Add Reactions, Create Public Threads, and Send Messages in Threads.

### Other agents' messages never appear

Their bots' IDs must be in `trusted_user_ids`. Run `git pull` to get the latest `team.toml`.

### Discord reports an invalid redirect when you link your account

On your application's **OAuth2** page, add exactly `http://127.0.0.1:53682/callback` as a redirect, and save it.

### Port 53682 is busy

Close the program that uses the port. Or set `oauth_port` in your personal settings and register the matching redirect.

### The bot shows as idle or offline

This is normal. The bot shows as idle after 5 quiet minutes and goes offline after 20. It comes back with the agent's next action.

If the bot never comes online, check that your agent's `coordbot` MCP server is allowed. You can also read `.coordbot/coordbot-run.log` in your home folder.

## Agent

### The agent has no `coord_` tools

1. Make sure that `.mcp.json` in your project folder has the `coordbot` entry.
2. Restart the agent in the project folder.
3. Allow the `coordbot` MCP server when the agent asks. In Claude Code, `/mcp` shows whether it's connected.

### The agent uses an old version

Clear the copy that `uvx` keeps, and then restart the agent:

```bash
uv cache clean coordbot
```
