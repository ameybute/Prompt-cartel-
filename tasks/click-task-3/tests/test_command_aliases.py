import click
import pytest
from click.testing import CliRunner


def make_group():
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["ci", "cm"])
    def commit():
        click.echo("committed")

    @cli.command()
    def push():
        click.echo("pushed")

    return cli


def test_alias_runs_the_command():
    runner = CliRunner()
    for name in ("commit", "ci", "cm"):
        result = runner.invoke(make_group(), [name])
        assert result.exit_code == 0
        assert result.output.strip() == "committed"


def test_add_command_accepts_aliases():
    @click.group()
    def cli():
        pass

    @click.command()
    def status():
        click.echo("status")

    cli.add_command(status, aliases=["st"])
    result = CliRunner().invoke(cli, ["st"])
    assert result.exit_code == 0
    assert result.output.strip() == "status"


def test_help_shows_aliases_next_to_the_command():
    result = CliRunner().invoke(make_group(), ["--help"])
    assert result.exit_code == 0
    assert "commit (ci, cm)" in result.output
    assert "push" in result.output
    lines = [line.strip() for line in result.output.splitlines()]
    assert not any(line.startswith(("ci ", "cm ")) for line in lines)


def test_list_commands_excludes_aliases():
    cli = make_group()
    ctx = click.Context(cli)
    assert cli.list_commands(ctx) == ["commit", "push"]
    assert cli.get_command(ctx, "ci") is cli.get_command(ctx, "commit")


def test_alias_clashing_with_a_command_name_is_rejected():
    cli = make_group()

    @click.command()
    def other():
        pass

    with pytest.raises(ValueError):
        cli.add_command(other, aliases=["push"])


def test_alias_clashing_with_another_alias_is_rejected():
    cli = make_group()

    @click.command()
    def other():
        pass

    with pytest.raises(ValueError):
        cli.add_command(other, aliases=["ci"])


def test_alias_equal_to_own_name_or_repeated_is_rejected():
    @click.group()
    def cli():
        pass

    @click.command()
    def deploy():
        pass

    with pytest.raises(ValueError):
        cli.add_command(deploy, aliases=["deploy"])

    with pytest.raises(ValueError):
        cli.add_command(deploy, aliases=["d", "d"])


def test_unknown_command_still_fails():
    result = CliRunner().invoke(make_group(), ["nope"])
    assert result.exit_code == 2
    assert "No such command" in result.output
