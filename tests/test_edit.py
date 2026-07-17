import json
import subprocess

import pytest

import edit


class TestFindInputVideo:
    def test_found(self, tmp_path):
        (tmp_path / "001_x.mp4").write_text("x")
        assert edit.find_input_video(str(tmp_path)).endswith("001_x.mp4")

    def test_not_found(self, tmp_path):
        assert edit.find_input_video(str(tmp_path)) is None


class TestLoadHookTime:
    def test_default_when_missing(self, tmp_path):
        assert edit.load_hook_time(str(tmp_path)) == 1.5

    def test_reads_value(self, tmp_path):
        (tmp_path / "hook.json").write_text(json.dumps({"hook_time": 3.2}))
        assert edit.load_hook_time(str(tmp_path)) == 3.2

    def test_default_on_corrupted(self, tmp_path):
        (tmp_path / "hook.json").write_text("broken")
        assert edit.load_hook_time(str(tmp_path)) == 1.5


class TestEditVideo:
    def test_runs_ffmpeg_with_output_path(self, tmp_path, monkeypatch):
        (tmp_path / "001_x.mp4").write_text("x")
        captured = {}

        def fake_run(cmd, **kwargs):
            captured["cmd"] = cmd
            return subprocess.CompletedProcess(cmd, 0)

        monkeypatch.setattr(edit.subprocess, "run", fake_run)

        edit.edit_video(str(tmp_path))

        assert captured["cmd"][0] == "ffmpeg"
        assert str(tmp_path / "002_edit.mp4") in captured["cmd"]

    def test_exits_without_input(self, tmp_path):
        with pytest.raises(SystemExit) as exc:
            edit.edit_video(str(tmp_path))
        assert exc.value.code == 1
