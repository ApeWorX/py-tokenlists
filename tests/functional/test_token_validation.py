import pytest
from pydantic import ValidationError

from tokenlists import TokenList
from tokenlists.typing import Tag, TokenInfo

CHECKSUM = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"


def make_token(**kwargs):
    data = {
        "chainId": 1,
        "address": CHECKSUM,
        "name": "USD Coin",
        "decimals": 6,
        "symbol": "USDC",
    }
    data.update(kwargs)
    return TokenInfo(**data)


def test_null_bridge_info_is_preserved():
    extensions = {"bridgeInfo": None}
    token = make_token(extensions=extensions)

    assert token.extensions == {"bridgeInfo": None}
    assert token.bridge_info is None
    assert extensions == {"bridgeInfo": None}


def test_bridge_info_is_parsed():
    token = make_token(extensions={"bridgeInfo": {"1": {"tokenAddress": CHECKSUM}}})

    assert token.extensions is not None
    assert token.extensions["bridgeInfo"][1].tokenAddress == CHECKSUM
    # Revalidating the list must keep already parsed bridge information.
    tokenlist = TokenList.create_empty("Demo").add_token(token)
    assert tokenlist.tokens[0].extensions["bridgeInfo"][1].tokenAddress == CHECKSUM


@pytest.mark.parametrize("value", ["invalid", 1, True, []])
def test_invalid_bridge_info_raises_validation_error(value):
    with pytest.raises(ValidationError):
        make_token(extensions={"bridgeInfo": value})


def test_numeric_tag_using_all_digits_requires_definition():
    tag = "1023456789"
    token = make_token(tags=[tag])
    tokenlist = TokenList.create_empty("Demo")

    with pytest.raises(ValidationError, match="Missing reference tags"):
        tokenlist.add_token(token)

    defined = TokenList(
        name="Demo",
        timestamp="2024-01-01T00:00:00Z",
        version={"major": 1, "minor": 0, "patch": 0},
        tokens=[token],
        tags={tag: Tag(name="Numeric", description="Numeric tag")},
    )
    assert defined.tokens[0].tags == [tag]


@pytest.mark.parametrize("tag", ["1", "1023456789"])
def test_undefined_numeric_tags_are_rejected(tag):
    with pytest.raises(ValidationError, match="Missing reference tags"):
        TokenList.create_empty("Demo").add_token(make_token(tags=[tag]))


@pytest.mark.parametrize("tag", ["stablecoin", "tag1", "١٢"])
def test_non_numeric_tags_do_not_require_numeric_reference(tag):
    tokenlist = TokenList.create_empty("Demo").add_token(make_token(tags=[tag]))
    assert tokenlist.tokens[0].tags == [tag]


def test_empty_tag_is_rejected():
    with pytest.raises((ValidationError, ValueError)):
        TokenList.create_empty("Demo").add_token(make_token(tags=[""]))


@pytest.mark.parametrize(
    "address",
    [CHECKSUM, CHECKSUM.lower(), "0x" + CHECKSUM[2:].upper()],
)
def test_add_token_rejects_duplicate_hex_address(address):
    tokenlist = TokenList.create_empty("Demo").add_token(make_token())

    with pytest.raises((ValidationError, ValueError), match="already exists"):
        tokenlist.add_token(make_token(address=address))

    assert len(tokenlist.tokens) == 1
    assert tokenlist.tokens[0].address == CHECKSUM


def test_add_token_allows_same_address_on_different_chain():
    tokenlist = TokenList.create_empty("Demo").add_token(make_token())
    tokenlist = tokenlist.add_token(make_token(chainId=10, address=CHECKSUM.lower()))

    assert [token.chainId for token in tokenlist.tokens] == [1, 10]


def test_add_token_distinguishes_base58_address_case():
    first = "So11111111111111111111111111111111111111112"
    second = "s" + first[1:]
    tokenlist = TokenList.create_empty("Demo").add_token(make_token(address=first))

    with pytest.raises(ValueError, match="already exists"):
        tokenlist.add_token(make_token(address=first))

    tokenlist = tokenlist.add_token(make_token(address=second))
    assert [token.address for token in tokenlist.tokens] == [first, second]
