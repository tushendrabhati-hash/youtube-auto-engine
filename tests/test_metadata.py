import json

import pytest

import metadata


class TestFindVideo:
    def test_returns_matching_video(self, tmp_path):
        (tmp_path / "001_abc.mp4").write_text("x")
        (tmp_path / "notes.txt").write_text("x")
        assert metadata.find_video(str(tmp_path)) == "001_abc.mp4"

    def test_returns_empty_when_no_video(self, tmp_path):
        (tmp_path / "002_edit.mp4").write_text("x")
        assert metadata.find_video(str(tmp_path)) == ""


class TestDetectContext:
    def test_known_keyword(self):
        assert metadata.detect_context("001_crab_feast.mp4") == "Spicy Crab Feast"

    def test_keyword_is_case_insensitive(self):
        assert metadata.detect_context("001_PIZZA.mp4") == "Cheesy Pizza Slice"

    def test_default_context(self):
        assert metadata.detect_context("001_random.mp4") == "Ultimate Food Bite"


class TestGenerateTitle:
    def test_contains_context_and_is_bounded(self):
        title = metadata.generate_title("Spicy Crab Feast")
        assert "Spicy Crab Feast" in title
        assert len(title) <= 100

    def test_deterministic_with_patched_random(self, monkeypatch):
        monkeypatch.setattr(metadata.random, "choice", lambda seq: seq[0])
        monkeypatch.setattr(metadata.random, "sample", lambda seq, k: seq[:k])
        title = metadata.generate_title("Test Ctx")
        assert title.startswith("Wait For It")
        assert "Test Ctx" in title


class TestGenerateDescription:
    def test_includes_title_and_hashtags(self):
        desc = metadata.generate_description("My Title", ["#a", "#b"])
        assert "My Title" in desc
        assert "#a #b" in desc


class TestGenerateTags:
    def test_tag_count_and_no_hash(self):
        tags = metadata.generate_tags()
        assert 5 <= len(tags) <= 10
        assert all(not t.startswith("#") for t in tags)


class TestGenerateMetadata:
    def test_writes_metadata_file(self, tmp_path):
        (tmp_path / "001_pizza.mp4").write_text("x")
        metadata.generate_metadata(str(tmp_path))

        meta_path = tmp_path / "metadata.json"
        assert meta_path.exists()
        data = json.loads(meta_path.read_text(encoding="utf-8"))
        assert set(data) == {"title", "description", "tags"}
        assert "Cheesy Pizza Slice" in data["title"]

    def test_exits_when_no_video(self, tmp_path):
        with pytest.raises(SystemExit) as exc:
            metadata.generate_metadata(str(tmp_path))
        assert exc.value.code == 1
