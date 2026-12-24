import os
import time
from pathlib import Path

import pytest

from idle_runner.blackbox import ANOMALIES, BlackBox, limit_disk, mark
from idle_runner.log import event
from tests.fakes import read_png


def test_capture_saves_the_whole_window(fake, tmp_path) -> None:
    fake.paint(100, 100, 0x123456)
    box = BlackBox(fake, tmp_path, minutes=60)

    path = box.capture()

    assert path is not None and path.parent == tmp_path / "blackbox"
    assert (read_png(path) == fake.frame).all()


def test_capture_skips_while_the_game_is_not_focused(fake, tmp_path) -> None:
    fake.active = False  # the bot is paused: nothing to record

    assert BlackBox(fake, tmp_path, minutes=60).capture() is None


def test_prune_keeps_only_the_last_minutes(fake, tmp_path) -> None:
    box = BlackBox(fake, tmp_path, minutes=60)
    old, recent = box.capture(), box.capture()
    an_hour_ago = time.time() - 3601
    os.utime(old, (an_hour_ago, an_hour_ago))

    box.prune()

    assert not old.exists() and recent.exists()


def test_mark_keeps_the_last_minutes_and_logs_the_note(fake, logs, events) -> None:
    box = BlackBox(fake, logs, minutes=60)
    old, recent = box.capture(), box.capture()
    ten_minutes_ago = time.time() - 600
    os.utime(old, (ten_minutes_ago, ten_minutes_ago))

    folder = mark(logs, "magnet bought", minutes=5)
    os.utime(recent, (0, 0))
    box.prune()  # the black box moves on; the marked copy stays

    assert [p.name for p in folder.glob("*.png")] == [recent.name]
    assert (folder / "note.txt").read_text(encoding="utf-8") == "magnet bought\n"
    assert events()[-1] == {"ts": events()[-1]["ts"], "event": "User note", "text": "magnet bought",
                            "frames": 1, "folder": str(folder)}


def test_anomalies_keep_the_minute_before_and_30_s_after(fake, logs) -> None:
    event("Bot started")
    box = BlackBox(fake, logs, minutes=60)
    box.watch_events(now=time.time())  # starts at the end of events.jsonl
    too_old, before = box.capture(), box.capture()
    two_minutes_ago = time.time() - 120
    os.utime(too_old, (two_minutes_ago, two_minutes_ago))
    event("Quest Claimed")  # not an anomaly
    event("stuck", where="buy_upgrade")
    after = box.capture()

    box.watch_events(now=time.time())
    assert not (logs / "marks").exists()  # waits for what happens next
    box.watch_events(now=time.time() + 31)

    [folder] = (logs / "marks").iterdir()
    assert folder.name.endswith("-stuck")
    assert sorted(p.name for p in folder.glob("*.png")) == sorted([before.name, after.name])
    assert '"where": "buy_upgrade"' in (folder / "note.txt").read_text(encoding="utf-8")


def recording(path: Path, age: int, size: int = 400_000) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    os.utime(path, (time.time() - age, time.time() - age))
    return path


def test_the_disk_limit_deletes_the_oldest_but_never_the_user_s_marks(tmp_path) -> None:
    mine = recording(tmp_path / "marks/20261222-100000/a.png", age=900)
    automatic = recording(tmp_path / "marks/20261222-110000-stuck/b.png", age=800)
    (automatic.parent / "note.txt").write_text("stuck\n", encoding="utf-8")
    old_frame = recording(tmp_path / "frames/c.png", age=700)
    recent = [recording(tmp_path / "frames/d.png", age=20), recording(tmp_path / "blackbox/e.png", age=10)]
    log_file = recording(tmp_path / "idle_runner.log", age=999)

    limit_disk(tmp_path, max_mb=0)
    assert automatic.exists() and old_frame.exists()  # 0: no limit
    limit_disk(tmp_path, max_mb=1)

    assert mine.exists() and log_file.exists() and all(p.exists() for p in recent)
    assert not old_frame.exists() and not automatic.parent.exists()


def test_the_disk_limit_survives_a_file_it_cannot_delete(tmp_path, monkeypatch) -> None:
    held = recording(tmp_path / "frames/a.png", age=900, size=900_000)
    old, recent = (recording(tmp_path / f"frames/{n}.png", age=a, size=900_000) for n, a in (("b", 950), ("c", 10)))
    unlink = Path.unlink

    def windows_unlink(path: Path, missing_ok: bool = False) -> None:
        if path == held:
            raise PermissionError("open in a viewer")
        unlink(path, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", windows_unlink)
    limit_disk(tmp_path, max_mb=1)

    assert held.exists() and recent.exists() and not old.exists()


def test_the_disk_limit_takes_old_black_box_frames_before_marks(tmp_path) -> None:
    # Simulated 2026-12-24 with a config from before v3.1.0 (60 min at 4 fps, 920 MB): the black box alone passed
    # the limit, and every automatic mark was deleted for being older than its frames.
    marked = recording(tmp_path / "marks/20261224-010000-stuck/a.png", age=9000)
    old = recording(tmp_path / "blackbox/b.png", age=1800)
    recent = recording(tmp_path / "blackbox/c.png", age=60)

    limit_disk(tmp_path, max_mb=1)

    assert marked.exists() and recent.exists() and not old.exists()


def test_the_disk_limit_keeps_the_last_minutes_of_the_black_box(tmp_path) -> None:
    # Marks alone can fill the limit: without its last minutes the black box would have nothing for the next mark.
    oldest, newer = (recording(tmp_path / f"marks/20261224-0{n}0000-stuck/a.png", age=9000 - n) for n in (1, 2))
    recent = recording(tmp_path / "blackbox/c.png", age=60)

    limit_disk(tmp_path, max_mb=1)

    assert recent.exists() and newer.exists() and not oldest.exists()


def test_the_disk_limit_counts_a_marked_frame_once(tmp_path) -> None:
    frame = recording(tmp_path / "blackbox/a.png", age=10, size=900_000)
    marked = tmp_path / "marks/20261222-110000-stuck/a.png"
    marked.parent.mkdir(parents=True)
    os.link(frame, marked)  # as keep() does: two names, 0.9 MB

    limit_disk(tmp_path, max_mb=1)

    assert frame.exists() and marked.exists()


def test_every_anomaly_is_an_event_the_bot_logs() -> None:
    package = Path(__file__).resolve().parents[1] / "idle_runner"
    source = "".join(p.read_text(encoding="utf-8") for p in package.rglob("*.py") if p.name != "blackbox.py")

    assert [name for name in ANOMALIES if f'"{name}"' not in source] == []


def test_an_anomaly_right_before_the_bot_stops_is_kept(fake, logs) -> None:
    # Its frames wait 30 s for what happens next, and the bot stops the black box within 3 s.
    event("Bot started")
    box = BlackBox(fake, logs, minutes=60)
    box.watch_events(now=time.time())  # starts at the end of events.jsonl
    event("Bot stopped after repeated errors")
    fake.stop_at = fake.t + 3_000

    with pytest.raises(KeyboardInterrupt):
        box.run(fps=2)

    [folder] = (logs / "marks").iterdir()
    assert folder.name.endswith("-Bot-stopped-after-repeated-errors")
    assert list(folder.glob("*.png"))
