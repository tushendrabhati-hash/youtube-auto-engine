import importlib
import json
import sys

import pytest


@pytest.fixture
def upload_module(tmp_path, monkeypatch):
    """Import Upload.py, which validates argv and the job folder at import time."""
    job = tmp_path / "job"
    job.mkdir()
    (job / "002_edit.mp4").write_text("video")

    monkeypatch.setattr(sys, "argv", ["Upload.py", str(job)])
    sys.modules.pop("Upload", None)
    module = importlib.import_module("Upload")
    module._JOB = job  # convenience handle for tests
    yield module
    sys.modules.pop("Upload", None)


class TestImportGuards:
    def test_requires_argument(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["Upload.py"])
        sys.modules.pop("Upload", None)
        with pytest.raises(Exception, match="Usage: Upload.py"):
            importlib.import_module("Upload")
        sys.modules.pop("Upload", None)

    def test_requires_edited_video(self, tmp_path, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["Upload.py", str(tmp_path)])
        sys.modules.pop("Upload", None)
        with pytest.raises(FileNotFoundError):
            importlib.import_module("Upload")
        sys.modules.pop("Upload", None)


class TestMetadata:
    def test_fallback_metadata_shape(self, upload_module):
        meta = upload_module.fallback_metadata()
        assert set(meta) == {"title", "description", "tags"}
        assert isinstance(meta["tags"], list)

    def test_load_metadata_missing_uses_fallback(self, upload_module):
        # No metadata.json in the job folder -> fallback.
        assert upload_module.load_metadata() == upload_module.fallback_metadata()

    def test_load_metadata_reads_file(self, upload_module):
        data = {"title": "T", "description": "D", "tags": ["a"]}
        (upload_module._JOB / "metadata.json").write_text(json.dumps(data))
        assert upload_module.load_metadata() == data

    def test_load_metadata_corrupted_uses_fallback(self, upload_module):
        (upload_module._JOB / "metadata.json").write_text("broken json")
        assert upload_module.load_metadata() == upload_module.fallback_metadata()
