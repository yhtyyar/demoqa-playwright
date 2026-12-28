"""Keeping secrets of a temporary user out of a failure report."""

from collections.abc import Iterable

MASK = "***"


def redact(error: BaseException, secrets: Iterable[str]) -> None:
    """Mask the secrets in the message of the error and of every error it is chained to.

    Playwright adds a snapshot of the page to a failed `expect`, and the snapshot quotes the value of a password
    field. pytest, JUnit and Allure all take the text from the same exception, so it is enough to change it once.
    """
    known = [secret for secret in secrets if secret]  # an empty one would match everywhere
    seen: set[int] = set()
    chain: list[BaseException | None] = [error]
    while chain:
        current = chain.pop()
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        for secret in known:
            current.args = tuple(arg.replace(secret, MASK) if isinstance(arg, str) else arg for arg in current.args)
        chain += [current.__cause__, current.__context__]
