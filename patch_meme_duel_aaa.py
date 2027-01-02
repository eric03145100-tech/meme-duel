"""Upgrade an unmodified v25.8.2, v25.9, v25.9.1, v25.9.2, v25.9.3, v25.9.4, v25.9.5 or v25.9.6 game with the bundled, prebuilt v25.9.7 game.

    python3 patch_meme_duel_aaa.py path/to/old/offline.html path/to/old/offline.html

Keep this script next to the new release's offline.html. The model and shader
changes were integrated before bundling. Never rewrite minified JS by symbol.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from shutil import copyfileobj
from os import replace

BASE = "432608925d133df6a040511279c9a48184ae48aa54170762116f8c10242dd7fc"
V259 = "7cdffc017a6c5e5ae929d7315e5273d2d082344daba925fe1032816b202bfe31"
V2591 = "06ddfedfef08d5ca62fabc0f67ec529fb46385bd92aa3154a05a0efdb542bbd8"
V2592 = "1cd260c687f7a748fb905c853fb07ee8f2bbb6d308064b7cf89bc7160ac22f5e"
V2593 = "e71ae324af516602d4db44fd069cd993b13919d376ab42f74483b0fbc445ea0f"
V2594 = "e933ea80fcd40c679c2c62ce460a5d9e1753a89ffebdf240c09c5775b8ed90a5"
V2595 = "a204aad4834ffe18682aed603f118639f56e5cbed59324dccc0aa30edc550338"
V2596 = "f698cb34f425193986ab507631216e6690331c5797f9155f729f21edc193db10"
RELEASE = "36255c74cc7d6f87d6dda2dbf28ca86950ff5b5ad109654c2dec637a6ba568c1"


def digest(path):
    with path.open("rb") as source:
        result = sha256()
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            result.update(chunk)
        return result.hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    old, dest = args.source, args.output
    new = Path(__file__).with_name("offline.html")
    if not new.is_file() or digest(new) != RELEASE:
        parser.error("Run the updater from the extracted v25.9.7 release.")
    if not old.is_file() or digest(old) not in (BASE, V259, V2591, V2592, V2593, V2594, V2595, V2596, RELEASE):
        parser.error("Unknown or edited input. Nothing changed.")
    if dest.is_symlink() or (dest.exists() and not dest.samefile(old)):
        parser.error("Refusing to replace an unrelated file.")
    if dest.exists() and digest(dest) == RELEASE:
        print("Already updated to v25.9.7")
        return
    with NamedTemporaryFile(dir=dest.parent, delete=False) as handle:
        tmp = Path(handle.name)
    try:
        with new.open("rb") as source, tmp.open("wb") as target:
            copyfileobj(source, target)
        if digest(tmp) != RELEASE:
            parser.error("Copy failed verification.")
        replace(tmp, dest)
    finally:
        if tmp.exists():
            tmp.unlink()
    print("Updated to v25.9.7")


if __name__ == "__main__":
    main()
