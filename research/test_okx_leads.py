from okx_leads import drawdown, score


def trader(daily, weekly=(0.1, -0.5)):
    cum = [0.0]
    for x in daily:
        cum.append(cum[-1] + x)
    return {"pnl365": [{"beginTs": str(i), "pnl": str(v)} for i, v in enumerate(cum)][::-1],
            "stats4": [{"investAmt": "1000"}],
            "weekly": [{"beginTs": str(i), "pnl": str(r * 100), "pnlRatio": str(r)} for i, r in enumerate(weekly)][::-1],
            "ccy": [{"ccy": "BTC", "ratio": "0.7"}, {"ccy": "XAU", "ratio": "0.3"}]}


def test_drawdown():
    assert drawdown([100, 120, 90, 130]) == 0.25
    assert drawdown([100, -50]) == 1.0


def test_score():
    s = score(trader([1.0] * 180), {"BTC": "1", "XAU": "4"}, {})
    assert (s["days"], s["pos_blocks"], s["max_dd"]) == (180, 1.0, 0.0)
    assert abs(s["monthly"] - 0.03) < 1e-9 and abs(s["weeks_dd"] - 0.5) < 1e-9
    assert s["fails"] == ["dd_12w", "recent", "noncrypto"]
    assert score(trader([0.0] * 180), {}, {}) is None
