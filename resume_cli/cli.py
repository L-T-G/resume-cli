from pathlib import Path

import typer

from resume_cli import __version__
from resume_cli.errors import ResumeCliError
from resume_cli.pdf import extract_pdf_text


app = typer.Typer(
    help="Parse PDF resumes and evaluate candidate-job matching.",
    no_args_is_help=True,
)


def version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def callback(
    version: bool = typer.Option(
        False,
        "--version",
        help="Show resume-cli version.",
        callback=version_callback,
        is_eager=True,
    ),
) -> None:
    """Command line entrypoint."""


@app.command("parse")
def parse_command(pdf_path: Path) -> None:
    """Read a local PDF resume and print extracted text."""
    try:
        text = extract_pdf_text(pdf_path)
    except ResumeCliError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(text)


def main() -> None:
    app()
