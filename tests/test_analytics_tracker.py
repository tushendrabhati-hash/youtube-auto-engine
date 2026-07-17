import json

import analytics_tracker as at


class _FakeRequest:
    def __init__(self, response):
        self._response = response

    def execute(self):
        return self._response


class _FakeVideos:
    def __init__(self, response):
        self._response = response

    def list(self, **kwargs):
        return _FakeRequest(self._response)


class _FakeYouTube:
    def __init__(self, response):
        self._response = response

    def videos(self):
        return _FakeVideos(self._response)


class TestState:
    def test_load_missing(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert at.load_state() == {}

    def test_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        at.save_state({"a": 1})
        assert at.load_state() == {"a": 1}


class TestFetchViews:
    def test_returns_view_count(self, monkeypatch):
        response = {"items": [{"statistics": {"viewCount": "512"}}]}
        monkeypatch.setattr(at, "get_youtube", lambda ch: _FakeYouTube(response))
        monkeypatch.setattr(at, "safe_run", lambda name, fn, *a, **k: fn())
        assert at.fetch_views("chan", "vid") == 512

    def test_returns_zero_when_no_items(self, monkeypatch):
        monkeypatch.setattr(at, "get_youtube", lambda ch: _FakeYouTube({"items": []}))
        monkeypatch.setattr(at, "safe_run", lambda name, fn, *a, **k: fn())
        assert at.fetch_views("chan", "vid") == 0


class TestRecordPerformance:
    def test_appends_views_to_state(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(at, "fetch_views", lambda ch, vid: 99)
        monkeypatch.setattr(at.time, "strftime", lambda fmt: "07")

        at.record_performance("chan", "vid")

        assert at.load_state()["upload_stats"]["chan"]["7"] == [99]

    def test_caps_bucket(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(at, "fetch_views", lambda ch, vid: 1)
        monkeypatch.setattr(at.time, "strftime", lambda fmt: "07")

        for _ in range(at.MAX_SAMPLES_PER_HOUR + 3):
            at.record_performance("chan", "vid")

        bucket = at.load_state()["upload_stats"]["chan"]["7"]
        assert len(bucket) == at.MAX_SAMPLES_PER_HOUR
