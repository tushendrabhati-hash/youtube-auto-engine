import json
import subprocess

import pytest

import hook_detector


class TestFindInputVideo:
    def test_finds_001_video(self, tmp_path):
        (tmp_path / "001_a.mp4").write_text("x")
        assert hook_detector.find_input_video(str(tmp_path)).endswith("001_a.mp4")

    def test_returns_none_when_absent(self, tmp_path):
        (tmp_path / "002_edit.mp4").write_text("x")
        assert hook_detector.find_input_video(str(tmp_path)) is None


class TestDetectHook:
    def test_writes_hook_json(self, tmp_path, monkeypatch):
        (tmp_path / "001_a.mp4").write_text("x")
        monkeypatch.setattr(
            hook_detector.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 0, stderr=""),
        )

        hook_detector.detect_hook(str(tmp_path))

        data = json.loads((tmp_path / "hook.json").read_text(encoding="utf-8"))
        assert data == {"hook_time": 1.5}

    def test_exits_when_no_video(self, tmp_path):
        with pytest.raises(SystemExit) as exc:
            hook_detector.detect_hook(str(tmp_path))
        assert exc.value.code == 1
