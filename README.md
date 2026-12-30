# py-tokenlists

[Uniswap Token Lists](https://github.com/Uniswap/token-lists) implementation in Python.

## Dependencies

- [python3](https://www.python.org/downloads/) version 3.10 or greater, python3-dev

## Installation

### via `pip`

You can install the latest release via [`pip`](https://pypi.org/project/pip/):

```bash
pip install tokenlists
```

### from source

You can clone the repository and install it with `pip` for the most up-to-date version:

```bash
git clone https://github.com/ApeWorX/py-tokenlists.git
cd py-tokenlists
python3 -m pip install .
```

## Quick Usage

```python
>>> from tokenlists import TokenListManager
>>> tlm = TokenListManager()

>>> tlm.available_tokenlists()
[]

>>> tlm.install_tokenlist("tokens.1inch.eth")
'1inch default token list'
>>> tlm.available_tokenlists()
['1inch default token list']
```

You can also author and test your own token list locally before publishing it:

```bash
tokenlists manage new ./tokenlist.json --name "My Token List" --keyword defi --keyword dex
tokenlists manage add ./tokenlist.json --chain-id 1 --address 0x0000000000000000000000000000000000000001 --name "Token" --symbol TKN --decimals 18 --tag stablecoin --bump-version minor
tokenlists cache add ./tokenlist.json
```

If you omit required options from `tokenlists manage new` or `tokenlists manage add`, the CLI will prompt for the missing values. When a token is added to a list, the list timestamp is refreshed. The semantic version only changes if you pass `--bump-version` with `major`, `minor` or `patch`. The [token list update rules](https://github.com/Uniswap/token-lists#semantic-versioning) ask for a minor bump when tokens are added.

Publishing is simply serving the generated JSON somewhere reachable by your users. Once hosted, install it with `tokenlists cache add <url>` and check that it shows up in `tokenlists cache list`.

Token lookup order is controlled locally through `pyproject.toml`:

```toml
[tool.tokenlists]
order = ["My Preferred List", "Fallback List"]
```

HTTP downloads use `httpx` and honor the standard environment variables that HTTPX documents for restricted networks and custom trust stores, including `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`, `NO_PROXY`, `SSL_CERT_FILE`, and `SSL_CERT_DIR`.

## License

This project is licensed under the [Apache 2.0 license](LICENSE).
