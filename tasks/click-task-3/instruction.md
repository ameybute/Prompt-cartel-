# Add command aliases to groups

A click group registers each subcommand under exactly one name. Add support for aliases: extra names that run the same command. Make the change in the repository in `/app`.

## Behaviour

- `Group.add_command(cmd, name=None, aliases=None)` accepts a new optional `aliases` argument: an iterable of extra names for the command.
- `Group.command(...)` (the decorator) accepts the same `aliases` keyword, for example `@cli.command(aliases=["ci", "cm"])`. The keyword is handled by the group and must not be passed on to the `Command` itself.
- Invoking any alias runs the same command as its main name. The main name keeps working.
- `Group.get_command(ctx, alias)` returns the command for an alias.
- Aliases are not separate commands: `Group.list_commands(ctx)` must **not** include them. It still returns the main names, sorted.
- In `--help` output, the command is listed once, with its aliases in brackets after the name, in the order they were registered, for example `commit (ci, cm)`. There must be no separate row for an alias.
- Registering an alias that is already used raises `ValueError`. That covers an alias equal to the command's own name, an alias that matches an existing command name or alias on the group, and an alias repeated in the same list. No part of the registration may happen when it fails.
- Unknown names still fail with the existing `No such command` error.
- Existing groups that do not use aliases must behave exactly as before.

## Example

```python
@click.group()
def cli():
    pass

@cli.command(aliases=["ci", "cm"])
def commit():
    click.echo("committed")
```

- `cli ci` prints `committed`
- `cli --help` lists `commit (ci, cm)` under Commands and nothing for `ci` or `cm` on their own

Existing behaviour must not change: all current tests must keep passing.
