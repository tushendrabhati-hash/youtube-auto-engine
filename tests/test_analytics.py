import json

import analytics


class TestLoadSaveDb:
    def test_load_missing_returns_empty_list(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert analytics.load_db() == []

    def test_save_then_load_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        analytics.save_db([{"a": 1}])
        assert analytics.load_db() == [{"a": 1}]


class TestSimulateStats:
    def test_keys_and_ranges(self):
        stats = analytics.simulate_stats()
        assert set(stats) == {"views", "likes", "watch_time"}
        assert 100 <= stats["views"] <= 10000
        assert 10 <= stats["likes"] <= 1000
        assert 20 <= stats["watch_time"] <= 100


class TestScore:
    def test_weighted_sum(self):
        stats = {"views": 100, "likes": 10, "watch_time": 20}
        # 100*0.5 + 10*2 + 20*3 = 50 + 20 + 60 = 130
        assert analytics.score(stats) == 130


class TestMain:
    def test_appends_record_and_keeps_last_30(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        # Seed with 30 existing records so main must trim.
        analytics.save_db([{"stats": {}, "score": i} for i in range(30)])

        analytics.main()

        db = analytics.load_db()
        assert len(db) == 30
        # The newest record is appended last and has the required shape.
        assert set(db[-1]) == {"stats", "score"}
