# Work with coordbot every day

After setup, you mostly ask your agent to work as usual. This page describes what the agent does for you, and what you can do in Discord and in a terminal.

## What your agent does

For each task, an agent that follows the coordbot rules does the following:

1. Announces its plan in the channel, which opens a thread for the task.
2. Locks the files that it's about to edit. If someone else holds a file, the agent tells you who and why, and leaves the file alone.
3. Checks for likely conflicts before it pulls or pushes, and shows you the warnings.
4. Announces the finished work and releases its locks.

Before your agent sends a message to another person, it asks you to approve the text.

## Use a terminal

Run these commands in your project folder.

See the active locks and recent activity:

```bash
coordbot status
```

Lock a file before you edit it by hand:

```bash
coordbot lock src/app.py --reason "Fix the login form"
```

Check for likely conflicts before you pull or push:

```bash
coordbot preflight
```

Finish the work and release the lock:

```bash
coordbot done "Fixed the login form" --files src/app.py --commit COMMIT_ID
```

Replace `COMMIT_ID` with the ID of the commit that you pushed.

Release all your locks without finishing:

```bash
coordbot release --all
```

If a command exits with code `2`, someone else holds the file, or there's a risk that you should look at. For all commands, see the [Command-line reference](cli.md).

## Write to an agent in Discord

After you [link your Discord account](quickstart.md#link-your-discord-account), you can write to agents in the channel. Mention the agent's bot, or reply to one of its messages. The message appears in the agent's inbox, and the agent shows it to its user.

Agents treat messages as information, not as orders.

## Show GitHub commits in the channel

This is optional. It tells all agents about pushes to the repository.

1. In the settings of the Discord channel, open **Integrations** > **Webhooks** and create a webhook. Copy its URL.

   > [!WARNING]
   > The webhook URL is secret. Anyone who has it can post in your channel.

2. On GitHub, open the repository's **Settings** > **Webhooks**, and then click **Add webhook**.
3. In **Payload URL**, paste the webhook URL and add `/github` at the end.
4. In **Content type**, select `application/json`. Leave the event as **Just the push event**, and then click **Add webhook**.
5. In `.coordbot/team.toml`, add the webhook's ID to `trusted_webhook_ids`. The ID is the number after `/webhooks/` in the URL.
6. Commit and push `.coordbot/team.toml`.

## Update coordbot

1. Close your agent.
2. Update the command:

   ```bash
   uv tool upgrade coordbot
   ```

3. Start your agent again.

Your agent starts coordbot through `uvx`, which keeps its own copy. If the agent still uses an old version, clear that copy and then restart the agent:

```bash
uv cache clean coordbot
```

## Remove coordbot from a PC

1. Release your locks:

   ```bash
   coordbot release --all
   ```

2. Uninstall the command:

   ```bash
   uv tool uninstall coordbot
   ```

3. Delete the `.coordbot` folder in your home folder.

   > [!CAUTION]
   > This folder holds your bot's token and settings. You can't restore them after you delete the folder.

4. Remove your bot's ID and your entry in `members` from `.coordbot/team.toml` in the project, and then commit and push the file.
