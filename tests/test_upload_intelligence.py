import upload_intelligence as ui


class TestLoadState:
    def test_missing_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert ui.load_state() == {}

    def test_corrupted_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "state.json").write_text("broken")
        assert ui.load_state() == {}


class TestRecordUpload:
    def test_records_explicit_score(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ui.time, "strftime", lambda fmt: "09")

        ui.record_upload("chan", score=1234)

        state = ui.load_state()
        assert state["upload_stats"]["chan"]["9"] == [1234]

    def test_caps_bucket_size(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ui.time, "strftime", lambda fmt: "09")

        for i in range(ui.MAX_SAMPLES_PER_HOUR + 5):
            ui.record_upload("chan", score=i)

        bucket = ui.load_state()["upload_stats"]["chan"]["9"]
        assert len(bucket) == ui.MAX_SAMPLES_PER_HOUR
        # Oldest entries were dropped, newest retained.
        assert bucket[-1] == ui.MAX_SAMPLES_PER_HOUR + 4

    def test_synthetic_score_used_when_none(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ui.time, "strftime", lambda fmt: "09")
        monkeypatch.setattr(ui.random, "randint", lambda a, b: 2222)

        ui.record_upload("chan")
        assert ui.load_state()["upload_stats"]["chan"]["9"] == [2222]


class TestGetBestHour:
    def test_fallback_when_no_stats(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ui.random, "choice", lambda seq: seq[0])
        assert ui.get_best_hour("chan") == 6

    def test_picks_hour_with_highest_average(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        ui.save_state(
            {"upload_stats": {"chan": {"6": [10, 10], "18": [100, 100]}}}
        )
        assert ui.get_best_hour("chan") == 18

    def test_empty_buckets_fall_back(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(ui.random, "choice", lambda seq: seq[1])
        ui.save_state({"upload_stats": {"chan": {"6": []}}})
        assert ui.get_best_hour("chan") == 18
