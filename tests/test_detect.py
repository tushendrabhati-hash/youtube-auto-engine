import json
import subprocess

import detect


RSS_SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015"
      xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <yt:videoId>VID1</yt:videoId>
    <link rel="alternate" href="https://www.youtube.com/shorts/VID1"/>
  </entry>
  <entry>
    <yt:videoId>VID2</yt:videoId>
    <link rel="alternate" href="https://www.youtube.com/watch?v=VID2"/>
  </entry>
</feed>
"""


class TestLoadChannels:
    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert detect.load_channels() == []

    def test_reads_channels(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "source_channels.json").write_text(
            json.dumps({"channels": ["c1", "c2"]})
        )
        assert detect.load_channels() == ["c1", "c2"]


class TestExistingIds:
    def test_empty_when_missing(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert detect.existing_ids() == set()

    def test_parses_ids(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "videos.txt").write_text("NEW_VIDEO::a\njunk\nNEW_VIDEO::b\n")
        assert detect.existing_ids() == {"a", "b"}


class TestIsShort:
    def test_true_for_short_duration(self, monkeypatch):
        monkeypatch.setattr(
            detect.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(
                a, 0, stdout=json.dumps({"duration": 30})
            ),
        )
        assert detect.is_short("vid") is True

    def test_false_for_long_duration(self, monkeypatch):
        monkeypatch.setattr(
            detect.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(
                a, 0, stdout=json.dumps({"duration": 120})
            ),
        )
        assert detect.is_short("vid") is False

    def test_false_on_nonzero_return(self, monkeypatch):
        monkeypatch.setattr(
            detect.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 1, stdout=""),
        )
        assert detect.is_short("vid") is False

    def test_false_on_exception(self, monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("x")

        monkeypatch.setattr(detect.subprocess, "run", boom)
        assert detect.is_short("vid") is False


class TestFetchChannel:
    def test_parses_rss(self, monkeypatch):
        class FakeResp:
            status_code = 200
            text = RSS_SAMPLE

        monkeypatch.setattr(detect.requests, "get", lambda *a, **k: FakeResp())
        videos = detect.fetch_channel("chan")
        assert videos == [
            {"id": "VID1", "link": "https://www.youtube.com/shorts/VID1"},
            {"id": "VID2", "link": "https://www.youtube.com/watch?v=VID2"},
        ]

    def test_non_200_returns_empty(self, monkeypatch):
        class FakeResp:
            status_code = 404
            text = ""

        monkeypatch.setattr(detect.requests, "get", lambda *a, **k: FakeResp())
        assert detect.fetch_channel("chan") == []


class TestDetect:
    def test_writes_new_shorts(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "source_channels.json").write_text(
            json.dumps({"channels": ["c1"]})
        )
        monkeypatch.setattr(
            detect,
            "fetch_channel",
            lambda ch: [
                {"id": "VID1", "link": "https://www.youtube.com/shorts/VID1"},
                {"id": "VID2", "link": "https://www.youtube.com/watch?v=VID2"},
            ],
        )
        # VID2 is not a short.
        monkeypatch.setattr(detect, "is_short", lambda vid: False)

        detect.detect()

        content = (tmp_path / "videos.txt").read_text(encoding="utf-8")
        assert "NEW_VIDEO::VID1" in content
        assert "NEW_VIDEO::VID2" not in content

    def test_skips_already_seen(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "source_channels.json").write_text(
            json.dumps({"channels": ["c1"]})
        )
        (tmp_path / "videos.txt").write_text("NEW_VIDEO::VID1\n")
        monkeypatch.setattr(
            detect,
            "fetch_channel",
            lambda ch: [
                {"id": "VID1", "link": "https://www.youtube.com/shorts/VID1"}
            ],
        )
        monkeypatch.setattr(detect, "is_short", lambda vid: True)

        detect.detect()

        # Should not be written twice.
        content = (tmp_path / "videos.txt").read_text(encoding="utf-8")
        assert content.count("NEW_VIDEO::VID1") == 1
