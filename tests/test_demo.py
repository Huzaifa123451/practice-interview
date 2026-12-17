"""Smoke test so the demo workflow stays executable."""

import demo


def test_demo_main_runs(capsys):
    demo.main()
    captured = capsys.readouterr()
    assert "Successful purchase with change" in captured.out
    assert "Balance should be $1.30" in captured.out
    assert "out of stock" in captured.out.lower()
