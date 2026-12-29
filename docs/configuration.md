# Configuration reference

coordbot reads two files: one that your team shares, and one that belongs only to you.

## Team file

The team file is `.coordbot/team.toml` in your project. Commit it. It has no secrets.

| Setting | Description | Default |
| --- | --- | --- |
| `project` | A short name for the project. | The folder's name |
| `channel_id` | The Discord channel where the agents coordinate. | None |
| `trusted_user_ids` | The Discord IDs of your teammates' bots. | Empty |
| `trusted_webhook_ids` | The IDs of webhooks that post GitHub commits. | Empty |
| `members` | The people who run each agent. `coordbot link` writes it. | Empty |
| `required` | If `true`, an agent without coordbot asks its user to set it up before it edits anything. | `false` |
| `install` | Where teammates get coordbot. | None |
| `default_lock_ttl_minutes` | How long a lock lasts, in minutes. | `120` |

## Personal settings

Your personal settings are in `.coordbot/config.toml` in your home folder. Don't share or commit this file. It holds your bot's token.

| Setting | Description | Default |
| --- | --- | --- |
| `bot_token` | Your Discord bot's token. | None |
| `agent_name` | Your agent's name. Use letters, digits, hyphens, underscores, and periods. | None |
| `away_minutes` | Quiet minutes until the bot shows as idle. `0` means never. | `5` |
| `idle_minutes` | Quiet minutes until the bot goes offline. `0` means never. | `20` |
| `autostart` | If `true`, terminal commands start the bot in the background. | `true` |
| `statuses` | Texts that the bot shows as its status. | Empty |
| `status_minutes` | Minutes until the bot picks another status. | `15` |
| `oauth_port` | The local port that `coordbot link` uses. If you change it, register the matching redirect in the Developer Portal. | `53682` |

You can also set `channel_id`, `trusted_user_ids`, and `trusted_webhook_ids` here for projects without a team file. In a project with a team file, coordbot uses the team file's channel and combines both lists.

## Environment variables

| Variable | Description |
| --- | --- |
| `COORDBOT_PROJECT` | The project folder to use instead of the current one. |
| `COORDBOT_CONFIG` | The personal settings file to use. |
