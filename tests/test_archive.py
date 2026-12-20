"""Регресійні тести для RecentWindow після оновлення вікна."""

from __future__ import annotations

from app.archive import SAMPLE_EVERY, WINDOW_SECONDS, RecentWindow


def test_observe_after_window_rotation_does_not_raise_zero_division():
    window = RecentWindow()
    window._started -= WINDOW_SECONDS + 10

    results = [window.observe(index) for index in range(SAMPLE_EVERY * 3)]

    assert len(results) == SAMPLE_EVERY * 3
    assert window._rotated is False
