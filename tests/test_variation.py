import subprocess

import variation


class TestCreateVariation:
    def test_no_input_skips(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        called = {"n": 0}
        monkeypatch.setattr(
            variation.subprocess, "run", lambda *a, **k: called.__setitem__("n", 1)
        )

        variation.create_variation("out.mp4", "1.0", "text")

        assert called["n"] == 0
        assert "No input video." in capsys.readouterr().out

    def test_runs_ffmpeg_when_input_present(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / variation.INPUT).write_text("x")
        captured = {}
        monkeypatch.setattr(
            variation.subprocess,
            "run",
            lambda cmd, **k: captured.setdefault("cmd", cmd),
        )

        variation.create_variation("final1.mp4", "0.96", "Wait")

        assert captured["cmd"][0] == "ffmpeg"
        assert "final1.mp4" in captured["cmd"]


class TestMain:
    def test_iterates_all_variations(self, monkeypatch):
        calls = []
        monkeypatch.setattr(
            variation, "create_variation", lambda *a: calls.append(a)
        )
        variation.main()
        assert len(calls) == len(variation.VARIATIONS)
