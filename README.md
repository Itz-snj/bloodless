# saferename

Rename many files at once, and undo it, even if the program dies halfway. Written in [Blood](https://blood-lang.org).

```sh
saferename photos --find IMG --replace trip            # preview only
saferename photos --find IMG --replace trip --apply    # do it
saferename undo photos                                 # put the old names back
```

Options: `--find`, `--replace`, `--prefix`, `--suffix`, `--number`.

## Build

Developed with Blood 0.0.28 on an Apple Silicon Mac. Blood is pre-alpha, so later releases may need changes.

```sh
curl -fsSL https://blood-lang.org/install.sh | sh
blood test
blood build --release -o saferename
```

## How it stays safe

- Preview by default. Nothing changes without `--apply`.
- It refuses a batch that would overwrite a file or give two files the same name, ignoring case.
- A journal is written to disk before the first rename. Files move to temporary names, then to new names, so swaps and rotations work.
- `undo` checks the whole folder before it moves anything.
- The package does not declare network access (`caps` in `package.blood`), so the compiler rejects code that asks for it.

## What has been tested

- `blood test` cuts a three-file rotation after each rename, simulates power loss with many outcomes, and checks that `undo` restores every file, including when `undo` is itself cut off.
- Killing the built program mid-way through a 5,000-file rename, 20 times: `undo` restored every file each time.

Power loss has only been simulated, never tried on real hardware.

## Limits

- One folder at a time. Subfolders and hidden files are left alone.
- `undo` reverses the last batch only.
- Do not run two copies on the same folder at once.
- No regular expressions or date patterns yet. Not tried on Linux or Windows.
