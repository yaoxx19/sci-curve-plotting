"""Initialize a portable SCI plotting workspace without overwriting user files."""
from __future__ import annotations

import argparse
from pathlib import Path


def initialize(destination: Path) -> list[str]:
    skill_root = Path(__file__).resolve().parents[1]
    source = skill_root / "assets" / "sci_plot_workspace"
    destination = destination.expanduser().resolve()
    if destination == skill_root or skill_root in destination.parents:
        raise ValueError("Choose an output workspace outside the installed skill/repository.")
    files = sorted(p for p in source.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if not files or not (source / "style" / "plot_style.py").is_file():
        raise FileNotFoundError(f"Bundled plotting runtime is missing: {source}")
    pending = []
    conflicts = []
    for item in files:
        relative = item.relative_to(source)
        target = destination / relative
        resolved = target.resolve()
        if destination not in resolved.parents:
            raise ValueError(f"Destination escapes workspace: {target}")
        if target.exists():
            if not target.is_file() or target.read_bytes() != item.read_bytes():
                conflicts.append(str(relative))
        else:
            pending.append((item, target))
    if conflicts:
        raise FileExistsError("Existing files differ; nothing overwritten: " + ", ".join(conflicts))
    created = []
    for item, target in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(item.read_bytes())
        created.append(str(target.relative_to(destination)))
    for name in ("scripts", "data/processed", "figures"):
        directory = destination / name
        if destination not in directory.resolve().parents:
            raise ValueError(f"Destination escapes workspace: {directory}")
        directory.mkdir(parents=True, exist_ok=True)
    print(f"Plotting workspace: {destination}")
    print(f"Created {len(created)} files; identical existing files kept.")
    print("Install requirements.txt in your Python environment, then use templates/.")
    print("Templates require real CSV data by default; --demo explicitly selects synthetic examples.")
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, required=True)
    args = parser.parse_args()
    try:
        initialize(args.dest)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
