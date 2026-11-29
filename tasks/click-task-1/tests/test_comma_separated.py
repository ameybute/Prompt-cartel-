import click
import pytest
from click.testing import CliRunner


def make_cli(**kwargs):
    @click.command()
    @click.option("--items", type=click.CommaSeparated(**kwargs))
    def cli(items):
        click.echo(repr(items))

    return cli


def invoke(cli, *args):
    return CliRunner().invoke(cli, list(args))


def test_splits_on_commas():
    result = invoke(make_cli(), "--items", "a,b,c")
    assert result.exit_code == 0
    assert result.output.strip() == "['a', 'b', 'c']"


def test_strips_whitespace_and_drops_empty_items():
    result = invoke(make_cli(), "--items", " a , b ,, c ,")
    assert result.exit_code == 0
    assert result.output.strip() == "['a', 'b', 'c']"


def test_item_type_converts_each_item():
    result = invoke(make_cli(item_type=int), "--items", "1, 2,3")
    assert result.exit_code == 0
    assert result.output.strip() == "[1, 2, 3]"


def test_invalid_item_fails_with_usage_error():
    result = invoke(make_cli(item_type=int), "--items", "1,x,3")
    assert result.exit_code == 2
    assert "'x' is not a valid integer" in result.output


def test_custom_separator():
    result = invoke(make_cli(separator=";"), "--items", "a;b,c")
    assert result.exit_code == 0
    assert result.output.strip() == "['a', 'b,c']"


def test_empty_string_gives_empty_list():
    result = invoke(make_cli(), "--items", "")
    assert result.exit_code == 0
    assert result.output.strip() == "[]"


def test_list_default_is_converted():
    @click.command()
    @click.option("--items", type=click.CommaSeparated(item_type=int), default=["4", "5"])
    def cli(items):
        click.echo(repr(items))

    result = invoke(cli)
    assert result.exit_code == 0
    assert result.output.strip() == "[4, 5]"


def test_empty_separator_is_rejected():
    with pytest.raises(ValueError):
        click.CommaSeparated(separator="")


def test_exported_from_package():
    assert "CommaSeparated" in dir(click)
