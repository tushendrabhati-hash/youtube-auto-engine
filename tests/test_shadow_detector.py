import json

import shadow_detector


class TestLoadSaveState:
    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert shadow_detector.load_state() == {}

    def test_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        shadow_detector.save_state({"x": 1})
        assert shadow_detector.load_state() == {"x": 1}


class TestCheckShadowStatus:
    def _write_stats(self, tmp_path, views):
        shadow_detector.save_state(
            {"upload_stats": {"chan": {"12": views}}}
        )

    def test_not_enough_data_returns_false(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        self._write_stats(tmp_path, [100, 100, 100])
        assert shadow_detector.check_shadow_status("chan") is False

    def test_healthy_channel_returns_false(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        # recent avg roughly equal to normal avg -> not shadowed
        self._write_stats(tmp_path, [100, 100, 100, 100, 100, 100])
        assert shadow_detector.check_shadow_status("chan") is False
        state = shadow_detector.load_state()
        assert state["shadow_status"]["chan"] is False

    def test_shadow_drop_triggers_cooldown(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        # normal views high, last 3 views very low -> shadow detected
        self._write_stats(tmp_path, [100, 100, 100, 1, 1, 1])

        cooled = []
        monkeypatch.setattr(shadow_detector, "start_cooldown", cooled.append)

        assert shadow_detector.check_shadow_status("chan") is True
        assert cooled == ["chan"]

        state = shadow_detector.load_state()
        assert state["shadow_status"]["chan"] is True
