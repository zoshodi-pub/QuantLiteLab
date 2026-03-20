"""CoTypes/CoProduct/Discovery/default.py -- Tests for Discovery output types"""

from Types.Product.Discovery.Output.default import DiscoveryOutput
from Types.Product.Discovery.Meta.default import DiscoveryMeta


def test_discovery_output_roundtrip():
    out = DiscoveryOutput(q_discovery_asset_names=["a", "b"], q_discovery_row_count=10)
    assert DiscoveryOutput.model_validate_json(out.model_dump_json()) == out


def test_discovery_meta_roundtrip():
    meta = DiscoveryMeta(ops_discovery_timestamp="2024-01-01T00:00:00Z")
    assert DiscoveryMeta.model_validate_json(meta.model_dump_json()) == meta
