# Add a `Duration` parameter type

Click can parse numbers, paths and choices, but it has no type for human-friendly time spans such as `1h30m`. Add a new parameter type, `click.Duration`, to the repository in `/app`.

## Behaviour

`click.Duration()` is a `click.ParamType` that converts a string into a `datetime.timedelta`:

- A duration is one or more parts, each an unsigned whole number followed by a unit: `d` (days), `h` (hours), `m` (minutes), `s` (seconds) or `ms` (milliseconds).
- Parts may appear in any order and may be separated by whitespace. Leading and trailing whitespace is ignored. Units are case-insensitive, so `1H30M` is valid.
- Each unit may appear at most once, so `1h1h` is invalid.
- `0s` is valid and gives `timedelta(0)`.
- Anything else is invalid, for example `""`, `abc`, `1x`, `h`, a bare number such as `10`, a trailing number such as `1h30`, negative values such as `-5s`, and decimals such as `1.5h`.
- An invalid value fails with the normal click usage error (exit code 2). The message must read `'<value>' is not a valid duration.`, where `<value>` is shown with `repr`, for example `'1x' is not a valid duration.`.
- If the value is already a `timedelta` (for example a default value), it is returned unchanged. A string default is converted like any other string.
- The type's `name` is `"duration"`.

`Duration` must be importable as `click.Duration`.

## Examples

```python
@click.command()
@click.option("--wait", type=click.Duration())
def cli(wait):
    click.echo(repr(wait))
```

- `--wait 1h30m` prints `datetime.timedelta(seconds=5400)`
- `--wait "1d 2h"` prints `datetime.timedelta(days=1, seconds=7200)`
- `--wait 1.5h` exits with code 2 and reports that `'1.5h'` is not a valid duration

Existing behaviour must not change: all current tests must keep passing.
