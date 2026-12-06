import click
from click.testing import CliRunner


def make_cli():
    @click.command()
    @click.option("--json", "as_json", is_flag=True, conflicts_with=["as_yaml"])
    @click.option("--yaml", "as_yaml", is_flag=True)
    @click.option("--name", default="x", envvar="APP_NAME")
    def cli(as_json, as_yaml, name):
        click.echo(f"json={as_json} yaml={as_yaml}")

    return cli


def invoke(*args, **kwargs):
    return CliRunner().invoke(make_cli(), list(args), **kwargs)


def test_conflicting_options_fail_in_either_order():
    for args in (("--json", "--yaml"), ("--yaml", "--json")):
        result = invoke(*args)
        assert result.exit_code == 2
        assert "Option '--json' cannot be used together with '--yaml'." in result.output


def test_each_option_alone_is_fine():
    result = invoke("--json")
    assert result.exit_code == 0
    assert result.output.strip() == "json=True yaml=False"

    result = invoke("--yaml")
    assert result.exit_code == 0
    assert result.output.strip() == "json=False yaml=True"


def test_neither_option_is_fine():
    result = invoke()
    assert result.exit_code == 0
    assert result.output.strip() == "json=False yaml=False"


def test_values_from_environment_do_not_conflict():
    @click.command()
    @click.option("--fast", is_flag=True, conflicts_with=["slow"])
    @click.option("--slow", is_flag=True, envvar="APP_SLOW")
    def cli(fast, slow):
        click.echo(f"fast={fast} slow={slow}")

    result = CliRunner().invoke(cli, ["--fast"], env={"APP_SLOW": "1"})
    assert result.exit_code == 0
    assert result.output.strip() == "fast=True slow=True"


def test_defaults_do_not_conflict():
    @click.command()
    @click.option("--a", conflicts_with=["b"])
    @click.option("--b", default="preset")
    def cli(a, b):
        click.echo(f"{a} {b}")

    result = CliRunner().invoke(cli, ["--a", "1"])
    assert result.exit_code == 0
    assert result.output.strip() == "1 preset"


def test_multiple_conflicts_are_all_checked():
    @click.command()
    @click.option("--a", conflicts_with=["b", "c"])
    @click.option("--b")
    @click.option("--c")
    def cli(a, b, c):
        click.echo("ok")

    runner = CliRunner()
    assert runner.invoke(cli, ["--a", "1", "--b", "2"]).exit_code == 2
    assert runner.invoke(cli, ["--a", "1", "--c", "3"]).exit_code == 2
    assert runner.invoke(cli, ["--b", "2", "--c", "3"]).exit_code == 0


def test_attribute_is_stored_as_tuple():
    option = click.Option(["--a"], conflicts_with=["b"])
    assert option.conflicts_with == ("b",)
    assert click.Option(["--a"]).conflicts_with == ()


def test_unknown_names_are_ignored():
    @click.command()
    @click.option("--a", conflicts_with=["does_not_exist"])
    def cli(a):
        click.echo("ok")

    result = CliRunner().invoke(cli, ["--a", "1"])
    assert result.exit_code == 0
    assert result.output.strip() == "ok"


def test_check_is_skipped_for_resilient_parsing():
    cli = make_cli()
    ctx = cli.make_context("cli", ["--json", "--yaml"], resilient_parsing=True)
    assert ctx.params["as_json"] is True
    assert ctx.params["as_yaml"] is True
