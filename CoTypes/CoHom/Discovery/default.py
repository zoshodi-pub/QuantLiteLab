"""CoTypes/CoHom/Discovery/default.py -- Observation spec for DiscoveryHom"""

from Types.Hom.Discovery.default import DiscoveryHom


def test_discovery_hom_defaults():
    """DiscoveryHom has valid defaults."""
    hom = DiscoveryHom()
    assert hom.q_discovery_csv_path == "data/sample_portfolio.csv"
    assert hom.q_discovery_delimiter == ","
    assert hom.q_discovery_date_column == "date"


def test_discovery_hom_roundtrip():
    """Serialization roundtrip."""
    hom = DiscoveryHom(q_discovery_csv_path="test.csv")
    assert DiscoveryHom.model_validate_json(hom.model_dump_json()) == hom
