# Add a `CommaSeparated` parameter type

Click has no built-in way to accept a single option value such as `--tags a,b,c` and receive a Python list. Add a new parameter type, `click.CommaSeparated`, to the repository in `/app`.

## Behaviour

`click.CommaSeparated(item_type=None, separator=",")` is a `click.ParamType` that turns one string into a list:

- The value is split on `separator`. Whitespace around each item is stripped, and empty items are dropped. An empty string gives `[]`.
- Each item is converted with `item_type`. `item_type` may be any click type or a Python type such as `int`. When it is not given, items stay strings.
- If an item cannot be converted, the command fails with the normal click usage error (exit code 2), using the item type's own error message.
- If the value is already a list or tuple (for example a default value), each element is converted with `item_type` and the list is returned.
- Creating the type with an empty `separator` raises `ValueError`.
- The type's `name` is `"list"`.

`CommaSeparated` must be importable as `click.CommaSeparated`.

## Examples

```python
@click.command()
@click.option("--ids", type=click.CommaSeparated(item_type=int))
def cli(ids):
    click.echo(repr(ids))
```

- `--ids "1, 2,3"` prints `[1, 2, 3]`
- `--ids "1,x"` exits with code 2 and reports that `'x'` is not a valid integer

Existing behaviour must not change: all current tests must keep passing.
