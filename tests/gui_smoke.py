"""Opt-in Windows GUI regression. Run explicitly with pytest tests/gui_smoke.py."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import customtkinter as ctk

from src.core.config import AppConfig, ConfigManager
from src.core.download_service import DownloadService
from src.ui.app_window import ModernUI


def test_window_save_and_retry(tmp_path: Path) -> None:
    manager = ConfigManager(tmp_path / "example.json")
    manager.save(AppConfig(str(tmp_path)))
    fake = MagicMock()
    service = DownloadService(ydl_factory=lambda _: fake, executable_finder=lambda _: "ffmpeg")
    app = ModernUI(manager, service)
    app.update()
    try:
        app.settings_button.invoke()
        app._change_quality("320 kbps")
        assert manager.load().bitrate == "320"
        app.settings_button.invoke()
        ctk.set_widget_scaling(1.25)
        app.update()
        assert not any(w.grid_info() for w in (app.settings, app.progress, app.details))

        url = "https://youtu.be/abc123_-XYZ"
        with patch.object(app, "clipboard_get", return_value=url):
            app.paste_button.invoke()
        extract = fake.__enter__.return_value.extract_info
        extract.side_effect = RuntimeError(f"network error {url}")
        app.download_button.invoke()
        app._start_download()
        assert service.wait(timeout=2)
        assert extract.call_count == 1
        with patch("tkinter.messagebox.askyesno", return_value=True):
            app._on_close()
        assert app.details.grid_info() and "[URL]" in app.details.get("1.0", "end")
        assert app.url_entry.get() == url

        app.url_entry.delete(0, "end")
        app.download_button.invoke()
        assert not app.details.grid_info()
        extract.side_effect = None
        app.url_entry.insert(0, url)
        with patch.object(service, "_verified_mp3"), patch.object(service, "_publish") as publish:
            app.download_button.invoke()
            assert service.wait(timeout=2)
            with patch("tkinter.messagebox.askyesno", return_value=False):
                app._on_close()
            publish.assert_called_once()
        assert not app.url_entry.get() and not app.progress.grid_info()
        with patch("os.startfile") as start:
            app.folder.invoke()
            start.assert_called_once_with(tmp_path.resolve())
    finally:
        ctk.set_widget_scaling(1.0)
        app.destroy()
