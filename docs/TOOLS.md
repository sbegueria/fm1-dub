# DUB-1's command-line tools

Two Python scripts in `tools/` do from a terminal what the web pages do from the browser:

- **`dub1_set.py`**: DUB-1's pieces and sets on the FM-1. List them, back up, send a set, load it, restore a backup,
  or make a new set from the pieces of others. The same as the [Sets page](https://sbegueria.github.io/fm1-dub/sets/).
- **`fm1_install.py`**: install a firmware package (`.fwsc`) on the FM-1. The same as the
  [installer page](https://sbegueria.github.io/fm1-dub/install/).

They are handy for scripting, for a computer without Chrome or Edge, and for keeping dated backups in a folder.

## Setting up

You need Python 3 and two packages, for MIDI over USB:

```
pip3 install mido python-rtmidi
```

Then get the source (a checkout of the repository, or its ZIP from GitHub) and run the scripts from its folder.
`dub1_set.py` needs `dub1_container.py` beside it, in `tools/`.

Connect the FM-1 with a USB data cable, straight into the computer (not through a hub). Running DUB-1 1.5 or later,
it shows up as a MIDI port named **DUB-1 FM-1**; with the stock firmware, or an older DUB-1, it's just **FM-1**.
Both scripts find it by themselves; if several MIDI devices are connected, name the port with `--port`, e.g.
`--port "DUB-1"`.

Each script prints its full help with `--help`:

```
python3 tools/dub1_set.py --help
python3 tools/fm1_install.py --help
```

## dub1_set.py: pieces and sets

DUB-1 has **the pieces** (the eight you play: what the FM-1 calls the WORK) and up to **eight stored sets**,
numbered 1 to 8. A set is a group of pieces with its own name, mode and transition (see the manual's
[Sets](MANUAL.md#sets)). The files are `.dub1` files, the same the Sets page reads and writes.

**Two rules:**

- **Stop the music first** (PLAY) to send, load, delete or restore. Listing, backing up and reading work while it
  plays. If it's playing, the script says so and does nothing.
- **The FM-1 asks before it changes anything.** Sending, loading, deleting and restoring show a question on its
  screen: press **GLO** for yes. Any other button, key or knob is no, and so is waiting 30 seconds.

### The commands

| Command | What it does |
|---|---|
| `list` | the DUB-1 version, the project format, the pieces now and every stored set (name, pieces, size) |
| `backup [FILE]` | the pieces as they are now, to FILE (by default `dub1-backup-DATE.dub1` in the current folder) |
| `backup [FILE] --all` | the pieces **and every stored set**, in one file: the full backup (the Sets page's *Back up*) |
| `read SET FILE` | stored set number SET to FILE |
| `send SET FILE` | FILE (a set, or a backup sent as a set) to set number SET, replacing what's there; GLO to confirm. `--name NAME` renames it on the way |
| `load SET` | set number SET into the pieces: its pieces into slots 1, 2 ... in order; GLO to confirm. **This replaces the pieces you're playing**: store them first if you changed them |
| `delete SET` | deletes set number SET; GLO to confirm |
| `restore FILE` | a full backup (`backup --all`'s, or the Sets page's) back: every set it holds into its own number, its pieces into the pieces, after one question on the FM-1. Sets the backup doesn't hold stay as they are |
| `make OUT --from SPEC ...` | a new set file from the pieces of others, on the computer only (no FM-1 needed): see below |

### Examples

What's on the FM-1:

```
$ python3 tools/dub1_set.py list
DUB-1 1.6.0, project format 43
  the pieces now: Uptown, 5340 bytes
  set 1: The Pieces, 8 pieces, 4184 bytes
  set 4: B-Channel, 8 pieces, 5340 bytes
  set 5: Uptown, 6 pieces, 4156 bytes
```

A full backup, before trying anything:

```
python3 tools/dub1_set.py backup --all
```

A ready-made set from the Sets page, into an empty number, then loaded:

```
python3 tools/dub1_set.py send 5 uptown.dub1     # GLO on the FM-1
python3 tools/dub1_set.py load 5                 # GLO again
```

Everything back as it was:

```
python3 tools/dub1_set.py restore dub1-backup-20261201-0946.dub1
```

### Making a set from files: `make`

`make` puts pieces from several files together into a new set, as the Sets page's *Make a set* does. Each
`--from` names a file and, optionally, which of its pieces:

- `FILE`: all its pieces (a set file).
- `FILE:1,3`: its pieces 1 and 3, in that order.
- `FILE@pieces:2`: from a backup, piece 2 of the pieces it holds.
- `FILE@4:1,2`: from a full backup, pieces 1 and 2 of its set 4.

One to eight pieces in all, in the order given. Options: `--name` (the set's name, up to 12 letters, as the FM-1 shows it),
`--piece-names "A|B|C"` (new names in order; an empty one keeps the piece's name), `--mode endless|song|set`,
`--transition lp|segue|mix` (else the first file's). For example, the first two pieces of one backup's set 4 and
the last of another set, as a set of three that plays through:

```
python3 tools/dub1_set.py make my-set.dub1 --from backup.dub1@4:1,2 --from uptown.dub1:6 \
    --name "Late Night" --mode set --transition mix
```

Then send it as any set.

### When something goes wrong

- **"no DUB-1 1.5 answered"**, and the MIDI inputs list a port named just **FM-1**: the FM-1 is running the stock
  firmware or a DUB-1 older than 1.5, which don't know about sets. `python3 tools/fm1_install.py --info` says what it
  runs; install DUB-1 first.
- **"the FM-1 is busy"** (or `list` says PLAYING): stop the music with PLAY and run it again.
- **"answered no on the FM-1"** or **"not answered (30 s)"**: nothing changed. Run it again and press GLO.
- **"made for a newer DUB-1: update the FM-1"**: the file uses something your DUB-1 doesn't have (for example a set
  made for 1.6.0 sent to 1.5.0). Update the FM-1, or use a file made for its version.

Exit codes, for scripts: 0 done; 1 not done (answered no, 30 s, refused); 2 bad arguments or file; 3 FM-1 not found;
4 connection lost; 5 busy (playing: stop first).

## fm1_install.py: installing firmware

```
python3 tools/fm1_install.py dub-1.6.0.fwsc      # install (it asks first; --yes doesn't)
python3 tools/fm1_install.py --info              # what the FM-1 runs now; changes nothing
```

The update keeps your pieces and sets. Options: `--port NAME`, `--yes` (no question), `--log-dir DIR` (where each
install's log goes; by default `~/fm1-install-logs`). What to do if an install stalls or is cut off, and how to go
back to the stock firmware, is in the manual's [Install](MANUAL.md#1-install) section.

Exit codes: 0 done; 1 cancelled or another error; 2 bad arguments or package; 3 FM-1 not found; 4 connection lost;
5 timeout; 6 wrong model, or another identity after the install.
