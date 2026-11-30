"""End-to-end checks against real ffmpeg. Run on Windows with ffmpeg on PATH.

Skipped unless MEDIA_CONSOLE_SMOKE=1, so the normal test run stays fast and offline.
"""

import os

import pytest

from media_console import make_sample_library, tools

smoke = pytest.mark.smoke
requires_smoke = pytest.mark.skipif(
    os.environ.get("MEDIA_CONSOLE_SMOKE") != "1",
    reason="set MEDIA_CONSOLE_SMOKE=1 (Windows with ffmpeg installed) to run",
)


@smoke
@requires_smoke
def test_duplicate_scan_writes_report_and_deletes_nothing(tmp_path, monkeypatch):
    library = tmp_path / "library"
    make_sample_library.build(library)
    reports = tmp_path / "reports"
    reports.mkdir()
    monkeypatch.setitem(tools.CFG, "tv_dupes_dir", str(library))
    monkeypatch.setitem(tools.CFG, "report_dir", str(reports))
    before = sorted(p for p in library.rglob("*") if p.is_file())

    tools.scan_duplicates()

    assert list(reports.glob("duplicate_scan_*.txt"))
    assert sorted(p for p in library.rglob("*") if p.is_file()) == before


@smoke
@requires_smoke
def test_conversion_refuses_to_delete_undecodable_placeholder(tmp_path, monkeypatch):
    source = tmp_path / "disc.flac"
    source.write_bytes(b"not real audio")
    monkeypatch.setattr(tools, "DRY_RUN", False)
    monkeypatch.setattr("builtins.input", lambda *_: "DELETE")

    tools.convert_to_mp3([source], tools.FLAC_ARGS, "smoke test")

    assert source.exists(), "an undecodable source must never be deleted"
    assert not source.with_suffix(".mp3").exists()
