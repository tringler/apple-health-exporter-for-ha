"""Print the next unused release version for GitHub Actions."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from next_release_version import next_release_version
from read_manifest_version import read_manifest_version

_ROOT = Path(__file__).resolve().parents[1]
_MANIFEST = (
    _ROOT
    / "custom_components"
    / "apple_health_exporter_for_ha"
    / "manifest.json"
)


def _existing_tags() -> set[str]:
    """Return local Git tags."""
    result = subprocess.run(
        ["git", "tag", "--list"],
        check=True,
        capture_output=True,
        text=True,
    )
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def main() -> None:
    """Print the next release version to stdout."""
    version = next_release_version(read_manifest_version(_MANIFEST), _existing_tags())
    sys.stdout.write(f"{version}\n")


if __name__ == "__main__":
    main()
