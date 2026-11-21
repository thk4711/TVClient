"""Memory selection, compatibility, isolated allocator policy and cache limits."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from satip_controller.memory import effective_mode, cache_options, player_environment, playback_mode
from satip_controller.settings import validate_settings, load_settings
from satip_controller.state import atomic_json
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock
from tests.helpers import Fixture
from satip_controller.web import create_app


class MemoryTests(unittest.TestCase):
    def test_fresh_image_defaults_to_auto_without_saved_preferences(self):
        from satip_controller.settings import DEFAULT_MEMORY_MODE
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(DEFAULT_MEMORY_MODE, "auto")
            self.assertEqual(load_settings(directory)["memory_mode"], "auto")
            for reported, expected in ((927000, "low"), (3886464, "normal")):
                with patch("satip_controller.memory.Path.read_text",
                           return_value=f"MemTotal: {reported} kB"):
                    self.assertEqual(playback_mode(directory), expected)
            self.assertFalse((Path(directory) / "settings.json").exists())

    def test_auto_and_explicit_modes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "meminfo"
            for total, expected in ((880000, "low"), (1048576, "low"),
                                    (1310720, "low"), (1800000, "normal"),
                                    (3886464, "normal"), (0, "normal")):
                path.write_text(f"MemTotal: {total} kB\nMemAvailable: 1 kB\n")
                self.assertEqual(effective_mode("auto", path), expected)
                self.assertEqual(effective_mode("normal", path), "normal")
                self.assertEqual(effective_mode("low", path), "low")
            for text in ("MemTotal: broken kB", "MemTotal:", "other"):
                path.write_text(text)
                self.assertEqual(effective_mode("auto", path), "normal")
            path.unlink()
            self.assertEqual(effective_mode("auto", path), "normal")
        with self.assertRaises(ValueError):
            effective_mode("unknown")

    def test_settings_legacy_and_invalid(self):
        legacy = {"version": 1, "osd_timeout_ms": 5000}
        self.assertEqual(validate_settings(legacy)["memory_mode"], "auto")
        for value in (True, None, 1, [], {}, "LOW", "low\n"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_settings({**legacy, "memory_mode": value})
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(load_settings(directory)["memory_mode"], "auto")
            atomic_json(Path(directory) / "settings.json", {**legacy, "memory_mode": "low"})
            self.assertEqual(playback_mode(directory), "low")
            (Path(directory) / "settings.json").write_text("{broken")
            with patch("satip_controller.memory.effective_mode", return_value="low") as select:
                self.assertEqual(playback_mode(directory), "low")
                select.assert_called_once_with("auto")

    def test_cache_and_allocator_policy(self):
        self.assertEqual(cache_options("normal"), {})
        self.assertEqual(cache_options("normal", archive=True), {})
        live, archive = cache_options("low"), cache_options("low", archive=True)
        self.assertEqual(live["demuxer-max-bytes"], "16MiB")
        self.assertEqual(live["demuxer-max-back-bytes"], "0")
        self.assertEqual(live["demuxer-seekable-cache"], "no")
        self.assertEqual(archive["demuxer-max-bytes"], "64MiB")
        self.assertEqual(archive["demuxer-max-back-bytes"], "8MiB")
        self.assertEqual(archive["demuxer-seekable-cache"], "yes")
        before = dict(os.environ)
        self.assertEqual(player_environment("normal"), before)
        self.assertEqual(player_environment("low")["MALLOC_ARENA_MAX"], "2")
        self.assertEqual(player_environment("low")["MALLOC_TRIM_THRESHOLD_"], "131072")
        self.assertEqual(dict(os.environ), before)


class MemoryAPITests(Fixture, unittest.TestCase):
    def setUp(self):
        self.setup_files()
        self.client = TestClient(create_app(self.web_config, AsyncMock()))
        self.addCleanup(self.client.close)
        self.auth = ('web', 'private-web-password')

    def test_memory_setting_preserved_by_older_clients(self):
        def put(data):
            return self.client.put("/api/settings", auth=self.auth,
                                   headers={"x-satip-action": "1"}, json=data)
        self.assertEqual(put({"osd_timeout_ms": 8000, "memory_mode": "low"}).status_code, 200)
        self.assertEqual(put({"osd_timeout_ms": 9000, "osd_language": "de"}).json()["memory_mode"], "low")
        self.assertEqual(self.client.get("/api/settings", auth=self.auth).json()["memory_mode"], "low")
        for value in (True, None, 1, "bad"):
            self.assertEqual(put({"osd_timeout_ms": 9000, "memory_mode": value}).status_code, 422)
