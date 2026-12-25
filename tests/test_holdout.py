"""Tests for the one-time holdout script, using made-up prices."""

import numpy as np
import pandas as pd
import pytest

from experiments import holdout


@pytest.mark.parametrize(
    "candidate, control, expected",
    [(-0.10, -0.20, "confirmed"), (-0.25, -0.20, "rejected"), (-0.19, -0.20, "tie")],
)
def test_verdict(candidate, control, expected):
    assert holdout.verdict(candidate, control) == expected


def test_runs_once_on_the_holdout_dates_only(tmp_path, monkeypatch, capsys):
    dates = pd.bdate_range("2020-01-01", "2025-12-31")
    rng = np.random.default_rng(3)
    columns = {
        name: 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(dates)))
        for name in ("A", "B", "BIL")
    }
    prices = pd.DataFrame(columns, index=dates)
    monkeypatch.setattr(holdout, "load_prices", lambda end: prices)

    holdout.main(results=tmp_path)

    assert f"{(dates >= holdout.HOLDOUT_START).sum()} days, 2021-06-30" in capsys.readouterr().out
    assert (tmp_path / "holdout.csv").exists()
    with pytest.raises(SystemExit):
        holdout.main(results=tmp_path)
