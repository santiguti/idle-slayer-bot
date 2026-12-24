import os
import sys
import threading

import pytest

pytest.importorskip("Xlib")
from Xlib import X, display  # noqa: E402

from idle_runner.game import WindowGone  # noqa: E402
from idle_runner.x11 import X11Backend  # noqa: E402

pytestmark = pytest.mark.skipif(sys.platform != "linux" or not os.environ.get("DISPLAY"),
                                reason="needs Linux and an X server")


def test_a_destroyed_window_raises_window_gone(monkeypatch) -> None:
    other = display.Display()
    window = other.screen().root.create_window(0, 0, 10, 10, 0, X.CopyFromParent)  # never mapped: invisible
    other.sync()
    monkeypatch.setattr(X11Backend, "_find_window",
                        lambda self, name: self._display.create_resource_object("window", window.id))
    backend = X11Backend("test window")
    assert backend.size() == (10, 10)

    window.destroy()
    other.sync()
    for call in (backend.size, backend.origin, lambda: backend.grab(0, 0, 1, 1)):
        with pytest.raises(WindowGone):
            call()


def test_ctrl_c_in_the_middle_of_a_request_leaves_a_working_connection(monkeypatch) -> None:
    # Live 2026-12-22: Ctrl+C interrupted Xlib's send_and_recv, and releasing the keys through that connection then
    # looped forever: "Bot stopped" was logged and the process stayed, holding the port that allows one bot at a time.
    other = display.Display()
    window = other.screen().root.create_window(0, 0, 10, 10, 0, X.CopyFromParent)  # never mapped: invisible
    other.sync()
    monkeypatch.setattr(X11Backend, "_find_window",
                        lambda self, name: self._display.create_resource_object("window", window.id))
    backend = X11Backend("test window")

    def interrupted() -> None:
        backend._display.display.send_active = 1  # as Xlib leaves it: every later request waits for that sender
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(backend._window, "get_geometry", interrupted)
        with pytest.raises(KeyboardInterrupt):
            backend.size()

    sizes: list[tuple[int, int]] = []
    thread = threading.Thread(target=lambda: sizes.append(backend.size()), daemon=True)
    thread.start()
    thread.join(timeout=5)
    assert sizes == [(10, 10)]


def test_resize(monkeypatch) -> None:
    other = display.Display()
    # Never mapped: invisible. override_redirect: the resize doesn't wait for the window manager.
    window = other.screen().root.create_window(0, 0, 10, 10, 0, X.CopyFromParent, override_redirect=True)
    other.sync()
    monkeypatch.setattr(X11Backend, "_find_window",
                        lambda self, name: self._display.create_resource_object("window", window.id))
    backend = X11Backend("test window")

    backend.resize(1280, 720)

    assert backend.size() == (1280, 720)
