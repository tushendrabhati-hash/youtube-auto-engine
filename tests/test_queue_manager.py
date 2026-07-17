import json
import os
import subprocess

import queue_manager as qm


class TestCreateJobFolder:
    def test_creates_folder_and_job_id(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        folder, job_id = qm.create_job_folder(1, "vid1")
        assert os.path.isdir(folder)
        assert job_id == "001_vid1"
        assert folder.startswith(os.path.join("jobs", ""))


class TestState:
    def test_load_missing_has_processed(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert qm.load_state() == {"processed": []}

    def test_load_adds_processed_key(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "state.json").write_text(json.dumps({"other": 1}))
        state = qm.load_state()
        assert state["processed"] == []
        assert state["other"] == 1

    def test_save_roundtrip(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        qm.save_state({"processed": ["a"]})
        assert qm.load_state()["processed"] == ["a"]


class TestGetUrls:
    def test_missing_file_returns_empty(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert qm.get_urls() == []

    def test_parses_new_video_lines(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "videos.txt").write_text(
            "NEW_VIDEO::abc\nignore me\nNEW_VIDEO::def\n"
        )
        urls = qm.get_urls()
        assert urls == [
            ("https://www.youtube.com/watch?v=abc", "abc"),
            ("https://www.youtube.com/watch?v=def", "def"),
        ]


class TestDownloadOne:
    def test_success_returns_vid(self, monkeypatch):
        monkeypatch.setattr(
            qm.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="", stderr=""),
        )
        assert qm.download_one(("url", "vid", "folder")) == "vid"

    def test_failure_returns_none(self, monkeypatch):
        monkeypatch.setattr(
            qm.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 1, stdout="", stderr="err"),
        )
        assert qm.download_one(("url", "vid", "folder")) is None
