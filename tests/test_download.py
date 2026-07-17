import os
import subprocess

import pytest

import download


class TestExtractVideoId:
    def test_watch_url(self):
        assert download.extract_video_id(
            "https://www.youtube.com/watch?v=ABC123"
        ) == "ABC123"

    def test_watch_url_with_extra_params(self):
        assert download.extract_video_id(
            "https://www.youtube.com/watch?v=ABC123&t=42s"
        ) == "ABC123"

    def test_short_youtu_be_url(self):
        assert download.extract_video_id(
            "https://youtu.be/XYZ789?feature=share"
        ) == "XYZ789"

    def test_shorts_url(self):
        assert download.extract_video_id(
            "https://www.youtube.com/shorts/SH0RT?x=1"
        ) == "SH0RT"

    def test_unrecognized_url_falls_back(self):
        assert download.extract_video_id("not-a-real-url") == "video"

    def test_watch_takes_priority_over_shorts(self):
        # `v=` is checked first, so it wins even if `/shorts/` also present.
        url = "https://www.youtube.com/shorts/AAA?v=BBB"
        assert download.extract_video_id(url) == "BBB"


class TestDownloadVideo:
    def test_creates_job_folder_and_runs_yt_dlp(self, tmp_path, monkeypatch, capsys):
        job = tmp_path / "job"
        produced = job / "001_ABC123.mp4"

        def fake_run(cmd, **kwargs):
            # yt-dlp would have created the file; simulate that here.
            os.makedirs(job, exist_ok=True)
            produced.write_text("data")
            return subprocess.CompletedProcess(cmd, 0, stdout=str(produced), stderr="")

        monkeypatch.setattr(download.subprocess, "run", fake_run)

        download.download_video(
            "https://www.youtube.com/watch?v=ABC123", str(job)
        )

        assert job.is_dir()
        out = capsys.readouterr().out
        assert str(produced) in out

    def test_exits_when_yt_dlp_fails(self, tmp_path, monkeypatch):
        def fake_run(cmd, **kwargs):
            raise subprocess.CalledProcessError(1, cmd, stderr="boom")

        monkeypatch.setattr(download.subprocess, "run", fake_run)

        with pytest.raises(SystemExit) as exc:
            download.download_video("https://youtu.be/x", str(tmp_path / "j"))
        assert exc.value.code == 1

    def test_exits_when_output_missing(self, tmp_path, monkeypatch):
        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(
                cmd, 0, stdout="/does/not/exist.mp4", stderr=""
            )

        monkeypatch.setattr(download.subprocess, "run", fake_run)

        with pytest.raises(SystemExit) as exc:
            download.download_video("https://youtu.be/x", str(tmp_path / "j"))
        assert exc.value.code == 1
