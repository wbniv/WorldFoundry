# Music for the sound-reactive demos

Visitors hear these when they press **Play with music** in the [WF 2.0 gallery](../../README.md). [pieces.json](pieces.json) lists the levels that get the music, and each piece's source, cut and SHA-256.

| File | Piece | Recording | License |
|---|---|---|---|
| `king.mp3` | Edvard Grieg, *In the Hall of the Mountain King*, the last 62 seconds | [Czech National Symphony Orchestra, Musopen collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `figaro.mp3` | Wolfgang Amadeus Mozart, *The Marriage of Figaro*, Overture, the first 90 seconds | [Same collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `goldberg.mp3` | Johann Sebastian Bach, *Goldberg Variations*, Variation 1 | [Kimiko Ishizaka, Open Goldberg Variations](https://archive.org/details/The_Open_Goldberg_Variations-11823) | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) |

Run `python3 docs/release-2/play/music/build.py` to rebuild the files from their sources. Add `--pin` after changing a source.
