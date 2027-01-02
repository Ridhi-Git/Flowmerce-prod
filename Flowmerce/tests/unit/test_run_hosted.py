"""scripts/run_hosted.py: a real Shopify key is never used with a made-up store address.
This public repository ships with made-up ones. Nothing is started; only the settings check runs."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_hosted.py"
spec = importlib.util.spec_from_file_location("run_hosted", SCRIPT)
assert spec and spec.loader
run_hosted = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_hosted)

STORES = ("RIDHI", "CPC")
# Read from the list of settings, not from the script: a login added there must be guarded too.
LOGINS = re.findall(
    r"^((?:FLOWMERCE_)?(RIDHI|RBP|CPC)_(?:SHOPIFY_)?(?:ADMIN_TOKEN|CLIENT_ID|CLIENT_SECRET))=",
    (ROOT / ".env.example").read_text(encoding="utf-8"),
    re.MULTILINE,
)


@pytest.fixture(autouse=True)
def no_store_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, _ in LOGINS:
        monkeypatch.delenv(name, raising=False)
    for store in STORES:
        monkeypatch.delenv(f"{store}_SHOPIFY_SHOP", raising=False)
    monkeypatch.delenv("AMAZON_MCF_SHEET_ID", raising=False)


def test_both_logins_of_both_stores_are_in_the_list_of_settings() -> None:
    assert len(LOGINS) == 10


@pytest.mark.parametrize(("login", "brand"), LOGINS)
@pytest.mark.parametrize("address", [None, "", "  "])
def test_a_store_key_without_the_store_address_stops_the_start(
    login: str,
    brand: str,
    address: str | None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    store = "RIDHI" if brand == "RBP" else brand
    monkeypatch.setenv(login, "made-up-key")
    if address is not None:
        monkeypatch.setenv(f"{store}_SHOPIFY_SHOP", address)
    with pytest.raises(SystemExit) as stop:
        run_hosted.check_store_addresses()
    assert stop.value.code == 1
    printed = capsys.readouterr().out
    assert f"{store}_SHOPIFY_SHOP is not" in printed
    assert "made-up-key" not in printed, "a key is never printed"


def test_one_store_s_address_does_not_cover_the_other(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RIDHI_SHOPIFY_SHOP", "ridhi-test.myshopify.com")
    monkeypatch.setenv("CPC_SHOPIFY_ADMIN_TOKEN", "made-up-key")
    with pytest.raises(SystemExit):
        run_hosted.check_store_addresses()


def test_a_key_with_its_address_or_no_store_may_start(monkeypatch: pytest.MonkeyPatch) -> None:
    run_hosted.check_store_addresses()
    for store in STORES:
        monkeypatch.setenv(f"{store}_SHOPIFY_ADMIN_TOKEN", "made-up-key")
        monkeypatch.setenv(f"{store}_SHOPIFY_SHOP", f"{store.lower()}-test.myshopify.com")
    run_hosted.check_store_addresses()


def test_a_missing_amazon_sheet_is_said_but_does_not_stop_the_start(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    run_hosted.check_store_addresses()
    assert "AMAZON_MCF_SHEET_ID is not set" in capsys.readouterr().out
    monkeypatch.setenv("AMAZON_MCF_SHEET_ID", "test-sheet")
    run_hosted.check_store_addresses()
    assert "AMAZON_MCF_SHEET_ID" not in capsys.readouterr().out
