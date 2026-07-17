import humanizer


class TestDelays:
    def test_human_delay_sleeps_within_range(self, monkeypatch):
        recorded = {}
        monkeypatch.setattr(humanizer.random, "uniform", lambda a, b: (a + b) / 2)
        monkeypatch.setattr(humanizer.time, "sleep", lambda s: recorded.setdefault("s", s))

        humanizer.human_delay(10, 20)
        assert recorded["s"] == 15

    def test_thinking_pause_sleeps(self, monkeypatch):
        recorded = {}
        monkeypatch.setattr(humanizer.random, "uniform", lambda a, b: a)
        monkeypatch.setattr(humanizer.time, "sleep", lambda s: recorded.setdefault("s", s))

        humanizer.thinking_pause()
        assert recorded["s"] == 30

    def test_session_break_sleeps(self, monkeypatch):
        recorded = {}
        monkeypatch.setattr(humanizer.random, "uniform", lambda a, b: a)
        monkeypatch.setattr(humanizer.time, "sleep", lambda s: recorded.setdefault("s", s))

        humanizer.session_break()
        assert recorded["s"] == 5 * 60
