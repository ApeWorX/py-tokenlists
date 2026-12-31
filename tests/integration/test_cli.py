import json
import re
from pathlib import Path

from tokenlists import __main__ as cli_module
from tokenlists.version import version

TEST_URI = "tokens.1inch.eth"


def test_version(runner, cli):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == version


def test_empty_list(runner, cli):
    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "No tokenlists exist" in result.output

    # NOTE: Run the suggested command, so the hint can't name one that does not exist
    hint = re.search(r"`tokenlists (.+)`", result.output)
    assert hint, result.output
    result = runner.invoke(cli, hint.group(1).split())
    assert result.exit_code == 0, result.output
    assert "Suggested Token Lists:" in result.output


def test_suggestions(runner, cli):
    result = runner.invoke(cli, ["cache", "list", "--suggested"])
    assert result.exit_code == 0
    assert "Suggested Token Lists:" in result.output
    assert "Uniswap Default List" in result.output
    assert "https://tokens.uniswap.org" in result.output


def test_install(runner, cli):
    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "No tokenlists exist" in result.output

    result = runner.invoke(cli, ["cache", "add", TEST_URI])
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "1inch" in result.output


def test_new_writes_empty_tokenlist_to_selected_path(runner, cli):
    result = runner.invoke(
        cli,
        [
            "manage",
            "new",
            "custom/tokenlist.json",
            "--name",
            "My Token List",
            "--keyword",
            "stablecoin",
            "--keyword",
            "dex",
        ],
    )
    assert result.exit_code == 0, result.output
    assert Path("custom/tokenlist.json").as_posix() in result.output.replace("\\", "/")

    written = json.loads(Path("custom/tokenlist.json").read_text(encoding="utf-8"))
    assert written["name"] == "My Token List"
    assert written["tokens"] == []
    assert written["version"] == {"major": 1, "minor": 0, "patch": 0}
    assert written["keywords"] == ["stablecoin", "dex"]
    # NOTE: The schema does not allow `null` for fields that are not set
    assert set(written) == {"name", "timestamp", "version", "tokens", "keywords"}


def test_add_updates_local_tokenlist(runner, cli):
    Path("tokenlist.json").write_text(
        json.dumps(
            {
                "name": "My Token List",
                "timestamp": "2024-01-01T00:00:00Z",
                "version": {"major": 1, "minor": 0, "patch": 0},
                "tokens": [
                    {
                        "chainId": 1,
                        "address": "0x0000000000000000000000000000000000000002",
                        "name": "Other",
                        "decimals": 6,
                        "symbol": "OTH",
                        "extensions": {"note": None},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        cli,
        [
            "manage",
            "add",
            "tokenlist.json",
            "--chain-id",
            "1",
            "--address",
            "0x0000000000000000000000000000000000000001",
            "--name",
            "Token",
            "--symbol",
            "TKN",
            "--decimals",
            "18",
            "--tag",
            "stablecoin",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "v1.0.0" in result.output

    written = json.loads(Path("tokenlist.json").read_text(encoding="utf-8"))
    assert written["version"] == {"major": 1, "minor": 0, "patch": 0}
    assert written["tokens"][1]["symbol"] == "TKN"
    assert written["tokens"][1]["tags"] == ["stablecoin"]
    # NOTE: The schema allows `null` inside `extensions`, so it is kept
    assert written["tokens"][0] == {
        "chainId": 1,
        "address": "0x0000000000000000000000000000000000000002",
        "name": "Other",
        "decimals": 6,
        "symbol": "OTH",
        "extensions": {"note": None},
    }
    assert set(written) == {"name", "timestamp", "version", "tokens"}
    assert set(written["tokens"][1]) == {
        "chainId",
        "address",
        "name",
        "decimals",
        "symbol",
        "tags",
    }


def test_add_bumps_tokenlist_version(runner, cli):
    Path("tokenlist.json").write_text(
        json.dumps(
            {
                "name": "My Token List",
                "timestamp": "2024-01-01T00:00:00Z",
                "version": {"major": 1, "minor": 0, "patch": 0},
                "tokens": [],
            }
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        cli,
        [
            "manage",
            "add",
            "tokenlist.json",
            "--chain-id",
            "1",
            "--address",
            "0x0000000000000000000000000000000000000001",
            "--name",
            "Token",
            "--symbol",
            "TKN",
            "--decimals",
            "18",
            "--bump-version",
            "minor",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "v1.1.0" in result.output

    written = json.loads(Path("tokenlist.json").read_text(encoding="utf-8"))
    assert written["version"] == {"major": 1, "minor": 1, "patch": 0}
    assert written["tokens"][0]["symbol"] == "TKN"


def test_install_from_local_path(runner, cli):
    Path("tokenlist.json").write_text(
        json.dumps(
            {
                "name": "Local List",
                "timestamp": "2024-01-01T00:00:00Z",
                "version": {"major": 1, "minor": 0, "patch": 0},
                "tokens": [
                    {
                        "chainId": 1,
                        "address": "0x0000000000000000000000000000000000000001",
                        "name": "Token",
                        "decimals": 18,
                        "symbol": "TKN",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    result = runner.invoke(cli, ["cache", "add", "tokenlist.json"])
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "Local List" in result.output


def test_remove(runner, cli):
    result = runner.invoke(cli, ["cache", "add", TEST_URI])
    assert result.exit_code == 0

    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "1inch" in result.output

    result = runner.invoke(cli, ["cache", "clear", "1inch default token list"])
    assert result.exit_code == 0
    assert result.exit_code == 0

    result = runner.invoke(cli, ["cache", "list"])
    assert result.exit_code == 0
    assert "No tokenlists exist" in result.output


def test_set_default_removed(runner, cli):
    result = runner.invoke(cli, ["set-default", "1inch default token list"])
    assert result.exit_code != 0
    assert "No such command 'set-default'" in result.output


def test_token_info_displays_tokenlist_name(runner, cli, monkeypatch):
    class FakeTokenInfo:
        def model_dump(self, mode="json"):
            return {
                "symbol": "TKN",
                "name": "Token",
                "chainId": 137,
                "address": "0x0000000000000000000000000000000000000001",
                "decimals": 18,
                "tags": [],
            }

    class FakeManager:
        def available_tokenlists(self):
            return ["Preferred List"]

        def get_token_info_with_tokenlist(self, symbol, tokenlist_name, chain_id, case_insensitive):
            return "Preferred List", FakeTokenInfo()

    monkeypatch.setattr(cli_module, "TokenListManager", FakeManager)

    result = runner.invoke(cli, ["info", "TKN"])
    assert result.exit_code == 0
    assert "Token List: Preferred List" in result.output


def test_info_shows_no_tags_for_cached_token_without_tags(runner, cli, tmp_path):
    tokenlist_path = tmp_path / "tokenlist.json"
    tokenlist_path.write_text(
        json.dumps(
            {
                "name": "Alpha",
                "timestamp": "2024-01-01T00:00:00Z",
                "version": {"major": 1, "minor": 0, "patch": 0},
                "tokens": [
                    {
                        "chainId": 1,
                        "address": "0x0000000000000000000000000000000000000001",
                        "name": "Token",
                        "decimals": 18,
                        "symbol": "TKN",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    result = runner.invoke(cli, ["cache", "add", str(tokenlist_path)])
    assert result.exit_code == 0, result.output

    result = runner.invoke(cli, ["info", "TKN"])
    assert result.exit_code == 0, result.output
    assert "Tags:" in result.output
    assert "Tags: None" not in result.output


def test_update_warns_when_source_url_missing(runner, cli, monkeypatch):
    class FakeManager:
        def available_tokenlists(self):
            return ["Preferred List"]

        def update_tokenlist(self, tokenlist_name):
            return None

    monkeypatch.setattr(cli_module, "TokenListManager", FakeManager)

    result = runner.invoke(cli, ["cache", "refresh", "Preferred List"])
    assert result.exit_code == 0
    assert "does not have a stored source URL and cannot be updated" in result.output


def test_update_all_updates_each_list(runner, cli, monkeypatch):
    updated = []

    class FakeManager:
        def available_tokenlists(self):
            return ["Alpha", "Beta"]

        def update_tokenlist(self, tokenlist_name):
            updated.append(tokenlist_name)
            return tokenlist_name

    monkeypatch.setattr(cli_module, "TokenListManager", FakeManager)

    result = runner.invoke(cli, ["cache", "refresh", "--all"])
    assert result.exit_code == 0
    assert updated == ["Alpha", "Beta"]
    assert "Updated 'Alpha'." in result.output
    assert "Updated 'Beta'." in result.output


def test_refresh_all_continues_after_a_failure(runner, cli, tmp_path):
    def write_list(name, minor):
        path = tmp_path / f"{name}.json"
        path.write_text(
            json.dumps(
                {
                    "name": name,
                    "timestamp": "2024-01-01T00:00:00Z",
                    "version": {"major": 1, "minor": minor, "patch": 0},
                    "tokens": [],
                }
            ),
            encoding="utf-8",
        )
        return path

    for name in ("Alpha", "Beta", "Gamma"):
        result = runner.invoke(cli, ["cache", "add", str(write_list(name, minor=0))])
        assert result.exit_code == 0, result.output

    write_list("Alpha", minor=5)
    (tmp_path / "Beta.json").write_text("{}", encoding="utf-8")
    write_list("Gamma", minor=5)

    result = runner.invoke(cli, ["cache", "refresh", "--all"])
    assert result.exit_code == 1
    assert "Updated 'Alpha'." in result.output
    assert "Could not update 'Beta'" in result.output
    assert "Updated 'Gamma'." in result.output
    assert "Failed to update: Beta" in result.output

    result = runner.invoke(cli, ["cache", "list"])
    assert "- Alpha (v1.5.0)" in result.output
    assert "- Beta (v1.0.0)" in result.output
    assert "- Gamma (v1.5.0)" in result.output
