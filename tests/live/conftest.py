from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
import pytest_asyncio

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from core.config import PluginConfig
    from core.platform import BaseMusicPlayer


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register the explicit opt-in for live music source requests.

    Args:
        parser: Pytest command-line parser.
    """
    parser.addoption(
        "--live-sources", action="store_true", help="Run live music source tests."
    )


@pytest_asyncio.fixture
async def music_player(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> AsyncIterator[BaseMusicPlayer]:
    """Open the selected music adapter with local settings and isolated files.

    Args:
        request: Fixture request with the adapter ID as an indirect parameter.
        monkeypatch: Temporarily redirects AstrBot runtime paths.
        tmp_path: Directory for the isolated runtime and downloads.

    Yields:
        The real adapter, with its HTTP session closed after the test.
    """
    if not request.config.getoption("--live-sources"):
        pytest.skip("Pass --live-sources to make real music source requests.")

    source = request.param
    plugin_dir = Path(__file__).resolve().parents[2]
    schema = json.loads(
        (plugin_dir / "_conf_schema.json").read_text(encoding="utf-8-sig")
    )
    fields = schema["players_template"]["templates"][source]["items"]
    settings = {
        key: field["default"] for key, field in fields.items() if "default" in field
    }
    settings["__template_key"] = source
    template = json.loads(
        (plugin_dir / "default_template.json").read_text(encoding="utf-8-sig")
    )
    settings.update(
        next((item for item in template if item["__template_key"] == source), {})
    )

    runtime_root = Path(os.environ.get("ASTRBOT_ROOT") or Path.cwd())
    config_path = runtime_root / "data" / "config" / "astrbot_plugin_music_config.json"
    saved_settings = {}
    if config_path.is_file():
        saved_config = json.loads(config_path.read_text(encoding="utf-8-sig"))
        saved_settings = next(
            (
                item
                for item in saved_config.get("players_template", [])
                if item.get("__template_key") == source
            ),
            {},
        )
    if source == "kugou_api" and not (saved_settings.get("base_url") or "").strip():
        pytest.skip("Configure the KuGou API base URL to run this test.")
    settings.update(saved_settings)

    monkeypatch.setenv("ASTRBOT_ROOT", str(tmp_path))
    from core.config import MusicPlayerConfig
    from core.platform import BaseMusicPlayer

    player_class = next(
        player
        for player in BaseMusicPlayer.get_all_subclass()
        if player.platform.name == source
    )
    with TemporaryDirectory(dir=tmp_path) as downloads:
        config = cast(
            "PluginConfig",
            SimpleNamespace(
                players=MusicPlayerConfig([settings]), temp_dir=Path(downloads)
            ),
        )
        player = player_class(config)
        try:
            yield player
        finally:
            await player.close()
