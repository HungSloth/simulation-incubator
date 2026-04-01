from __future__ import annotations


def test_stability_smoke_long_run(run_long_simulation):
    result = run_long_simulation()
    report = result.stability_report
    summary = report["summary"]

    assert report["passed"] is True
    assert summary["bread_fill_rate_mean"] >= 0.88
    assert summary["work_boots_fill_rate_mean"] >= 0.55
    assert summary["flour_fill_rate_mean"] >= 0.75
    assert summary["final_active_firms"] >= 9
    assert summary["final_inactive_firms"] <= 4
    assert summary["bread_price_max"] < 120.0
    assert summary["work_boots_price_max"] < 240.0
