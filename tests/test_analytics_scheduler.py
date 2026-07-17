import analytics_scheduler as sched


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


class TestScheduleAnalytics:
    def test_adds_job(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sched.time, "time", lambda: 1000)

        sched.schedule_analytics("chan", "vid1")

        jobs = sched.load_state()["pending_analytics"]
        assert len(jobs) == 1
        assert jobs[0]["video_id"] == "vid1"
        assert jobs[0]["check_after"] == 1000 + 3 * 60 * 60

    def test_dedupes_by_video_id(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sched.time, "time", lambda: 1000)

        sched.schedule_analytics("chan", "vid1")
        sched.schedule_analytics("chan", "vid1")

        assert len(sched.load_state()["pending_analytics"]) == 1


class TestFetchViews:
    def test_returns_view_count(self, monkeypatch):
        response = {"items": [{"statistics": {"viewCount": "77"}}]}
        monkeypatch.setattr(sched, "get_youtube", lambda ch: _FakeYouTube(response))
        monkeypatch.setattr(sched, "safe_run", lambda name, fn, *a, **k: fn())
        assert sched.fetch_views("chan", "vid") == 77

    def test_zero_without_items(self, monkeypatch):
        monkeypatch.setattr(sched, "get_youtube", lambda ch: _FakeYouTube({"items": []}))
        monkeypatch.setattr(sched, "safe_run", lambda name, fn, *a, **k: fn())
        assert sched.fetch_views("chan", "vid") == 0


class TestRunPendingChecks:
    def test_no_jobs_is_noop(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        sched.run_pending_checks()  # should not raise
        assert sched.load_state() == {}

    def test_job_not_due_stays_pending(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sched.time, "time", lambda: 100)
        sched.save_state(
            {"pending_analytics": [
                {"channel": "c", "video_id": "v", "check_after": 9999}
            ]}
        )

        sched.run_pending_checks()

        assert len(sched.load_state()["pending_analytics"]) == 1

    def test_due_job_is_processed(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sched.time, "time", lambda: 10_000)
        monkeypatch.setattr(sched.time, "strftime", lambda fmt: "15")
        monkeypatch.setattr(sched, "fetch_views", lambda ch, vid: 42)
        sched.save_state(
            {"pending_analytics": [
                {"channel": "c", "video_id": "v", "check_after": 0}
            ]}
        )

        sched.run_pending_checks()

        state = sched.load_state()
        assert state["pending_analytics"] == []
        assert state["upload_stats"]["c"]["15"] == [42]

    def test_fetch_failure_keeps_job(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sched.time, "time", lambda: 10_000)

        def boom(ch, vid):
            raise RuntimeError("api down")

        monkeypatch.setattr(sched, "fetch_views", boom)
        sched.save_state(
            {"pending_analytics": [
                {"channel": "c", "video_id": "v", "check_after": 0}
            ]}
        )

        sched.run_pending_checks()

        assert len(sched.load_state()["pending_analytics"]) == 1
