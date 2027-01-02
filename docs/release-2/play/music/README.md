# Music for the sound-reactive demos

Visitors hear these when they click a **Play with music** card in the [WF 2.0 gallery](../../README.md). **Next piece** steps through all five. [pieces.json](pieces.json) gives each level its opening piece, and lists each piece's source, cut and SHA-256.

| File | Opens | Piece | Recording | License |
|---|---|---|---|---|
| `king.mp3` | Crab Tanks | Edvard Grieg, *In the Hall of the Mountain King*, the last 62 seconds | [Czech National Symphony Orchestra, Musopen collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `figaro.mp3` | Crab Choir | Wolfgang Amadeus Mozart, *The Marriage of Figaro*, Overture, 90 seconds | [Same collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `flute.mp3` | Signal Cathedral | Wolfgang Amadeus Mozart, *The Magic Flute*, Overture, 90 seconds | [Same collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `vltava.mp3` | Spectrum garden | Bedřich Smetana, *Vltava* (The Moldau), 90 seconds from 1:08 | [Same collection](https://archive.org/details/MusopenCollectionAsFlac) | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) |
| `goldberg.mp3` | | Johann Sebastian Bach, *Goldberg Variations*, Variation 1 | [Kimiko Ishizaka, Open Goldberg Variations](https://archive.org/details/The_Open_Goldberg_Variations-11823) | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) |

Run `python3 docs/release-2/play/music/build.py` to rebuild the files from their sources. Add `--pin` after changing a source.

Take Musopen’s recordings from the Internet Archive, not from musopen.org, whose website terms forbid reuse. [Why](../../../plans/2027-01-02-gallery-music.md#the-music)
