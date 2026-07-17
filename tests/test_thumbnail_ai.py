import numpy as np
import pytest

import thumbnail_ai


class TestCalculateScore:
    def test_flat_in_range_frame_has_no_penalty(self):
        # Flat frame => zero sharpness and contrast; brightness 120 is in range.
        frame = np.full((50, 50, 3), 120, dtype=np.uint8)
        # score = (0 + 120*0.2 + 0) * (1 - 0) = 24.0
        assert thumbnail_ai.calculate_score(frame) == pytest.approx(24.0)

    def test_too_bright_frame_is_penalized(self):
        frame = np.full((50, 50, 3), 255, dtype=np.uint8)
        # score = (255*0.2) * (1 - 0.5) = 25.5
        assert thumbnail_ai.calculate_score(frame) == pytest.approx(25.5)

    def test_too_dark_frame_is_penalized(self):
        frame = np.full((50, 50, 3), 30, dtype=np.uint8)
        # score = (30*0.2) * (1 - 0.5) = 3.0
        assert thumbnail_ai.calculate_score(frame) == pytest.approx(3.0)


class TestCropVertical:
    def test_crops_wide_frame(self):
        frame = np.zeros((100, 400, 3), dtype=np.uint8)
        cropped = thumbnail_ai.crop_vertical(frame)
        # target width = int(100 * 9/16) = 56
        assert cropped.shape[1] == int(100 * 9 / 16)
        assert cropped.shape[0] == 100

    def test_leaves_narrow_frame(self):
        frame = np.zeros((100, 40, 3), dtype=np.uint8)
        cropped = thumbnail_ai.crop_vertical(frame)
        assert cropped.shape == frame.shape


class TestFindEditVideo:
    def test_found(self, tmp_path):
        (tmp_path / "002_edit.mp4").write_text("x")
        assert thumbnail_ai.find_edit_video(str(tmp_path)).endswith("002_edit.mp4")

    def test_missing(self, tmp_path):
        assert thumbnail_ai.find_edit_video(str(tmp_path)) is None
