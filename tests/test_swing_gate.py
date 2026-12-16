import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import swing_gate


def test_fetch_tv_batch_uses_local_cached_data(monkeypatch):
    monkeypatch.setattr(swing_gate, "_daily_cache_is_fresh", lambda df, cache_mtime: True)
    result = swing_gate.fetch_tv_batch(["360ONE"])
    assert "360ONE" in result
    assert result["360ONE"]["close"] > 0
    assert "EMA200" in result["360ONE"]["indicators"]


def test_daily_cache_refreshes_after_close_when_only_yesterdays_bar_is_cached(monkeypatch, tmp_path):
    import lab.bars as bars

    now = datetime(2026, 12, 9, 16, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    monkeypatch.setattr(swing_gate, "is_trading_day", lambda day: True)
    monkeypatch.setattr(swing_gate, "now_ist", lambda: now)
    cached = pd.DataFrame(index=pd.date_range("2026-11-09", periods=30, tz="Asia/Kolkata"))
    downloaded = pd.DataFrame(
        index=cached.index.append(pd.DatetimeIndex([pd.Timestamp("2026-12-09", tz="Asia/Kolkata")]))
    )
    cache_dir = tmp_path / "data" / "bars" / "1d"
    cache_dir.mkdir(parents=True)
    cache_path = cache_dir / "TEST.pkl"
    cached.to_pickle(cache_path)
    cache_mtime = datetime(2026, 12, 9, 9, 0, tzinfo=ZoneInfo("Asia/Kolkata")).timestamp()
    os.utime(cache_path, (cache_mtime, cache_mtime))
    monkeypatch.setattr(swing_gate, "REPO_ROOT", str(tmp_path))
    downloads = []

    def fake_download(symbol, timeframe):
        downloads.append((symbol, timeframe))
        return downloaded

    monkeypatch.setattr(bars, "download", fake_download)
    monkeypatch.setattr(bars, "save", lambda symbol, timeframe, df: None)

    result = swing_gate._daily_frame("TEST")

    assert downloads == [("TEST", "1d")]
    assert result.index[-1].date() == now.date()


def test_risk_gate_returns_quantity_and_verdict():
    result = swing_gate.run_risk_gate("TEST", 100.0, 97.0, 106.0, 100000.0, 1.0, "dhan")
    assert result["qty"] == 333
    assert result["verdict"] in ("PASS", "BLOCK")


def test_charges_are_nonnegative():
    result = swing_gate._charges(10, 100.0, 106.0, "buy", "dhan")
    assert result["total_charges"] > 0


def test_nifty250_uses_nifty100_and_midcap150(monkeypatch):
    csv_by_name = {
        "ind_nifty100list.csv": "Company Name,Symbol\nCompany A,AAA\nCompany B,BBB\n",
        "ind_niftymidcap150list.csv": "Company Name,Symbol\nCompany B,BBB\nCompany C,CCC\n",
    }

    def fake_get(url, timeout):
        return csv_by_name[url.rsplit("/", 1)[-1]].encode()

    monkeypatch.setattr(swing_gate, "http_get", fake_get)
    assert swing_gate.load_pool_symbols("nifty250") == ["AAA", "BBB", "CCC"]
