"""Small, explicit playback memory profiles; no boot edits or feature removal."""
import os
import logging
from pathlib import Path

from .settings import load_settings, DEFAULT_MEMORY_MODE


def effective_mode(mode, meminfo=Path("/proc/meminfo")):
    if mode not in ("auto", "normal", "low"):
        raise ValueError("Invalid memory mode")
    if mode != "auto":
        return mode
    try:
        for line in Path(meminfo).read_text().splitlines():
            fields = line.split()
            if fields and fields[0] == "MemTotal:":
                total = int(fields[1])
                return "low" if 0 < total <= 1280 * 1024 else "normal"
    except (OSError, ValueError, IndexError):
        pass
    return "normal"


def playback_mode(directory):
    try:
        mode = load_settings(directory)["memory_mode"]
    except (OSError, ValueError, TypeError):
        logging.getLogger(__name__).warning("Invalid receiver settings; using automatic memory profile")
        mode = DEFAULT_MEMORY_MODE
    return effective_mode(mode)


def cache_options(mode, *, archive=False):
    if mode != "low":
        return {}
    # Backward packet retention is useful for archive seeks, not raw live TV.
    # Exact archive seeks preload 15 seconds before the target. Keep the normal
    # forward budget: 24 MiB failed burst-seek tests on high-bitrate HD.
    return {"demuxer-max-bytes": "64MiB" if archive else "16MiB",
            "demuxer-max-back-bytes": "8MiB" if archive else "0",
            "demuxer-seekable-cache": "yes" if archive else "no"}


def player_environment(mode):
    env = dict(os.environ)
    if mode == "low":
        # glibc creates per-thread arenas and may retain a channel's high-water
        # allocation. Set these before exec, never mutate the web/helper process.
        env.update(MALLOC_ARENA_MAX="2", MALLOC_TRIM_THRESHOLD_="131072")
    return env
