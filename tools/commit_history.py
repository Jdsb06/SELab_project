"""Exact historical exceptions for the release tag's full-history checks."""

RELEASE_EXCEPTIONS = frozenset(
    {
        # The contribution log and help index were reconciled in PR #106.
        "e3c7ecfb2e9da997a0cd9b46b089a96044295986",
        "08f7cd27b7e32a715f6ba2a83dcb403472c32ff4",
    }
)


def skip_release_exception(commit: str, release_history: bool) -> bool:
    if release_history and commit in RELEASE_EXCEPTIONS:
        print(f"{commit}: recorded release history exception")
        return True
    return False
