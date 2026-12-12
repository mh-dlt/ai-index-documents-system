import posixpath

from src.agents.workspace.exceptions import (
    UnsafePathError,
)


def ensure_inside(
    path: str,
    root: str,
) -> str:

    normalized = posixpath.normpath(
        path.replace("\\", "/")
    )

    if normalized.startswith("..") or posixpath.isabs(normalized):
        raise UnsafePathError(
            f"Path escapes workspace: {path}"
        )

    if normalized != root and not normalized.startswith(root + "/"):
        raise UnsafePathError(
            f"Path escapes workspace: {path}"
        )

    return normalized
