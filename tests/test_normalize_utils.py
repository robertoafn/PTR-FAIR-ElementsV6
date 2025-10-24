import pandas as pd

from src.normalize_pubchem_ptable import _clean_symbol, _clean_hex, _clean_state


def test_clean_symbol_valid_and_invalid():
    assert _clean_symbol("Fe") == "Fe"
    assert _clean_symbol(" fe ") == "Fe"
    assert pd.isna(_clean_symbol("fE3"))
    assert pd.isna(_clean_symbol(None))


def test_clean_hex_variants():
    assert _clean_hex("#ff00aa") == "FF00AA"
    assert _clean_hex("ABCDEF") == "ABCDEF"
    # not 6 hex digits after stripping 0x -> invalid
    assert pd.isna(_clean_hex("0x1b2"))
    assert pd.isna(_clean_hex(None))


def test_clean_state_mapping():
    assert _clean_state("solid") == "Solid"
    assert _clean_state("Gas ") == "Gas"
    assert pd.isna(_clean_state("plasma"))
