"""Assemble the three stock C64 PRGs and check the release hashes."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROGRAMS = ("color-test", "gradient-four-grays", "gradient-hires")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("assembler", type=Path, help="Path to KickAss.jar")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    jar = args.assembler.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    checksums = []
    for name in PROGRAMS:
        source = ROOT / "src" / name
        prg = output / f"{name}.prg"
        subprocess.run(["java", "-jar", str(jar), "main.asm", "-o", str(prg)], cwd=source, check=True)
        actual = sha256(prg.read_bytes()).hexdigest()
        proof = json.loads((ROOT / "measurements" / f"{name}-vice.json").read_text())
        if actual != proof["sha256"]:
            raise SystemExit(f"{name} differs from the tested PRG (SHA-256 {actual})")
        checksums.append(f"{actual}  {prg.name}")
    (output / "SHA256SUMS").write_text("\n".join(checksums) + "\n", encoding="ascii")
    print("All three PRGs match the tested binaries.")


if __name__ == "__main__":
    main()
