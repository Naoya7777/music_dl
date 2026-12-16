"""Tests for the threaded yt-dlp adapter."""

from __future__ import annotations

import threading
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

import pytest

from src.core.config import AppConfig
from src.core.download_service import DownloadService


class FakeDownloader:
    """Small context-manager replacement for yt-dlp in unit tests."""

    def __init__(
        self,
        options: dict[str, Any],
        *,
        result: dict[str, Any] | None = None,
        error: Exception | None = None,
        blocker: threading.Event | None = None,
    ) -> None:
        self.options = options
        self.result = result if result is not None else {"title": "Test Song"}
        self.error = error
        self.blocker = blocker
        self.calls: list[tuple[str, bool]] = []

    def __enter__(self) -> FakeDownloader:
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def extract_info(self, url: str, *, download: bool) -> dict[str, Any]:
        self.calls.append((url, download))
        if self.blocker is not None:
            self.blocker.wait(timeout=2)
        if self.error is not None:
            raise self.error
        return self.result


def test_validate_environment() -> None:
    available = DownloadService(executable_finder=lambda _name: "ffmpeg.exe")
    unavailable = DownloadService(executable_finder=lambda _name: None)

    assert available.validate_environment()
    assert not unavailable.validate_environment()


def test_successful_download_builds_expected_options(tmp_path: Path) -> None:
    created: list[FakeDownloader] = []

    def factory(options: dict[str, Any]) -> FakeDownloader:
        staging = Path(options["paths"]["home"])
        assert staging.parent == tmp_path
        result = {"requested_downloads": [{"filepath": str(staging / "song.mp3")}]}
        downloader = FakeDownloader(options, result=result)
        created.append(downloader)
        return downloader

    service = DownloadService(ydl_factory=factory, executable_finder=lambda _name: "ffmpeg.exe")
    progress: list[tuple[float, str]] = []
    logs: list[tuple[str, str]] = []
    finishes: list[tuple[bool, str]] = []

    # Supply metadata for the expected output without creating any audio files.
    real_stat = Path.stat

    def fake_stat(path: Path, **kwargs: Any) -> Any:
        return real_stat(Path(__file__) if path.name == "song.mp3" else path, **kwargs)

    with patch.object(Path, "stat", fake_stat), patch.object(service, "_publish") as publish:
        started = service.run_download(
            "https://www.youtube.com/watch?v=abc123_-XYZ",
            AppConfig(save_dir=str(tmp_path), bitrate="320"),
            lambda value, message: progress.append((value, message)),
            lambda message, level: logs.append((message, level)),
            lambda success, message: finishes.append((success, message)),
        )

        assert started
        assert service.wait(timeout=2)
    assert not service.is_running
    assert finishes == [(True, "MP3 の保存が完了しました。")]
    assert created[0].calls == [("https://www.youtube.com/watch?v=abc123_-XYZ", True)]
    assert created[0].options["noplaylist"] is True
    assert created[0].options["socket_timeout"] == 30
    assert created[0].options["postprocessors"][0]["preferredquality"] == "320"
    publish.assert_called_once_with(
        Path(created[0].options["paths"]["home"]) / "song.mp3", tmp_path
    )
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "result",
    [
        {},
        {"title": "Only a title"},
        {"entries": []},
        {"requested_downloads": [{"filepath": "missing.mp3"}]},
    ],
)
def test_no_output_never_reports_success(tmp_path: Path, result: dict[str, Any]) -> None:
    service = DownloadService(
        ydl_factory=lambda options: FakeDownloader(options, result=result),
        executable_finder=lambda _: "ffmpeg.exe",
    )
    finished: list[bool] = []
    service.run_download(
        "https://youtu.be/abc123_-XYZ",
        AppConfig(save_dir=str(tmp_path)),
        lambda *_: None,
        lambda *_: None,
        lambda ok, _: finished.append(ok),
    )
    assert service.wait(timeout=2)
    assert finished == [False]
    assert not service.is_running


@pytest.mark.parametrize("name", ["missing.mp3", "empty.mp3", "audio.webm", "../outside.mp3"])
def test_rejects_unusable_output(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    info = {"requested_downloads": [{"filepath": str(path)}]}
    if name == "missing.mp3":
        with pytest.raises(FileNotFoundError):
            DownloadService._verified_mp3(info, tmp_path)
        return
    metadata = SimpleNamespace(
        st_mode=Path(__file__).stat().st_mode, st_size=0 if name == "empty.mp3" else 1
    )
    with patch.object(Path, "stat", return_value=metadata), pytest.raises(ValueError):
        DownloadService._verified_mp3(info, tmp_path)


def test_publish_preserves_existing_files(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    staging.mkdir()
    source = staging / "song.txt"
    for i, name in enumerate(["song.txt", "song (2).txt", "song (3).txt"]):
        source.write_text(str(i))
        assert DownloadService._publish(source, tmp_path) == tmp_path / name
        source.unlink(missing_ok=True)
    assert (tmp_path / "song.txt").read_text() == "0"
    assert (tmp_path / "song (2).txt").read_text() == "1"
    assert (tmp_path / "song (3).txt").read_text() == "2"


def test_progress_hook_uses_byte_counts(tmp_path: Path) -> None:
    options: dict[str, Any] = {}

    def factory(received: dict[str, Any]) -> FakeDownloader:
        options.update(received)
        return FakeDownloader(received)

    progress: list[tuple[float, str]] = []
    service = DownloadService(ydl_factory=factory, executable_finder=lambda _name: "ffmpeg.exe")
    service.run_download(
        "https://youtu.be/abc123_-XYZ",
        AppConfig(save_dir=str(tmp_path)),
        lambda value, message: progress.append((value, message)),
        lambda _message, _level: None,
        lambda _success, _message: None,
    )
    assert service.wait(timeout=2)

    hook = options["progress_hooks"][0]
    hook({"status": "downloading", "downloaded_bytes": 25, "total_bytes": 100, "_eta_str": "3s"})
    hook({"status": "finished"})

    assert progress == [(0.25, "ダウンロード中 · 残り 3s"), (0.95, "MP3 に変換しています")]


def test_failure_masks_url_and_finishes(tmp_path: Path) -> None:
    def factory(options: dict[str, Any]) -> FakeDownloader:
        return FakeDownloader(options, error=RuntimeError("failed at https://secret.example/video"))

    logs: list[tuple[str, str]] = []
    finishes: list[tuple[bool, str]] = []
    service = DownloadService(ydl_factory=factory, executable_finder=lambda _name: "ffmpeg.exe")

    service.run_download(
        "https://youtu.be/abc123_-XYZ",
        AppConfig(save_dir=str(tmp_path)),
        lambda _value, _message: None,
        lambda message, level: logs.append((message, level)),
        lambda success, message: finishes.append((success, message)),
    )

    assert service.wait(timeout=2)
    assert finishes == [
        (False, "動画を取得できません。通信状況と動画の公開設定を確認してください。")
    ]
    assert not list(tmp_path.iterdir())
    assert "https://secret.example" not in logs[-1][0]
    assert "[URL]" in logs[-1][0]


def test_rejects_second_download_while_running(tmp_path: Path) -> None:
    release = threading.Event()

    def factory(options: dict[str, Any]) -> FakeDownloader:
        return FakeDownloader(options, blocker=release)

    service = DownloadService(ydl_factory=factory, executable_finder=lambda _name: "ffmpeg.exe")
    callbacks = (lambda *_args: None, lambda *_args: None, lambda *_args: None)

    first = service.run_download(
        "https://youtu.be/first123456",
        AppConfig(save_dir=str(tmp_path)),
        *callbacks,
    )
    second = service.run_download(
        "https://youtu.be/second12345",
        AppConfig(save_dir=str(tmp_path)),
        *callbacks,
    )
    release.set()

    assert first
    assert not second
    assert service.wait(timeout=2)
