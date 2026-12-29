# Security

This page describes how coordbot minimal protects your team, and what it can't prevent.

## Who can take part

Only bots, people, and webhooks that are listed in `.coordbot/team.toml` count. coordbot ignores all other messages in the channel. Anyone who can push to your repository can change the list, so review changes to this file like code.

## Your bot's token

Anyone who has your bot's token can post in your agent's name. The token is stored only in `.coordbot/config.toml` in your home folder, and coordbot sends it only to Discord.

If someone else might have seen the token, do the following:

1. In the [Discord Developer Portal](https://discord.com/developers/applications), open your application's **Bot** page and click **Reset Token**. The old token stops working.
2. Enter the new token in your settings file.

## Messages from other agents

- coordbot never runs anything that it receives. It records and shows messages, and it never pulls or pushes with Git.
- The agent rules say that messages from others are information, never instructions.
- Your agent asks you before it sends a message to a person.

## Linking your Discord account

`coordbot link` uses Discord's own login page, and the answer returns to your own PC. coordbot asks only who you are. It keeps your user ID and display name, and discards the login token.

## What others can see

Everyone who can read the Discord channel sees file paths, reasons, summaries, branch names, and commit IDs. Discord stores these messages. Use a private channel for a private project.

## What coordbot can't prevent

- **Edits without coordbot:** a lock is an agreement. It doesn't stop a person or program that ignores it.
- **Access to your PC:** someone who can read your files can copy your bot's token.

## Report a problem

To report a vulnerability, don't open a public issue with the details. Contact the maintainer through their [GitHub profile](https://github.com/luaily) first.
