"""Compact desktop window for saving a single video as MP3."""

from __future__ import annotations

import os
import queue
from collections.abc import Callable
from functools import partial
from pathlib import Path
from tkinter import Label, PhotoImage, TclError, filedialog, messagebox

import customtkinter as ctk

from ..core.config import SUPPORTED_BITRATES, AppConfig, ConfigManager, ConfigurationError
from ..core.download_service import DownloadService
from ..core.validation import InputValidationError, validate_output_directory
from .theme import Theme


class ModernUI(ctk.CTk):
    """Keep all widget updates on the main thread, including completion."""

    def __init__(
        self,
        config_manager: ConfigManager | None = None,
        downloader: DownloadService | None = None,
    ) -> None:
        ctk.set_appearance_mode("Dark")
        super().__init__(fg_color=Theme.WINDOW)
        self.config_manager = config_manager or ConfigManager()
        self.config = self.config_manager.load()
        self.downloader = downloader or DownloadService()
        self._events: queue.Queue[Callable[[], None]] = queue.Queue()
        self._working = False
        self._close_after_save = False

        self.title("Music DL")
        icon = Path(__file__).resolve().parents[2] / "assets/music-dl-icon.ico"
        self.iconbitmap(str(icon))
        self.logo = PhotoImage(file=str(icon.with_suffix(".png"))).subsample(33)
        self.minsize(500, 300)
        self.resizable(True, False)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.grid_columnconfigure(0, weight=1)
        self._build_layout()
        self._refresh_settings()
        self.bind("<Return>", lambda _: self._start_download())
        self.bind("<Control-l>", lambda _: self._focus_url())
        self.after(100, self._focus_url)
        if not self.downloader.validate_environment():
            self.download_button.configure(state="disabled")
        if self.config_manager.last_warning:
            self._status("CHECK", "設定を読み込めず、初期設定を使っています。")
        else:
            self._status("READY", "YouTube の動画 URL を貼り付けてください")
        self._timer = self.after(50, self._drain)

    def _build_layout(self) -> None:
        box = ctk.CTkFrame(self, fg_color="transparent")
        box.grid(row=0, column=0, padx=24, pady=(18, 16), sticky="ew")
        box.grid_columnconfigure(0, weight=1)

        Label(box, image=self.logo, bg=Theme.WINDOW, bd=0).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(box, text="Music DL", font=Theme.TITLE, text_color=Theme.TEXT).grid(
            row=0, column=0, padx=(48, 0), sticky="w"
        )
        self.settings_button = self._button(box, "設定", self._toggle_settings)
        self.settings_button.grid(row=0, column=1, sticky="e")

        self.url_entry = ctk.CTkEntry(
            box,
            height=44,
            placeholder_text="https://www.youtube.com/watch?v=…",
            font=Theme.BODY,
            fg_color=Theme.SURFACE,
            border_width=1,
            border_color=Theme.BORDER,
            text_color=Theme.TEXT,
            corner_radius=10,
        )
        self.url_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(18, 12))
        self.paste_button = self._button(box, "貼り付け", self._paste_clipboard)
        self.paste_button.grid(row=1, column=1, sticky="ew", pady=(18, 12), ipady=5)
        self.download_button = ctk.CTkButton(
            box,
            text="MP3をダウンロード",
            command=self._start_download,
            height=48,
            font=Theme.BOLD,
            corner_radius=10,
            fg_color=Theme.PRIMARY,
            hover_color=Theme.HOVER,
            text_color="white",
            text_color_disabled=Theme.TEXT,
        )
        self.download_button.grid(row=2, column=0, columnspan=2, sticky="ew")

        self.progress = ctk.CTkProgressBar(box, height=5, progress_color=Theme.MINT)
        self.status = ctk.CTkLabel(box, font=Theme.BODY, wraplength=440, justify="left")
        self.status.grid(row=4, column=0, columnspan=2, sticky="w", pady=14)

        self.folder = self._button(box, "", self._open_folder)
        self.folder.grid(row=5, column=0, sticky="w")
        self.quality = ctk.CTkLabel(box, font=Theme.BODY, text_color=Theme.MUTED)
        self.quality.grid(row=5, column=1, sticky="e")

        self.settings = ctk.CTkFrame(box, fg_color="transparent")
        self.full_path = ctk.CTkLabel(
            self.settings, wraplength=440, justify="left", font=Theme.BODY, text_color=Theme.MUTED
        )
        self.full_path.pack(anchor="w", pady=(0, 8))
        self.directory_button = self._button(self.settings, "保存先を変更", self._change_directory)
        self.directory_button.pack(side="left")
        self.selector = ctk.CTkSegmentedButton(
            self.settings,
            values=[f"{b} kbps" for b in SUPPORTED_BITRATES],
            command=self._change_quality,
            selected_color=Theme.PRIMARY,
            height=34,
            font=Theme.BODY,
        )
        self.selector.pack(side="right")
        self.details = ctk.CTkTextbox(
            box,
            height=82,
            wrap="char",
            font=Theme.BODY,
            fg_color=Theme.SURFACE,
            text_color=Theme.MUTED,
        )

    @staticmethod
    def _button(parent: ctk.CTkFrame, text: str, command: Callable[[], None]) -> ctk.CTkButton:
        return ctk.CTkButton(
            parent,
            text=text,
            width=84,
            height=34,
            command=command,
            font=Theme.BODY,
            fg_color=Theme.SURFACE,
            hover_color=Theme.BORDER,
            text_color=Theme.TEXT,
            corner_radius=9,
        )

    def _focus_url(self) -> None:
        self.url_entry.focus_set()
        self.url_entry.select_range(0, "end")

    def _paste_clipboard(self) -> None:
        try:
            text = self.clipboard_get().strip()
        except TclError:
            text = ""
        if not text:
            self._status("CHECK", "動画の URL をコピーしてから貼り付けてください。")
            return
        self.url_entry.delete(0, "end")
        self.url_entry.insert(0, text)
        self._status("READY", "Enter キーでも保存を開始できます")

    def _toggle_settings(self) -> None:
        if self.settings.grid_info():
            self.settings.grid_forget()
            self.settings_button.configure(text="設定")
        else:
            self.settings.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(12, 0))
            self.settings_button.configure(text="閉じる")

    def _refresh_settings(self) -> None:
        path = Path(self.config.save_dir)
        self.full_path.configure(text=str(path))
        name = path.name or str(path)
        if len(name) > 14:
            name = name[:6] + "…" + name[-7:]
        self.folder.configure(text=f"  {name} を開く  ")
        self.quality.configure(text=f"{self.config.bitrate} kbps")
        self.selector.set(f"{self.config.bitrate} kbps")

    def _open_folder(self) -> None:
        folder = Path(self.config.save_dir)
        try:
            if not folder.is_dir():
                raise FileNotFoundError
            os.startfile(folder.resolve())
        except OSError:
            self._status("ERROR", "フォルダを開けません。設定から保存先を変更してください。")

    def _change_directory(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.config.save_dir, parent=self)
        if selected:
            try:
                validate_output_directory(selected)
            except InputValidationError as error:
                self._status("ERROR", str(error))
                return
            self._save(self.config.with_save_dir(selected))

    def _change_quality(self, choice: str) -> None:
        self._save(self.config.with_bitrate(choice.split()[0]))

    def _save(self, updated: AppConfig) -> None:
        try:
            self.config_manager.save(updated)
            self.config = updated
            self._status("READY", "設定を保存しました")
        except ConfigurationError:
            self._status("ERROR", "設定を保存できません。書き込み権限を確認してください。")
        self._refresh_settings()

    def _status(self, state: str, message: str) -> None:
        if not self._working and self.download_button.cget("state") == "disabled":
            state, message = "ERROR", "FFmpeg が見つかりません。PATH を確認してください。"
        colors = {"ERROR": Theme.ERROR, "DONE": Theme.MINT, "CHECK": Theme.WARNING}
        self.status.configure(text=message, text_color=colors.get(state, Theme.MUTED))
        if state != "WORKING":
            self.details.grid_forget()

    def _start_download(self) -> None:
        if self.download_button.cget("state") == "disabled":
            return
        errors: list[str] = []
        try:
            started = self.downloader.run_download(
                self.url_entry.get(),
                self.config,
                lambda value, msg: self._events.put(partial(self._progress, value, msg)),
                lambda msg, level: errors.append(msg) if level == "error" else None,
                lambda ok, msg: self._events.put(partial(self._finish, ok, msg, "\n".join(errors))),
            )
        except (InputValidationError, RuntimeError) as error:
            self._status("ERROR", str(error))
            return
        if started:
            self._busy(True)
            self._progress(0, "ダウンロードを準備しています")

    def _busy(self, busy: bool) -> None:
        self._working = busy
        for widget in (
            self.url_entry,
            self.paste_button,
            self.settings_button,
            self.selector,
            self.directory_button,
            self.download_button,
        ):
            widget.configure(state="disabled" if busy else "normal")
        self.download_button.configure(text="処理中…" if busy else "MP3をダウンロード")
        if busy:
            self.details.grid_forget()
            self.progress.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        else:
            self.progress.grid_forget()

    def _progress(self, value: float, message: str) -> None:
        self.progress.set(value)
        self._status("WORKING", message)

    def _finish(self, success: bool, message: str, detail: str) -> None:
        self._busy(False)
        if success:
            self.url_entry.delete(0, "end")
            self._focus_url()
        self._status("DONE" if success else "ERROR", message)
        if not success and detail:
            self.details.configure(state="normal")
            self.details.delete("1.0", "end")
            self.details.insert("end", detail)
            self.details.configure(state="disabled")
            self.details.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        if self._close_after_save and success:
            self.destroy()
        self._close_after_save = False

    def _drain(self) -> None:
        self._timer = self.after(50, self._drain)
        while not self._events.empty():
            self._events.get_nowait()()

    def _on_close(self) -> None:
        if not self._working:
            self.destroy()
            return
        # A modal dialog runs a nested event loop. Defer completion until it returns.
        self.after_cancel(self._timer)
        try:
            self._close_after_save = messagebox.askyesno(
                "Music DL", "保存が完了したら終了しますか?", parent=self
            )
        finally:
            self._drain()
