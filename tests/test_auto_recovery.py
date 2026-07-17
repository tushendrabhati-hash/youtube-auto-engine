import json

import pytest

import auto_recovery as ar


class TestState:
    def test_load_missing(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert ar.load_state() == {}

    def test_load_corrupted(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "state.json").write_text("broken")
        assert ar.load_state() == {}

    def test_save_is_atomic_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        ar.save_state({"a": 1})
        assert ar.load_state() == {"a": 1}
        assert not (tmp_path / "state.json.tmp").exists()


class TestSafeRun:
    def test_returns_result_and_resets_retries(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        ar.save_state({"retries": {"step": 2}})

        result = ar.safe_run("step", lambda x: x * 2, 21)
        assert result == 42
        assert ar.load_state()["retries"]["step"] == 0

    def test_passes_kwargs(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        result = ar.safe_run("step", lambda a, b=0: a + b, 1, b=5)
        assert result == 6

    def test_raises_after_max_retries(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ar.time, "sleep", lambda s: None)
        monkeypatch.setattr(ar.random, "randint", lambda a, b: 0)

        def always_fails():
            raise ValueError("nope")

        with pytest.raises(Exception, match="failed after"):
            ar.safe_run("step", always_fails)

        assert ar.load_state()["retries"]["step"] == ar.MAX_RETRIES

    def test_succeeds_after_transient_failures(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ar.time, "sleep", lambda s: None)
        monkeypatch.setattr(ar.random, "randint", lambda a, b: 0)

        state = {"n": 0}

        def flaky():
            state["n"] += 1
            if state["n"] < 3:
                raise RuntimeError("transient")
            return "ok"

        assert ar.safe_run("step", flaky) == "ok"
        assert ar.load_state()["retries"]["step"] == 0
