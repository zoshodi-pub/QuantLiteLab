"""CoTypes/CoIO/CoIOComposePhase/default.py -- Integration tests

Full pipeline integration tests via the typer CLI.
"""

from typer.testing import CliRunner

from Types.IO.IOComposePhase.default import app

runner = CliRunner()


def test_compose_default():
    """Full pipeline with default arguments."""
    result = runner.invoke(app, ["data/sample_portfolio.csv"])
    assert result.exit_code == 0
    assert "portfolio_variance" in result.stdout
    assert "sharpe_ratio" in result.stdout
    assert "max_drawdown" in result.stdout


def test_compose_custom_weights():
    """Full pipeline with custom weights."""
    weights = ",".join(["0.05"] * 20)
    result = runner.invoke(app, ["data/sample_portfolio.csv", "--weights", weights])
    assert result.exit_code == 0
    assert "sharpe_ratio" in result.stdout


def test_compose_invalid_weights_count():
    """Pipeline handles wrong number of weights gracefully."""
    result = runner.invoke(app, ["data/sample_portfolio.csv", "--weights", "0.5,0.5"])
    assert result.exit_code == 1
    assert "count" in result.output.lower() or "failed" in result.output.lower()


def test_compose_invalid_weights_format():
    """Pipeline rejects non-numeric weights."""
    result = runner.invoke(app, ["data/sample_portfolio.csv", "--weights", "abc,def"])
    assert result.exit_code == 1


def test_compose_missing_csv():
    """Pipeline fails on missing CSV."""
    result = runner.invoke(app, ["nonexistent.csv"])
    assert result.exit_code == 1
    assert "not found" in result.output.lower() or "failed" in result.output.lower()


def test_compose_compact_json():
    """Pipeline outputs compact JSON with --compact flag."""
    result = runner.invoke(app, ["data/sample_portfolio.csv", "--compact"])
    assert result.exit_code == 0
    # Compact JSON should not have indentation (no leading spaces on most lines)
    lines = result.stdout.strip().split("\n")
    assert len(lines) == 1  # Compact = single line


def test_compose_with_store(tmp_path):
    """Pipeline persists to SQLite with --store flag."""
    db = tmp_path / "test.db"
    result = runner.invoke(
        app,
        [
            "data/sample_portfolio.csv",
            "--store",
            "--db-path",
            str(db),
        ],
    )
    assert result.exit_code == 0
    assert db.exists()


def test_compose_custom_risk_free_rate():
    """Pipeline accepts custom risk-free rate."""
    result = runner.invoke(
        app,
        [
            "data/sample_portfolio.csv",
            "--risk-free-rate",
            "0.02",
        ],
    )
    assert result.exit_code == 0
    assert "sharpe_ratio" in result.stdout
