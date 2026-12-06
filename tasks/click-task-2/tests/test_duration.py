from datetime import timedelta

import click
import pytest
from click.testing import CliRunner


def make_cli():
    @click.command()
    @click.option("--wait", type=click.Duration())
    def cli(wait):
        click.echo(repr(wait))

    return cli


def run(*args):
    return CliRunner().invoke(make_cli(), list(args))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("90s", timedelta(seconds=90)),
        ("2d", timedelta(days=2)),
        ("500ms", timedelta(milliseconds=500)),
        ("1d2h3m4s5ms", timedelta(days=1, hours=2, minutes=3, seconds=4, milliseconds=5)),
        ("30m1h", timedelta(hours=1, minutes=30)),
        ("1h 30m", timedelta(hours=1, minutes=30)),
        ("  15m  ", timedelta(minutes=15)),
        ("1H30M", timedelta(hours=1, minutes=30)),
        ("0s", timedelta(0)),
    ],
)
def test_valid_durations(text, expected):
    result = run("--wait", text)
    assert result.exit_code == 0
    assert result.output.strip() == repr(expected)


@pytest.mark.parametrize("text", ["", "abc", "1x", "h", "10", "1h1h", "-5s", "1.5h", "1h30"])
def test_invalid_durations_fail_with_usage_error(text):
    result = run("--wait", text)
    assert result.exit_code == 2
    assert f"{text!r} is not a valid duration." in result.output


def test_timedelta_default_passes_through():
    @click.command()
    @click.option("--wait", type=click.Duration(), default=timedelta(minutes=5))
    def cli(wait):
        click.echo(repr(wait))

    result = CliRunner().invoke(cli, [])
    assert result.exit_code == 0
    assert result.output.strip() == repr(timedelta(minutes=5))


def test_string_default_is_converted():
    @click.command()
    @click.option("--wait", type=click.Duration(), default="2m")
    def cli(wait):
        click.echo(repr(wait))

    result = CliRunner().invoke(cli, [])
    assert result.output.strip() == repr(timedelta(minutes=2))


def test_type_name_and_export():
    assert click.Duration().name == "duration"
    assert "Duration" in dir(click)
