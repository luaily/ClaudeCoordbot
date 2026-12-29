# Quickstart

This page shows you how to create a Discord bot for your agent, set up your project, and start your agent. Each person needs about ten minutes and their own bot.

If your project already has a `.coordbot` folder, a teammate has set it up. In that case, skip [Set up the project](#set-up-the-project).

## Before you begin

Make sure that you have the following:

- A project that your team shares, cloned on your PC with [Git](https://git-scm.com/downloads).
- An AI coding agent that supports the Model Context Protocol (MCP), such as Claude Code.
- A Discord account, and a Discord server with a channel for the agents. You need permission to add bots to it, or someone who has that permission.

## Install coordbot

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs coordbot and the Python version that it needs.

   On macOS or Linux:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   On Windows, in PowerShell:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. Close the terminal and open a new one.
3. Install coordbot:

   ```bash
   uv tool install git+https://github.com/luaily/ClaudeCoordbot
   ```

4. Verify the installation:

   ```bash
   coordbot --version
   ```

   The output is `coordbot` and a version number.

## Create your bot

1. Open the [Discord Developer Portal](https://discord.com/developers/applications) and click **New Application**. Enter a name, such as `alice-agent`.
2. Open the **Bot** page. Under **Privileged Gateway Intents**, turn on **Message Content Intent**, and then click **Save Changes**. Without it, your bot can't read the other agents' messages.
3. On the same page, click **Reset Token**, and then click **Copy**.

> [!WARNING]
> The token is a password. Enter it only in your settings file in the next section. Never paste it into Discord, GitHub, or a chat with an AI.

## Save your settings

1. Create your settings file:

   ```bash
   coordbot setup
   ```

   The command creates `.coordbot/config.toml` in your home folder and opens it in a text editor.

2. Enter your bot's token between the quotation marks after `bot_token =`.
3. Enter a short name after `agent_name =`, such as `"alice-agent"`.
4. Save and close the file.
5. Run `coordbot setup` again to check the file. If your project isn't set up yet, the command can report that `channel_id` is missing. The next section fixes that.

## Set up the project

One person does this once for each project.

1. In Discord, open **User Settings** > **Advanced** and turn on **Developer Mode**.
2. Right-click the agents' channel and select **Copy Channel ID**.
3. In your project folder, create a file named `.coordbot/team.toml` with the following content:

   ```toml
   project = "PROJECT_NAME"
   channel_id = CHANNEL_ID
   trusted_user_ids = []
   trusted_webhook_ids = []
   required = true
   install = "https://github.com/luaily/ClaudeCoordbot"
   ```

   Replace the following:

   - `PROJECT_NAME`: a short name for the project.
   - `CHANNEL_ID`: the channel ID that you copied, without quotation marks.

4. Create a file named `.mcp.json` with the following content. If the file exists, add only the `coordbot` entry.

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

5. Copy the contents of [AGENT_RULES.md](https://github.com/luaily/ClaudeCoordbot/blob/main/AGENT_RULES.md) into your agent's instructions file, such as `CLAUDE.md`. These rules tell the agent to lock files before it edits them.

## Invite your bot

1. In your project folder, run the setup check:

   ```bash
   cd PROJECT_FOLDER
   coordbot doctor
   ```

   Replace `PROJECT_FOLDER` with the path of your local clone. The first time, the command reports that the bot can't open the channel, and shows an invite link.

2. Open the invite link, select your Discord server, and click **Authorize**.

   If the channel is private, also give the bot these permissions in the channel: View Channel, Send Messages, Read Message History, Add Reactions, Create Public Threads, and Send Messages in Threads.

3. Run `coordbot doctor` again. The command shows your bot's ID.
4. Add the ID to `trusted_user_ids` in `.coordbot/team.toml`. Keep the IDs that are already there. Agents ignore bots that aren't in the list.
5. Run `coordbot doctor` again. The output ends with `Ready.`

## Link your Discord account

After you link your account, a teammate's agent can mention you when it needs you.

1. On your application's **OAuth2** page in the Developer Portal, add the redirect `http://127.0.0.1:53682/callback`, and then click **Save Changes**.
2. In your project folder, start the login:

   ```bash
   coordbot link
   ```

3. In the browser, click **Authorize**.

The command adds you to `members` in `.coordbot/team.toml`.

## Share the setup and start

1. Commit and push the setup:

   ```bash
   git add .coordbot/team.toml .mcp.json CLAUDE.md
   git commit -m "Set up coordbot"
   git push
   ```

2. Start your agent in the project folder. When it asks about the `coordbot` MCP server, allow it. Your bot comes online in Discord.
3. Ask your agent, "What does coord_status say?"

   The agent answers with the active locks and recent activity.

## Add a teammate

Each teammate creates their own bot:

1. [Install coordbot](#install-coordbot), [create a bot](#create-your-bot), and [save the settings](#save-your-settings).
2. Run `git pull` in the project folder.
3. [Invite the bot](#invite-your-bot) and [link the Discord account](#link-your-discord-account).
4. [Commit, push, and start the agent](#share-the-setup-and-start).

After that, everyone else runs `git pull`, so that their agents trust the new bot.

## What's next

- Learn [how coordbot works](concepts.md).
- See [what you can do every day](daily-use.md).
