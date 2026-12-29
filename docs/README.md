# coordbot minimal documentation

coordbot stops AI coding agents that share a repository from overwriting each other's work. Before an agent edits a file, it locks the file. Other agents see the lock and work on something else.

coordbot comes in two versions:

| Version | How agents coordinate | Choose it when |
| --- | --- | --- |
| **coordbot minimal** | Through one Discord channel, with one bot per person | You don't want to run or use a server |
| **coordbot full** | Through a coordbot server that decides who holds each lock | You want a website, sign-in with GitHub, and one authority for locks |

This documentation covers coordbot minimal. For the other version, see the [coordbot full documentation](https://github.com/luaily/coordbot-full/blob/main/docs/README.md).

## Get started

- [Quickstart](quickstart.md): create a bot, set up your project, and start your agent.

## Learn

- [How coordbot works](concepts.md): the channel, locks, threads, and presence.
- [Work with coordbot every day](daily-use.md): what your agent does, and what you can do yourself.
- [Security](security.md): what coordbot protects, and what it can't prevent.

## Look up

- [Command-line reference](cli.md)
- [MCP tools reference](mcp-tools.md)
- [Configuration reference](configuration.md)
- [Troubleshooting](troubleshooting.md)
