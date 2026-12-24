"""Tests for the backtest command-line interface (parse_args)."""

import pytest

import backtest


def test_no_flags_keeps_todays_settings():
    args = backtest.parse_args([])
    assert args.ticker == "SPY"
    assert args.short == 50
    assert args.long == 200
    assert args.cost == pytest.approx(0.001)
    assert args.start == "2011-01-01"
    assert args.end == "2026-01-01"
    assert args.output == "equity_curve.png"


def test_flags_override_defaults_and_are_converted_to_numbers():
    args = backtest.parse_args(
        ["--ticker", "QQQ", "--short", "20", "--long", "50", "--cost", "0.002"]
    )
    assert (args.ticker, args.short, args.long) == ("QQQ", 20, 50)
    assert args.cost == pytest.approx(0.002)


@pytest.mark.parametrize("short, long", [("200", "50"), ("50", "50")])
def test_short_window_must_be_smaller_than_long(short, long):
    with pytest.raises(SystemExit):
        backtest.parse_args(["--short", short, "--long", long])
