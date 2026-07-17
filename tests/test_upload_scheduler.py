import json

import pytest

import upload_scheduler as us


class TestLoadJson:
    def test_missing_returns_default(self, tmp_path):
        assert us.load_json(str(tmp_path / "nope.json"), {"d": 1}) == {"d": 1}

    def test_roundtrip(self, tmp_path):
        path = str(tmp_path / "data.json")
        us.save_json(path, {"a": 1})
        assert us.load_json(path, None) == {"a": 1}


class TestLoadChannels:
    def test_dict_format(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(
            json.dumps({"channels": ["a", "b"]})
        )
        assert us.load_channels() == ["a", "b"]

    def test_list_format(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["x", "y"]))
        assert us.load_channels() == ["x", "y"]

    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert us.load_channels() == []


class TestGetNextChannel:
    def test_raises_without_channels(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps([]))
        with pytest.raises(Exception, match="No upload channels"):
            us.get_next_channel()

    def test_selects_eligible_channel_and_records_time(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["a", "b"]))
        # No prior uploads => everything eligible (now - 0 >= gap).
        monkeypatch.setattr(us.time, "time", lambda: 1_000_000)
        monkeypatch.setattr(us.random, "randint", lambda a, b: us.MIN_GAP)
        monkeypatch.setattr(us.random, "choice", lambda seq: seq[0])

        chosen = us.get_next_channel()
        assert chosen == "a"

        state = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
        assert state["channel_last_upload"]["a"] == 1_000_000
