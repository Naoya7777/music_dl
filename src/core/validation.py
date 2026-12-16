"""Validation helpers for untrusted user input."""

from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


class InputValidationError(ValueError):
    """Raised when user input cannot be accepted safely."""


def validate_youtube_url(value: str) -> str:
    """Validate and normalize a single-video YouTube URL.

    Args:
        value: User-provided URL.

    Returns:
        The stripped URL.

    Raises:
        InputValidationError: If the URL is unsupported or references a playlist.
    """

    url = value.strip()
    if not url:
        raise InputValidationError("YouTube の URL を入力してください。")

    invalid = "YouTube の動画を1本開き、その URL を貼り付けてください。"
    try:
        parsed = urlsplit(url)
    except ValueError as error:
        raise InputValidationError(invalid) from error
    host = parsed.netloc.lower().removesuffix(".")
    if (
        parsed.scheme not in {"http", "https"}
        or not re.fullmatch(r"(?:[a-z0-9-]+\.)*(?:youtube\.com|youtu\.be)", host)
        or re.search(r"\s", url)
    ):
        raise InputValidationError(invalid)

    query = parse_qs(parsed.query, keep_blank_values=True)
    if "list" in query:
        raise InputValidationError("プレイリストではなく単一動画の URL を入力してください。")

    path = parsed.path.removesuffix("/")
    if host.endswith("youtu.be"):
        video_id = path.removeprefix("/")
    elif path == "/watch":
        ids = query.get("v", [])
        video_id = ids[0] if len(ids) == 1 else ""
    else:
        prefix, _, video_id = path.rpartition("/")
        if prefix not in {"/shorts", "/live", "/embed", "/v"} or video_id in {
            "live_stream",
            "videoseries",
        }:
            raise InputValidationError(invalid)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):
        raise InputValidationError(invalid)
    return url


def validate_output_directory(value: str) -> Path:
    """Validate that an output directory exists and is writable."""

    if not value.strip():
        raise InputValidationError("保存先フォルダを入力してください。")

    directory = Path(value).expanduser()
    if not directory.exists():
        raise InputValidationError("保存先フォルダが存在しません。")
    if not directory.is_dir():
        raise InputValidationError("保存先にはフォルダを指定してください。")
    if not os.access(directory, os.W_OK):
        raise InputValidationError("保存先フォルダへの書き込み権限がありません。")
    return directory.resolve()
