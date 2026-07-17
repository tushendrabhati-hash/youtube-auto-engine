import json

import pytest

import smart_channel_picker as scp


class TestLoadChannels:
    def test_list_format(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["a"]))
        assert scp.load_channels() == ["a"]

    def test_dict_format(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(
            json.dumps({"channels": ["a", "b"]})
        )
        assert scp.load_channels() == ["a", "b"]

    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert scp.load_channels() == []


class TestFilterChannels:
    def test_filters_resting_and_shadowed(self, monkeypatch):
        resting = {"resting"}
        shadowed = {"shadowed"}
        monkeypatch.setattr(scp, "is_channel_resting", lambda ch: ch in resting)
        monkeypatch.setattr(scp, "check_shadow_status", lambda ch: ch in shadowed)

        healthy = scp.filter_channels(["resting", "shadowed", "good"])
        assert healthy == ["good"]


class TestGetBestChannel:
    def test_raises_without_channels(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps([]))
        with pytest.raises(Exception, match="No upload channels"):
            scp.get_best_channel()

    def test_raises_when_all_filtered(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["a"]))
        monkeypatch.setattr(scp, "is_channel_resting", lambda ch: True)
        monkeypatch.setattr(scp, "check_shadow_status", lambda ch: False)
        with pytest.raises(Exception, match="resting or shadowed"):
            scp.get_best_channel()

    def test_selects_healthy_eligible_channel(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["a", "b"]))
        monkeypatch.setattr(scp, "is_channel_resting", lambda ch: False)
        monkeypatch.setattr(scp, "check_shadow_status", lambda ch: False)
        monkeypatch.setattr(scp.time, "time", lambda: 1_000_000)
        monkeypatch.setattr(scp.random, "randint", lambda a, b: scp.MIN_UPLOAD_GAP)
        monkeypatch.setattr(scp.random, "choice", lambda seq: seq[0])

        chosen = scp.get_best_channel()
        assert chosen == "a"
        state = scp.load_state()
        assert state["channel_last_upload"]["a"] == 1_000_000
