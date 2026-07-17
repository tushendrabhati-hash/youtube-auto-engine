import json

import channel_picker


class TestGetRandomChannel:
    def test_returns_a_channel(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "upload_channels.json").write_text(json.dumps(["a", "b", "c"]))
        monkeypatch.setattr(channel_picker.random, "choice", lambda seq: seq[1])
        assert channel_picker.get_random_channel() == "b"
