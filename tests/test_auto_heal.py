import json

import auto_heal


class TestLoadState:
    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert auto_heal.load_state() == {}

    def test_corrupted_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "state.json").write_text("{not json")
        assert auto_heal.load_state() == {}

    def test_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        auto_heal.save_state({"cooldowns": {"a": {"end": 1}}})
        assert auto_heal.load_state() == {"cooldowns": {"a": {"end": 1}}}


class TestStartCooldown:
    def test_records_cooldown_window(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(auto_heal.time, "time", lambda: 1000)

        auto_heal.start_cooldown("chan")

        state = auto_heal.load_state()
        entry = state["cooldowns"]["chan"]
        assert entry["start"] == 1000
        assert entry["end"] == 1000 + auto_heal.COOLDOWN_HOURS * 3600


class TestIsChannelResting:
    def test_no_entry_returns_false(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert auto_heal.is_channel_resting("chan") is False

    def test_active_cooldown_returns_true(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(auto_heal.time, "time", lambda: 1000)
        auto_heal.start_cooldown("chan")
        # Still well within the cooldown window.
        assert auto_heal.is_channel_resting("chan") is True

    def test_finished_cooldown_is_cleared(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        auto_heal.save_state(
            {"cooldowns": {"chan": {"start": 0, "end": 500}}}
        )
        monkeypatch.setattr(auto_heal.time, "time", lambda: 1000)

        assert auto_heal.is_channel_resting("chan") is False
        assert "chan" not in auto_heal.load_state()["cooldowns"]

    def test_corrupted_entry_without_end_is_removed(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        auto_heal.save_state({"cooldowns": {"chan": {"start": 0}}})

        assert auto_heal.is_channel_resting("chan") is False
        assert "chan" not in auto_heal.load_state()["cooldowns"]
