# Releases

HACS and the Home Assistant Marketplace show the tag of the latest GitHub release. A tag alone is not enough.

After **Validate** succeeds on a push to `main`, the **Release** workflow publishes a new GitHub release:

1. If `manifest.json` already has a released version, the workflow bumps the patch number.
2. It writes that version to `manifest.json` and `pyproject.toml`.
3. It commits the bump with `[skip release]` so the bump itself does not start another release.
4. It creates a GitHub release whose notes list the commits since the previous tag.

Set a new minor or major version in `manifest.json` before the push when the change is larger than a patch. The workflow keeps that unused version instead of bumping the patch.
