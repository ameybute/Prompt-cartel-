# Add `min_count` and `max_count` to multiple options

An option declared with `multiple=True` collects any number of values, and click has no way to limit how many. Add two optional arguments, `min_count` and `max_count`, to `click.Option` (and therefore to `@click.option`) in the repository in `/app`.

## Behaviour

- `min_count` and `max_count` are optional integers. They are stored on the option in the attributes `min_count` and `max_count` (`None` when not given).
- They only make sense for options with `multiple=True`. Creating an option with `min_count` or `max_count` but without `multiple=True` raises `TypeError`.
- After the option's value has been processed, the number of values in the final value is checked. This includes values that come from a default.
  - If `min_count` is set and there are fewer values, fail.
  - If `max_count` is set and there are more values, fail.
- A failure is the normal `BadParameter` usage error (exit code 2), so the output contains `Invalid value for '--tag':` followed by the message, where `--tag` stands for the option's name.
  - Too few: `at least <n> value is required (got <count>).` for `n == 1`, and `at least <n> values are required (got <count>).` otherwise.
  - Too many: `at most <n> value is allowed (got <count>).` for `n == 1`, and `at most <n> values are allowed (got <count>).` otherwise.
  - Use click's `ngettext` helper so the wording is translatable.
- The checks are skipped while click is parsing with `resilient_parsing` (for example during shell completion).
- Options that do not use these arguments must behave exactly as before.

## Example

```python
@click.command()
@click.option("--tag", multiple=True, min_count=1, max_count=3)
def cli(tag):
    click.echo(repr(tag))
```

- `--tag a --tag b` prints `('a', 'b')`
- no `--tag` exits with code 2 and reports `at least 1 value is required (got 0).`
- four `--tag` options exit with code 2 and report `at most 3 values are allowed (got 4).`

Existing behaviour must not change: all current tests must keep passing.
