from idle_runner.ui.checklist import Row, needs_attention, setup_rows

READY = {"KeyBind_1 jump": "UpArrow", "KeyBind_1 boost": "RightArrow", "KeyBind_1 ragemode": "R",
         "Permanent Language Selected": "en-US", "Scientific Notation": 0, "Disable Custom Cursor": 1,
         "Rounded Bulk Buy": 1, "Hide Locked Quest Rewards": 1}
OK_WINDOW = ("ok", "Idle Slayer found, 1280×720")


def row(rows: list[Row], label: str) -> Row:
    return next(r for r in rows if r.label.startswith(label))


def test_a_game_that_is_set_up_needs_nothing() -> None:
    rows = setup_rows(READY, OK_WINDOW, checked=True)

    assert {r.state for r in rows} == {"ok"}
    assert not needs_attention(rows, checked=True)


def test_a_key_in_any_of_its_three_slots_counts() -> None:
    prefs = READY | {"KeyBind_1 jump": "W", "KeyBind_2 jump": "None", "KeyBind_3 jump": "UpArrow"}

    assert row(setup_rows(prefs, OK_WINDOW, True), "Jump").state == "ok"


def test_a_wrong_key_says_where_it_is_and_what_to_set() -> None:
    prefs = READY | {"KeyBind_1 jump": "Space", "KeyBind_2 jump": "W", "KeyBind_3 jump": "None"}

    rows = setup_rows(prefs, OK_WINDOW, True)

    assert row(rows, "Jump") == Row("wrong", "Jump: Up arrow", "Now on Space, W. Set one of its keys to Up arrow.")
    assert needs_attention(rows, checked=True)


def test_an_action_without_keys() -> None:
    assert row(setup_rows(READY | {"KeyBind_1 ragemode": "None"}, OK_WINDOW, True), "Rage").detail == (
        "It has no key. Set one of its keys to R.")


def test_wrong_settings_language_and_window() -> None:
    prefs = READY | {"Scientific Notation": 1, "Rounded Bulk Buy": 0, "Permanent Language Selected": "fr-FR"}

    rows = setup_rows(prefs, ("warning", "Idle Slayer's window is 1600×900"), checked=False)

    assert row(rows, "“Use scientific notation”").detail == "Turn it off in the game's Settings."
    assert row(rows, "“Rounded bulk buy”").detail == "Turn it on in the game's Settings."
    assert row(rows, "Language").state == "wrong"
    assert row(rows, "Window") == Row("wrong", "Window: 1280×720", "In a window, not fullscreen.")
    assert row(rows, "“Disable custom cursor”").state == "ok"


def test_spanish_from_any_country_is_a_right_language() -> None:
    assert row(setup_rows(READY | {"Permanent Language Selected": "es-MX"}, OK_WINDOW, True), "Language").state == "ok"


def test_what_cannot_be_read_is_never_called_wrong() -> None:
    rows = setup_rows({}, ("off", "Idle Slayer isn't running"), checked=False)

    assert {r.state for r in rows} == {"unknown"}
    assert needs_attention(rows, checked=False)  # a new install sees the list
    assert not needs_attention(rows, checked=True)  # the bot saw the settings right: no nagging with the game closed


def test_the_portal_dialogue_counts_only_once_the_bot_has_seen_it() -> None:
    # Its preference ("Show Portal Confirm") was 1 on 2026-12-23 with the option seen off that day: not used.
    prefs = READY | {"Show Portal Confirm": 1}

    portal = "“Confirm dialogue when activating the Portal”"
    assert row(setup_rows(prefs, OK_WINDOW, checked=False), portal).state == "unknown"
    assert row(setup_rows(prefs, OK_WINDOW, checked=True), portal).state == "ok"
