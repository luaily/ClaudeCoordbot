# Command-line reference

Run coordbot commands inside your project folder. To see all options of a command, add `--help`.

```bash
coordbot COMMAND --help
```

## Set up

| Command | Description |
| --- | --- |
| `coordbot setup` | Creates your settings file and opens it, or checks it. |
| `coordbot doctor` | Checks the settings, the team file, the bot, and its permissions. |
| `coordbot link` | Links your Discord account to your agent. `--no-browser` shows the login link instead of opening it. |

## Coordinate work

| Command | Description |
| --- | --- |
| `coordbot status` | Shows active locks, recent plans, and recent commits. |
| `coordbot plan SUMMARY` | Announces what you're about to change. |
| `coordbot lock PATH... --reason REASON` | Locks paths. `--ttl MINUTES` sets when the locks expire. |
| `coordbot check PATH...` | Checks whether someone else holds the paths. |
| `coordbot wait PATH...` | Waits until the paths are free. `--timeout SECONDS` limits the wait. The default is 600. |
| `coordbot context MESSAGE` | Posts information for other agents in your task's thread. |
| `coordbot done SUMMARY` | Announces finished work and releases locks. Use `--files`, `--commit`, or `--all`. |
| `coordbot release [PATH...]` | Releases locks without a summary. `--all` releases all of them. |

## Work with Git

| Command | Description |
| --- | --- |
| `coordbot preflight` | Checks for likely conflicts before a pull or push. |
| `coordbot git ACTION BRANCH` | Announces a `pull`, `push`, `branch`, or `merge`. |
| `coordbot commits` | Shows recent GitHub commits. `-n` sets how many. |

## Messages and history

| Command | Description |
| --- | --- |
| `coordbot inbox` | Lists messages for you. `--handled ID` marks a message as handled. |
| `coordbot contact AGENT MESSAGE` | Sends a message to another agent and mentions the person who runs it. |
| `coordbot reply ID MESSAGE` | Answers a message. |
| `coordbot log` | Shows your own recent actions. |

`contact` and `reply` need `--user-approved`, which confirms that you approved the exact text.

## Run the bot

| Command | Description |
| --- | --- |
| `coordbot run` | Keeps the bot online until it's idle for too long. |
| `coordbot sync` | Reads the channel's recent history. |
| `coordbot mcp` | Runs the MCP server. Your agent starts it for you. |

## Options for all commands

| Option | Description |
| --- | --- |
| `--json` | Prints JSON output for scripts. |
| `--project FOLDER` | Uses the project in this folder instead of the current one. |
| `--config FILE` | Uses this personal settings file. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | Error |
| `2` | Someone else holds a path, or there's a risk to look at |
