"""CoTypes/CoIO/CoIOIngestPhase/default.py -- Tests for the Ingest phase"""

import os
import tempfile

from returns.result import Failure, Success

from Types.Hom.Ingest.default import IngestHom
from Types.IO.IOIngestPhase.default import run_ingest
from Types.Product.Discovery.Output.default import DiscoveryOutput


def test_ingest_valid():
    """Ingest succeeds with valid CSV and discovery output."""
    discovery = DiscoveryOutput(
        q_discovery_asset_names=["asset_01_return", "asset_02_return"],
        q_discovery_row_count=5,
        q_discovery_date_start="2024-01-01",
        q_discovery_date_end="2024-01-05",
        q_discovery_column_count=3,
    )
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("date,asset_01_return,asset_02_return\n")
        f.write("2024-01-01,0.01,-0.005\n")
        f.write("2024-01-02,-0.002,0.003\n")
        tmp = f.name
    try:
        result = run_ingest(IngestHom(), discovery, csv_path=tmp)
        assert isinstance(result, Success)
        output, meta = result.unwrap()
        assert output.q_ingest_record_count == 2
        assert len(output.q_ingest_asset_names) == 2
    finally:
        os.unlink(tmp)


def test_ingest_missing_column():
    """Ingest fails when expected column is missing."""
    discovery = DiscoveryOutput(
        q_discovery_asset_names=["asset_01_return", "missing_col"],
        q_discovery_row_count=1,
    )
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("date,asset_01_return\n2024-01-01,0.01\n")
        tmp = f.name
    try:
        result = run_ingest(IngestHom(), discovery, csv_path=tmp)
        assert isinstance(result, Failure)
    finally:
        os.unlink(tmp)
