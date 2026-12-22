"""The autoresearch replay pipeline must use the same reply-token limit as the backtest."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import atlas.cli as cli


def test_replay_pipeline_uses_the_configured_output_token_limit(tmp_path, monkeypatch):
    captured = {}

    class FakePipeline:
        def __init__(self, *args, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(cli, "Pipeline", FakePipeline)
    monkeypatch.setattr(cli, "_last_completed", lambda ckpt: date(2026, 1, 2))
    monkeypatch.setattr(cli, "read_day_history", lambda path, ckpt: {})
    monkeypatch.setattr(cli, "predlog_results", lambda path: {})
    monkeypatch.setattr(cli, "FailureLog", lambda *a, **k: object())

    rc = SimpleNamespace(path=lambda name: tmp_path / name)
    run = SimpleNamespace(
        rc=rc, specs=[], prompts={}, llm=object(), llms={}, models={}, universe=[],
        errors=None, settings=SimpleNamespace(min_valid_agents=3, max_output_tokens=2048),
        trading_days=lambda: [],
    )
    cli._make_replay(run)
    assert captured["max_tokens"] == 2048
