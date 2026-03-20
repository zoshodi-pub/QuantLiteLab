"""CoTypes/CoIO/CoIODiscoveryPhase/default.py -- Tests for the Discovery phase

Tests for the Discovery executor: file validation, schema sniffing, edge cases.
"""

import os
import tempfile

from returns.result import Failure, Success

from Types.Hom.Discovery.default import DiscoveryHom
from Types.IO.IODiscoveryPhase.default import run_discovery


def test_discovery_valid_csv():
    """Discovery succeeds with valid sample CSV."""
    hom = DiscoveryHom(q_discovery_csv_path="data/sample_portfolio.csv")
    result = run_discovery(hom)
    assert isinstance(result, Success)
    output, meta = result.unwrap()
    assert len(output.q_discovery_asset_names) == 20
    assert output.q_discovery_row_count == 504
    assert output.q_discovery_column_count == 21
    assert meta.ops_discovery_duration_ms >= 0


def test_discovery_file_not_found():
    """Discovery fails on missing file."""
    hom = DiscoveryHom(q_discovery_csv_path="nonexistent.csv")
    result = run_discovery(hom)
    assert isinstance(result, Failure)
    assert "not found" in result.failure()


def test_discovery_not_csv():
    """Discovery fails on non-CSV extension."""
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"data")
        tmp = f.name
    try:
        hom = DiscoveryHom(q_discovery_csv_path=tmp)
        result = run_discovery(hom)
        assert isinstance(result, Failure)
        assert ".csv" in result.failure()
    finally:
        os.unlink(tmp)


def test_discovery_missing_date_column():
    """Discovery fails when date column is absent."""
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("timestamp,asset_01_return\n2024-01-01,0.01\n")
        tmp = f.name
    try:
        hom = DiscoveryHom(q_discovery_csv_path=tmp, q_discovery_date_column="date")
        result = run_discovery(hom)
        assert isinstance(result, Failure)
        assert "date" in result.failure().lower()
    finally:
        os.unlink(tmp)


def test_discovery_empty_csv():
    """Discovery handles CSV with only headers (no data rows)."""
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("date,asset_01_return\n")
        tmp = f.name
    try:
        hom = DiscoveryHom(q_discovery_csv_path=tmp)
        result = run_discovery(hom)
        assert isinstance(result, Success)
        output, _ = result.unwrap()
        assert output.q_discovery_row_count == 0
    finally:
        os.unlink(tmp)


def test_discovery_no_asset_columns():
    """Discovery fails when only date column exists."""
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("date\n2024-01-01\n2024-01-02\n")
        tmp = f.name
    try:
        hom = DiscoveryHom(q_discovery_csv_path=tmp)
        result = run_discovery(hom)
        assert isinstance(result, Failure)
        assert (
            "asset" in result.failure().lower() or "column" in result.failure().lower()
        )
    finally:
        os.unlink(tmp)
