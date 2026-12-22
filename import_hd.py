"""Install only recognized source files from one or both optional HD archives."""

import sys, zipfile, csv, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "assets"


def install(paths):
    with (ROOT / "sources.csv").open(encoding="utf-8-sig") as f:
        names = {r[4] for r in list(csv.reader(f))[1:]}
    sums = dict(
        line.strip().split("  ", 1)[::-1]
        for line in (ROOT / "sha256.txt").read_text(encoding="utf-8").splitlines()
    )
    count = 0
    for path in paths:
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                name = n.removeprefix("电锯人第二部_Asa_Yoru/")
                if name not in names:
                    continue
                if z.getinfo(n).file_size > 20_000_000:
                    raise ValueError(name)
                raw = z.read(n)
                if hashlib.sha256(raw).hexdigest() != sums[name]:
                    raise ValueError("Checksum mismatch: " + name)
                p = ROOT / "originals" / name
                p.parent.mkdir(parents=True, exist_ok=True)
                if p.exists() and p.read_bytes() != raw:
                    raise FileExistsError(p)
                p.write_bytes(raw)
                count += 1
    if count == 0:
        raise ValueError("No matching images in supplied archives")
    print("HD images verified:", count)


if __name__ == "__main__":
    install(sys.argv[1:])
