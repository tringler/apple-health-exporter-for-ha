"""Apply a release version to the project files."""

from __future__ import annotations

import sys
from pathlib import Path

from set_project_version import set_project_version

_ROOT = Path(__file__).resolve().parents[1]
_MANIFEST = (
    _ROOT
    / "custom_components"
    / "apple_health_exporter_for_ha"
    / "manifest.json"
)
_PYPROJECT = _ROOT / "pyproject.toml"


def main() -> None:
    """Write the version given on the command line."""
    if len(sys.argv) != 2:
        raise SystemExit("usage: apply_release_version.py VERSION")
    set_project_version(sys.argv[1], _MANIFEST, _PYPROJECT)


if __name__ == "__main__":
    main()
