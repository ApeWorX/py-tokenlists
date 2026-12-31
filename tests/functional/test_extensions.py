import pytest

from tokenlists.typing import TokenInfo


@pytest.mark.parametrize("extensions", [{"rate": 1.5}, {"fees": {"rate": 1.5}}])
def test_extensions_keep_decimal_numbers(extensions):
    token = TokenInfo(
        chainId=1,
        address="0x0000000000000000000000000000000000000001",
        name="Token",
        decimals=18,
        symbol="TKN",
        extensions=extensions,
    )

    assert token.model_dump(mode="json")["extensions"] == extensions
