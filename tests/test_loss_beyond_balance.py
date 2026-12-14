"""The loss_beyond_balance flag (audit 027): a week that lost more than the account held at its start
needs money added during the week. Such weeks swing far past 100% and can hold t near zero while most
of the money is gone, so the flag tells the reader to look at the dollar PnL. Display only; the verdict
rule is unchanged. Checked on hand-built records and against the browser copy.
"""
import json
import os
import random
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import hl_wallet as hw  # noqa: E402

PF = {"allTime": {"accountValueHistory": [], "pnlHistory": []}}


def test_week_losing_more_than_the_balance_is_flagged_and_t_misses_the_loss():
    # 40 quiet weeks, then a top-up lost in full (-30x the starting balance) and a lucky +20x week
    rets = [(0.01 if i % 2 else -0.01, 1.0) for i in range(40)] + [(-30.0, 1.0), (20.0, 1.0)]
    assert "loss_beyond_balance" in hw.flags(PF, rets, 0.0)
    assert -2 < hw.score(rets)["t"] < 0  # far from "loses", though the dollars are gone


def test_losing_exactly_the_balance_is_flagged_but_less_is_not():
    base = [(0.01, 1.0)] * 10
    assert "loss_beyond_balance" in hw.flags(PF, base + [(-1.0, 1.0)], 0.0)
    assert "loss_beyond_balance" not in hw.flags(PF, base + [(-0.99, 1.0)], 0.0)


def test_large_gains_alone_are_not_flagged():
    rets = [(3.0 if i % 9 == 0 else -0.2, 1.0) for i in range(30)]
    assert "loss_beyond_balance" not in hw.flags(PF, rets, 0.0)


def test_too_short_records_carry_no_shape_flags():
    assert "loss_beyond_balance" not in hw.flags(PF, [(-5.0, 1.0)] * 7, 0.0)


JS = r"""
const HL = require(process.argv[2]);
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const pf = [['allTime', {accountValueHistory: [], pnlHistory: []}]];
process.stdout.write(JSON.stringify(cases.map(c => HL.flags(pf, c, 0))));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_copy_agrees(tmp_path):
    script = tmp_path / "run.js"
    script.write_text(JS)
    cases = [[[-1.0, 1.0]] + [[0.01, 1.0]] * 9]
    for seed in range(30):
        rng = random.Random(seed)
        n = rng.randint(5, 80)
        cases.append([[rng.gauss(0.0, 0.3) - (rng.uniform(0.5, 40) if rng.random() < 0.05 else 0), rng.choice([1.0, 1.0, 2.0])]
                      for _ in range(n)])
    res = subprocess.run(["node", str(script), os.path.abspath(os.path.join(ROOT, "docs", "assets", "hl.js"))],
                         input=json.dumps(cases), capture_output=True, text=True, check=True)
    flagged = 0
    for c, jf in zip(cases, json.loads(res.stdout)):
        assert hw.flags(PF, [tuple(x) for x in c], 0.0) == jf
        flagged += "loss_beyond_balance" in jf
    assert 2 <= flagged < len(cases)  # the cases exercise both the flag and its absence
