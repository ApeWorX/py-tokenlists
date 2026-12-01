import pytest

from tokenlists import TokenList
from tokenlists.typing import TokenListVersion


@pytest.fixture
def tokenlist():
    return TokenList(
        name="My Token List",
        timestamp="2024-01-01T00:00:00Z",
        version=TokenListVersion(major=1, minor=2, patch=3),
        tokens=[],
    )


@pytest.mark.parametrize(
    "part,expected",
    [
        ("major", "2.0.0"),
        ("minor", "1.3.0"),
        ("patch", "1.2.4"),
    ],
)
def test_bump_version(tokenlist, part, expected):
    bumped = tokenlist.bump_version(part)

    assert str(bumped.version) == expected
    assert bumped.timestamp > tokenlist.timestamp
    # NOTE: Bumping returns a new token list and leaves the original alone
    assert str(tokenlist.version) == "1.2.3"


def test_bump_version_defaults_to_patch(tokenlist):
    assert str(tokenlist.bump_version().version) == "1.2.4"
