<p align="center">
  <img src="assets/hero.svg" width="100%" alt="bloodless, spelled out in files that are renamed, interrupted by kill -9, and restored">
</p>

<p align="center">
  <b>Crash-safe bulk renaming with a real undo.</b><br>
  Written in <a href="https://blood-lang.org">Blood</a>. No network access, enforced by the compiler.
</p>

Bulk renames are fine until one dies halfway. Then half your folder has new names, half has old ones, and a name swap may have eaten a file. `bloodless` writes down the plan first, so one command puts everything back.

## Watch it get killed

<img src="assets/demo.svg" width="100%" alt="Terminal: a 5,000-file rename is killed after 558 files, and bloodless undo restores all 5,000">

A replay of a real run. The numbers and messages are copied from it.

## Use it

```sh
bloodless photos --find IMG --replace trip            # preview, changes nothing
bloodless photos --find IMG --replace trip --apply    # do it
bloodless undo photos                                 # put the old names back
```

| Option | `IMG_1.jpg` becomes |
|---|---|
| `--find IMG --replace trip` | `trip_1.jpg` |
| `--prefix 2026-` | `2026-IMG_1.jpg` |
| `--suffix -edited` | `IMG_1-edited.jpg` |
| `--number` | `IMG_1-1.jpg`, counting up |

## Get it

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
git clone https://github.com/Itz-snj/bloodless && cd bloodless
blood build --release -o bloodless
```

Built with Blood 0.0.28 on an Apple Silicon Mac. Blood is pre-alpha, so a later release may need changes here.

## Why nothing gets lost

<img src="assets/phases.svg" width="100%" alt="Two files swap names by moving to temporary names first">

Renaming `a` to `b` while `b` becomes `a` would overwrite one of them. So every file parks under a temporary name before any new name is used, and the journal reaches the disk before the first file moves.

- **It refuses bad batches.** Nothing runs if a file would be overwritten or two would share a name, ignoring case.
- **Undo looks before it moves.** If your folder changed since, it stops and leaves every file where it is.
- **Undo survives a crash too.** Run it again and it picks up from there.
- **It stays offline.** [`package.blood`](package.blood) doesn't declare network access, so the compiler rejects code that asks for it.

## How it was tested

- **Simulated power loss.** [The tests](rename_test.blood) cut a three-file rotation after every rename, simulate the power going out, and check that undo restores every file, even when undo is cut off as well.
- **Real kills.** `kill -9` in the middle of a 5,000-file rename, 20 times. Undo restored every file each time.
- **Killing undo too.** [`kill_test.py`](kill_test.py) kills `undo` partway, kills the next `undo` as well, and checks that a third restores all 5,000 files. 20 rounds, nothing lost.

Power loss has only been simulated, never tried by pulling a plug. Run the tests with `blood test`.

## Not yet

- Regular expressions and date patterns
- Subfolders: it works on one folder at a time and skips hidden files
- Undo for anything older than the last batch
- Two copies running on the same folder at once
- Linux and Windows, which are untested

## License

[MIT](LICENSE)
