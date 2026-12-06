# Add `conflicts_with` to options

Click has no built-in way to say that two options cannot be used together, so every program has to write its own check. Add a `conflicts_with` argument to `click.Option` (and therefore to `@click.option`) in the repository in `/app`.

## Behaviour

- `conflicts_with` is an optional sequence of **parameter names** (the Python names, such as `as_yaml`, not the flags). It is stored on the option as a tuple in the attribute `conflicts_with`; when it is not given the attribute is an empty tuple.
- After all parameters have been parsed, if an option that declares `conflicts_with` and any parameter it names were **both** given on the command line, the command fails with a usage error (exit code 2).
- The message must read `Option '<a>' cannot be used together with '<b>'.`, where `<a>` is the first declared name of the option that has `conflicts_with` (for example `--json`) and `<b>` is the first declared name of the conflicting parameter (for example `--yaml`). The check must give the same result whichever of the two options comes first on the command line.
- Only values that come from the command line count. A value from an environment variable or a default value never conflicts.
- Names in `conflicts_with` that do not match a parameter of the command are ignored.
- The check must be skipped while click is parsing with `resilient_parsing` (for example during shell completion).
- Commands that do not use `conflicts_with` must behave exactly as before.

## Example

```python
@click.command()
@click.option("--json", "as_json", is_flag=True, conflicts_with=["as_yaml"])
@click.option("--yaml", "as_yaml", is_flag=True)
def cli(as_json, as_yaml):
    ...
```

- `cli --json` and `cli --yaml` work.
- `cli --json --yaml` and `cli --yaml --json` both exit with code 2 and print `Option '--json' cannot be used together with '--yaml'.`

Existing behaviour must not change: all current tests must keep passing.
