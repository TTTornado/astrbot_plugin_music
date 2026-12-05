from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from .source_checks import (
    check_audio,
    find_song,
)

if TYPE_CHECKING:
    from core.platform import BaseMusicPlayer


pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.parametrize("music_player", ["soda"], indirect=True),
]

TITLE = "晴天"
ARTIST = "周杰伦"


async def test_search(music_player: BaseMusicPlayer) -> None:
    """Verify the source returns the expected recording.

    Args:
        music_player: Configured music adapter.
    """
    await find_song(music_player, TITLE, ARTIST)


async def test_download_audio(music_player: BaseMusicPlayer) -> None:
    """Verify that the source serves readable audio.

    Args:
        music_player: Configured music adapter.
    """
    song = await find_song(music_player, TITLE, ARTIST)
    await check_audio(music_player, song)
