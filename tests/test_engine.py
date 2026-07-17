import subprocess

import engine


class TestRunStep:
    def test_missing_script_returns_false(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert engine.run_step("DETECT", "nope.py") is False

    def test_success_returns_true(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "step.py").write_text("print('hi')")
        monkeypatch.setattr(
            engine.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 0),
        )
        assert engine.run_step("DETECT", "step.py") is True

    def test_failure_returns_false(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "step.py").write_text("boom")

        def fail(*a, **k):
            raise subprocess.CalledProcessError(1, a)

        monkeypatch.setattr(engine.subprocess, "run", fail)
        assert engine.run_step("DETECT", "step.py") is False


class TestCleanup:
    def test_removes_output_files(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        for f in engine.OUTPUT_FILES:
            (tmp_path / f).write_text("x")

        engine.cleanup()

        for f in engine.OUTPUT_FILES:
            assert not (tmp_path / f).exists()


class TestMain:
    def test_stops_on_first_failure(self, monkeypatch):
        calls = []

        def fake_step(name, script):
            calls.append(name)
            return name != "DOWNLOAD"

        monkeypatch.setattr(engine, "run_step", fake_step)
        monkeypatch.setattr(engine.time, "sleep", lambda s: None)
        cleanup_called = []
        monkeypatch.setattr(engine, "cleanup", lambda: cleanup_called.append(True))

        engine.main()

        # Pipeline halts at DOWNLOAD, so EDIT/UPLOAD never run and no cleanup.
        assert calls == ["DETECT", "DOWNLOAD"]
        assert cleanup_called == []

    def test_full_success_runs_cleanup(self, monkeypatch):
        monkeypatch.setattr(engine, "run_step", lambda n, s: True)
        monkeypatch.setattr(engine.time, "sleep", lambda s: None)
        cleanup_called = []
        monkeypatch.setattr(engine, "cleanup", lambda: cleanup_called.append(True))

        engine.main()
        assert cleanup_called == [True]
