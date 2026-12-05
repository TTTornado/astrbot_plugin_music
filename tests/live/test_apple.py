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
    pytest.mark.parametrize("music_player", ["apple"], indirect=True),
]

TITLE = "Rolling in the Deep"
ARTIST = "Adele"


async def test_search(music_player: BaseMusicPlayer) -> None:
    """Verify the source returns the expected recording.

    Args:
        music_player: Configured music adapter.
    """
    await find_song(music_player, TITLE, ARTIST)


async def test_download_audio(music_player: BaseMusicPlayer) -> None:
    """Verify that the source serves a playable preview.

    Args:
        music_player: Configured music adapter.
    """
    song = await find_song(music_player, TITLE, ARTIST)
    duration = await check_audio(music_player, song)
    assert 0 < duration <= 95, "Apple Music returned audio outside the preview range"
