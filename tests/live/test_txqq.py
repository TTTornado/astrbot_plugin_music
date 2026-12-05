from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from .source_checks import (
    check_audio,
    check_lyrics,
    find_song,
)

if TYPE_CHECKING:
    from core.platform import BaseMusicPlayer


pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.parametrize("music_player", ["txqq"], indirect=True),
    pytest.mark.parametrize("sub_source", [None, "qq"], ids=["default", "qq"]),
]

TITLE = "老男孩 (Single Version|升调版)"
ARTIST = "筷子兄弟"
QUERY = "筷子兄弟 老男孩"


async def test_search(music_player: BaseMusicPlayer, sub_source: str | None) -> None:
    """Verify the source returns the expected recording.

    Args:
        music_player: Configured music adapter.
        sub_source: Aggregator catalog, or None to use the configured default.
    """
    await find_song(music_player, TITLE, ARTIST, keyword=QUERY, sub_source=sub_source)


async def test_download_audio(
    music_player: BaseMusicPlayer, sub_source: str | None
) -> None:
    """Verify that the source serves readable audio.

    Args:
        music_player: Configured music adapter.
        sub_source: Aggregator catalog, or None to use the configured default.
    """
    song = await find_song(
        music_player, TITLE, ARTIST, keyword=QUERY, sub_source=sub_source
    )
    await check_audio(music_player, song)


async def test_lyrics(music_player: BaseMusicPlayer, sub_source: str | None) -> None:
    """Verify that the source returns lyrics for the recording.

    Args:
        music_player: Configured music adapter.
        sub_source: Aggregator catalog, or None to use the configured default.
    """
    song = await find_song(
        music_player, TITLE, ARTIST, keyword=QUERY, sub_source=sub_source
    )
    await check_lyrics(music_player, song)
