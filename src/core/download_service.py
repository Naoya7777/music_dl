"""Threaded audio download service backed by yt-dlp."""

from __future__ import annotations

import os
import re
import shutil
import stat
import threading
from collections.abc import Callable, Mapping
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Final

import yt_dlp

from .config import AppConfig
from .validation import validate_output_directory, validate_youtube_url

ProgressCallback = Callable[[float, str], None]
LogCallback = Callable[[str, str], None]
FinishCallback = Callable[[bool, str], None]

_URL_PATTERN: Final[re.Pattern[str]] = re.compile(r"https?://\S+", re.IGNORECASE)
_STORAGE_ERROR: Final = "保存先の空き容量と書き込み権限を確認してください。"


def _create_downloader(options: Any) -> Any:
    """Create the external downloader behind a testable, typed boundary."""

    return yt_dlp.YoutubeDL(options)


class DownloadService:
    """Run one audio download at a time without blocking the caller."""

    def __init__(
        self,
        *,
        ydl_factory: Callable[[dict[str, Any]], Any] = _create_downloader,
        executable_finder: Callable[[str], str | None] = shutil.which,
    ) -> None:
        self._ydl_factory = ydl_factory
        self._executable_finder = executable_finder
        self._state_lock = threading.Lock()
        self._is_running = False
        self._worker_thread: threading.Thread | None = None

    @property
    def is_running(self) -> bool:
        """Return whether a download owns the service execution slot."""

        with self._state_lock:
            return self._is_running

    def validate_environment(self) -> bool:
        """Return whether FFmpeg is available on PATH."""

        return self._executable_finder("ffmpeg") is not None

    def run_download(
        self,
        url: str,
        config: AppConfig,
        progress_callback: ProgressCallback,
        log_callback: LogCallback,
        finish_callback: FinishCallback,
    ) -> bool:
        """Validate and start a background audio download.

        Returns:
            ``True`` when a worker was started, or ``False`` if another worker is active.

        Raises:
            InputValidationError: If the URL or output directory is invalid.
            RuntimeError: If FFmpeg is unavailable.
        """

        normalized_url = validate_youtube_url(url)
        output_directory = validate_output_directory(config.save_dir)
        if not self.validate_environment():
            raise RuntimeError("FFmpeg が見つかりません。PATH の設定を確認してください。")

        with self._state_lock:
            if self._is_running:
                return False
            self._is_running = True

        worker = threading.Thread(
            target=self._download_worker,
            args=(
                normalized_url,
                output_directory,
                config,
                progress_callback,
                log_callback,
                finish_callback,
            ),
            name="music-dl-worker",
            daemon=True,
        )
        self._worker_thread = worker
        try:
            worker.start()
        except RuntimeError:
            with self._state_lock:
                self._is_running = False
            self._worker_thread = None
            raise
        return True

    def wait(self, timeout: float | None = None) -> bool:
        """Wait for the active worker; intended for shutdown checks and tests."""

        worker = self._worker_thread
        if worker is None:
            return True
        worker.join(timeout)
        return not worker.is_alive()

    def _download_worker(
        self,
        url: str,
        output_directory: Path,
        config: AppConfig,
        progress_callback: ProgressCallback,
        log_callback: LogCallback,
        finish_callback: FinishCallback,
    ) -> None:
        success = False
        finish_message = _STORAGE_ERROR
        try:
            # Keep intermediates off the user's files and publish on the same volume.
            with TemporaryDirectory(
                dir=output_directory, prefix=".music-dl-", ignore_cleanup_errors=True
            ) as temp:
                staging = Path(temp)
                options = self._build_options(staging, config, progress_callback)
                finish_message = (
                    "動画を取得できません。通信状況と動画の公開設定を確認してください。"
                )
                with self._ydl_factory(options) as downloader:
                    info = downloader.extract_info(url, download=True)
                finish_message = "変換後の MP3 を確認できませんでした。"
                source = self._verified_mp3(info, staging)
                finish_message = _STORAGE_ERROR
                self._publish(source, output_directory)
            success = True
            finish_message = "MP3 の保存が完了しました。"
        except Exception as error:
            detail = self._safe_error_message(error).replace(str(output_directory), "[保存先]")
            if "ffmpeg" in detail.lower() or "postprocessing" in detail.lower():
                finish_message = "MP3 に変換できません。FFmpeg を確認してください。"
            log_callback(detail, "error")
        finally:
            with self._state_lock:
                self._is_running = False
            finish_callback(success, finish_message)

    @staticmethod
    def _verified_mp3(info: Any, directory: Path) -> Path:
        match info:
            case {"requested_downloads": [{"filepath": str(filename)}]}:
                path = Path(filename)
                if path.suffix.lower() == ".mp3" and path.resolve().parent == directory:
                    metadata = path.stat(follow_symlinks=False)
                    if stat.S_ISREG(metadata.st_mode) and metadata.st_size > 0:
                        return path
        raise ValueError("変換結果が空か、想定したファイル形式と異なります。")

    @staticmethod
    def _publish(source: Path, directory: Path) -> Path:
        # A separate existence check would race another running instance.
        target = directory / source.name
        index = 1
        while True:
            try:
                if os.name == "nt":
                    source.rename(target)
                else:
                    # POSIX rename overwrites. Staging cleanup drops the original link.
                    target.hardlink_to(source)
                return target
            except FileExistsError:
                index += 1
                target = directory / f"{source.stem} ({index}){source.suffix}"

    @staticmethod
    def _build_options(
        output_directory: Path,
        config: AppConfig,
        progress_callback: ProgressCallback,
    ) -> dict[str, Any]:
        def progress_hook(data: Mapping[str, Any]) -> None:
            status = data.get("status")
            if status == "downloading":
                progress = DownloadService._calculate_progress(data)
                eta = str(data.get("_eta_str") or "計算中").strip()
                progress_callback(progress, f"ダウンロード中 · 残り {eta}")
            elif status == "finished":
                progress_callback(0.95, "MP3 に変換しています")

        return {
            "format": "bestaudio/best",
            "outtmpl": "%(title)s.%(ext)s",
            "paths": {"home": str(output_directory)},
            "noplaylist": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": config.bitrate,
                }
            ],
            "progress_hooks": [progress_hook],
            "quiet": True,
            "no_warnings": True,
            "socket_timeout": 30,
            "retries": 3,
            "fragment_retries": 3,
        }

    @staticmethod
    def _calculate_progress(data: Mapping[str, Any]) -> float:
        downloaded = data.get("downloaded_bytes")
        total = data.get("total_bytes") or data.get("total_bytes_estimate")
        if isinstance(downloaded, (int, float)) and isinstance(total, (int, float)) and total > 0:
            return max(0.0, min(float(downloaded) / float(total), 0.94))

        percent_text = str(data.get("_percent_str") or "0")
        match = re.search(r"([0-9]+(?:\.[0-9]+)?)", percent_text)
        if match:
            return max(0.0, min(float(match.group(1)) / 100.0, 0.94))
        return 0.0

    @staticmethod
    def _safe_error_message(error: Exception) -> str:
        raw = error.strerror if isinstance(error, OSError) and error.filename else str(error)
        message = _URL_PATTERN.sub("[URL]", raw or "")
        message = " ".join(message.split())
        return message[:300] or error.__class__.__name__
