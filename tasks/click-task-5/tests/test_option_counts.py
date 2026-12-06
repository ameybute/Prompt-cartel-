import click
import pytest
from click.testing import CliRunner


def make_cli(**kwargs):
    @click.command()
    @click.option("--tag", multiple=True, **kwargs)
    def cli(tag):
        click.echo(repr(tag))

    return cli


def invoke(cli, *args):
    return CliRunner().invoke(cli, list(args))


def test_values_within_the_limits_are_accepted():
    cli = make_cli(min_count=1, max_count=3)
    result = invoke(cli, "--tag", "a", "--tag", "b")
    assert result.exit_code == 0
    assert result.output.strip() == "('a', 'b')"


def test_too_many_values_fail():
    result = invoke(make_cli(max_count=2), "--tag", "a", "--tag", "b", "--tag", "c")
    assert result.exit_code == 2
    assert "Invalid value for '--tag'" in result.output
    assert "at most 2 values are allowed (got 3)." in result.output


def test_too_few_values_fail():
    result = invoke(make_cli(min_count=2), "--tag", "a")
    assert result.exit_code == 2
    assert "Invalid value for '--tag'" in result.output
    assert "at least 2 values are required (got 1)." in result.output


def test_singular_wording():
    result = invoke(make_cli(min_count=1))
    assert result.exit_code == 2
    assert "at least 1 value is required (got 0)." in result.output

    result = invoke(make_cli(max_count=1), "--tag", "a", "--tag", "b")
    assert "at most 1 value is allowed (got 2)." in result.output


def test_no_limits_means_no_checks():
    result = invoke(make_cli(), "--tag", "a", "--tag", "b", "--tag", "c", "--tag", "d")
    assert result.exit_code == 0


def test_limits_require_multiple():
    with pytest.raises(TypeError):
        click.Option(["--tag"], min_count=1)

    with pytest.raises(TypeError):
        click.Option(["--tag"], max_count=1)


def test_default_values_are_counted():
    cli = make_cli(min_count=2, default=("a", "b"))
    result = invoke(cli)
    assert result.exit_code == 0
    assert result.output.strip() == "('a', 'b')"

    cli = make_cli(max_count=1, default=("a", "b"))
    result = invoke(cli)
    assert result.exit_code == 2
    assert "at most 1 value is allowed (got 2)." in result.output


def test_attributes_are_stored():
    option = click.Option(["--tag"], multiple=True, min_count=1, max_count=4)
    assert (option.min_count, option.max_count) == (1, 4)
    option = click.Option(["--tag"], multiple=True)
    assert (option.min_count, option.max_count) == (None, None)


def test_limits_are_skipped_for_resilient_parsing():
    cli = make_cli(min_count=3, max_count=3)
    ctx = cli.make_context("cli", ["--tag", "a"], resilient_parsing=True)
    assert ctx.params["tag"] == ("a",)
