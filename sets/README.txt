DUB-1 ready-made sets

Sets for DUB-1 1.5 or later on the M-VAVE FM-1. A set is a .dub1 file of pieces to play together, each piece whole
(its sound as it was made, and its name), with the set's own Mode, Transition, the sirens' knobs and Tune. The FM-1 comes with the first two below: DUB-1
1.5.0 stores them at its first start, into the first empty set numbers (usually 1 and 2). The third, The Pieces, brings
back DUB-1's own eight pieces.

How to use one:
- Hear it first in the emulator, in the browser: https://sbegueria.github.io/fm1-dub/emu/ ("Hear a set": pick one
  of these, or choose the file).
- Send it to the FM-1 from the Sets page, https://sbegueria.github.io/fm1-dub/sets/ (Chrome or Edge, the FM-1
  connected by USB and stopped): choose the file, pick a set number, Send, and answer GLO on the FM-1. Then Load it
  into your pieces, from the page or on the FM-1 itself (GLO twice, the Set page's KNOB 4, Load). Or from a computer: python3 tools/dub1_set.py send 1 sets/winter-set.dub1
- Loading a set replaces your pieces 1 onwards (a set of five: 1 to 5); back up first (the Sets page's "Back up
  everything").

The sets:

winter-set.dub1   "Winter Set", 5 pieces: Hoarfrost, Black Ice, Snowfield, Aurora, Thaw
    The five songs of the hour-long Winter Set video, after DeepChord presents Echospace (The Coldest Season, and
    Liumin to close). Set mode with Transition Mix: press PLAY and the set plays itself, about an hour, each song's
    outro mixed into the next. The video's performer moves (the DJ filter, the throws, the sirens) are yours to play,
    on the Arrangement page.

four-to-five.dub1   "4 to 5 a.m.", 4 pieces: Night Drive, Pressure, Fog, Haze
    The four pieces of the hour-long night video, "4 a.m. to 5 a.m.", in its order. They are DUB-1's own recipes as
    1.5 plays them (the video was made with 1.1.0, whose recipes sounded different). Endless: each piece plays until
    you change it, as the video does about every fifteen minutes.

b-channel.dub1   "B-Channel", 8 pieces: Q-Loop, Quadrant Dub, Mo7b, M05a, Inversion, Radiance III, Phylyps Trak,
    Outward. For DUB-1 1.6 or later. Eight pieces after Basic Channel's records and its sister labels': Q-Loop and
    Quadrant Dub I (Basic Channel, BCD), Maurizio's M-7 and M-5, Cyrus' Inversion, Radiance III, Phylyps Trak and
    Rhythm & Sound's Outward. Each one loop held still as the records hold it: one or two chords, the drums written
    on the Pattern page, a light duck or none, no pings. Set mode with Transition Mix: press PLAY and it plays the
    eight, about 54 minutes, the tempo rising from 123 to 140 and Outward's half time to close.

uptown.dub1   "Uptown", 6 pieces: Zion, In My Empire, Keep Dubbing, Verse 1, Voodoo Curse, Satta
    For DUB-1 1.6 or later. Six reggae dub pieces, each after one record: Mad Professor's Zion, Rhythm & Sound's King
    In My Empire, Augustus Pablo's Keep On Dubbing and Satta (King Tubbys Meets Rockers Uptown), Jah Shaka's Verse 1
    and Scientist's The Voodoo Curse. Written at the records' own tempo with 1.6's reggae parts: the skank on 2 and 4,
    the one drop with the rim on 3, the bass riffs (Zion, Satta) and Steppers. The grooves hold (the skank, the riff and
    the drum bar exact); the arrangement moves more than in DUB-1's other sets (Motion up: Groove phrases, Breaks
    taking the drums and the bass out), but the records' cut-up mix is yours to play, with the Arrangement page's mutes
    and the black keys' throws. Set mode with Transition Mix:
    press PLAY and it plays the six, about 27 minutes, the tempo rising from 115 to 160. Made from
    tests/film/41-reggae.amb (six pieces written by tools/make_reggaeset.py).

the-pieces.dub1   "The Pieces", 8 pieces: Basic, Chamber, Steppers, Fog, Concrete, Night Drive, Pressure, Haze
    DUB-1's own eight pieces, as a new FM-1 has them, in their order. Load it to get the originals back after other
    sets have replaced them (it replaces all eight of your pieces: back up first). Endless, as a new FM-1.

How they were made: by DUB-1's host simulator (tools/make_sets.sh): the first two from the scripts of the videos
(tests/film/21-set.amb and tests/film/20-night.amb), so each piece is set as the video's script sets it; The Pieces
from a fresh simulator, its pieces as a new FM-1 boots with them; B-Channel from tests/film/40-bcset.amb and
Uptown from tests/film/41-reggae.amb (pieces drafted by tools/make_bcset.py and tools/make_reggaeset.py after the
records, then tuned by ear on the FM-1 and taken from its backup whole). Each file was checked to load back the same, and
the first 30 seconds of each piece to sound the same from the file as from where it was made. GPL-3.0, as DUB-1.
