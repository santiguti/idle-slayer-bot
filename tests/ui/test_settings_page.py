"""The Settings page on a withdrawn root: never shown."""
from pathlib import Path

from idle_runner.config import load_settings
from idle_runner.ui.settings_page import SettingsPage
from idle_runner.ui.theme import apply_theme

TYPO = "[general]\nauto_ascend = false\nauto_buy_minutes = 0\n"


def page_for(root, config: Path) -> SettingsPage:
    apply_theme(root)
    config.write_text(TYPO, encoding="utf-8")
    return SettingsPage(root, config, lambda settings: None, lambda: None)


def test_a_config_with_a_mistake_is_not_replaced_by_the_defaults(root, tmp_path) -> None:
    config = tmp_path / "config.toml"
    page = page_for(root, config)

    assert not page.save()  # Start saves first: without this it would go on with auto_ascend on

    assert config.read_text(encoding="utf-8") == TYPO
    assert page.message.cget("text") == page.load_error != ""


def test_changing_a_setting_replaces_a_config_with_a_mistake(root, tmp_path) -> None:
    config = tmp_path / "config.toml"
    page = page_for(root, config)
    page.vars["auto_ascend"].set(False)

    assert page.save()
    assert load_settings(config).auto_ascend is False
