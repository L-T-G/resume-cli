from pathlib import Path
import json
from typing import Optional

import typer
from pydantic import BaseModel
from rich.console import Console

from resume_cli import __version__
from resume_cli.errors import ResumeCliError
from resume_cli.ai import extract_resume_info, score_resume_match
from resume_cli.config import get_settings
from resume_cli.jd import read_jd_text
from resume_cli.mock import (
    mock_extract_resume_info,
    mock_score_resume_match,
    mock_token_usage,
)
from resume_cli.models import TokenUsage, build_score_result
from resume_cli.pdf import extract_pdf_text


app = typer.Typer(
    help="Parse PDF resumes and evaluate candidate-job matching.",
    no_args_is_help=True,
    add_completion=False,
)
stderr_console = Console(stderr=True)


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


@app.command("extract")
def extract_command(
    pdf_path: Path,
    mock: bool = typer.Option(
        False,
        "--mock",
        help="Use mock AI output without calling the model provider.",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Write JSON result to a file.",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Print progress and token usage to stderr.",
    ),
) -> None:
    """Extract structured resume information as JSON."""
    try:
        log_progress(verbose, "[1/5] Reading PDF...")
        resume_text = extract_pdf_text(pdf_path)
        log_progress(
            verbose,
            f"[2/5] Extracted {len(resume_text)} characters from PDF.",
        )

        if mock:
            log_progress(verbose, "[3/5] Using mock extraction.")
            result = mock_extract_resume_info(resume_text)
            usage = mock_token_usage()
        else:
            model_name = get_settings().anthropic_model
            log_progress(verbose, f"[3/5] Calling AI model: {model_name}")
            if verbose:
                with stderr_console.status("[3/5] Waiting for AI response..."):
                    ai_result = extract_resume_info(resume_text)
            else:
                ai_result = extract_resume_info(resume_text)
            result = ai_result.data
            usage = ai_result.usage

        log_progress(verbose, usage_message("[4/5]", usage))
        json_text = model_to_json(result)
        if output:
            write_output_file(output, json_text)
        typer.echo(json_text)
        log_progress(verbose, "[5/5] Done.")
    except ResumeCliError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc


@app.command("score")
def score_command(
    pdf_path: Path,
    jd_path: Path = typer.Option(
        ...,
        "--jd",
        help="Path to a UTF-8 job description text file.",
    ),
    mock: bool = typer.Option(
        False,
        "--mock",
        help="Use mock AI output without calling the model provider.",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Write JSON result to a file.",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Print progress and token usage to stderr.",
    ),
) -> None:
    """Score resume and JD match as JSON."""
    try:
        log_progress(verbose, "[1/6] Reading PDF...")
        resume_text = extract_pdf_text(pdf_path)
        log_progress(
            verbose,
            f"[2/6] Extracted {len(resume_text)} characters from PDF.",
        )

        log_progress(verbose, "[3/6] Reading JD...")
        jd_text = read_jd_text(jd_path)
        log_progress(verbose, f"[4/6] Extracted {len(jd_text)} characters from JD.")

        if mock:
            log_progress(verbose, "[5/6] Using mock scoring.")
            result = mock_score_resume_match(resume_text, jd_text)
            usage = mock_token_usage()
        else:
            model_name = get_settings().anthropic_model
            log_progress(verbose, f"[5/6] Calling AI model: {model_name}")
            if verbose:
                with stderr_console.status("[5/6] Waiting for AI response..."):
                    ai_result = score_resume_match(resume_text, jd_text)
            else:
                ai_result = score_resume_match(resume_text, jd_text)
            result = build_score_result(ai_result.data)
            usage = ai_result.usage

        log_progress(verbose, usage_message("[6/6]", usage))
        json_text = model_to_json(result)
        if output:
            write_output_file(output, json_text)
        typer.echo(json_text)
        log_progress(verbose, "Done.")
    except ResumeCliError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc


def model_to_json(model: BaseModel) -> str:
    return json.dumps(model.model_dump(), ensure_ascii=False, indent=2)


def write_output_file(output: Path, content: str) -> None:
    try:
        output.write_text(content + "\n", encoding="utf-8")
    except OSError as exc:
        raise ResumeCliError(f"Failed to write output file: {exc}") from exc


def log_progress(verbose: bool, message: str) -> None:
    if verbose:
        typer.echo(message, err=True)


def usage_message(prefix: str, usage: Optional[TokenUsage]) -> str:
    if usage is None:
        return f"{prefix} Token usage: unavailable"
    return (
        f"{prefix} Token usage: input={usage.input_tokens}, "
        f"output={usage.output_tokens}, total={usage.total_tokens}"
    )


def main() -> None:
    app()
