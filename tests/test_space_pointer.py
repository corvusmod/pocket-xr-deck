"""The space pointer leaves for the Deck's screen when pushed a little past the left edge of the view."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from pocketxr import spaceview as SV  # noqa: E402


class Cap:
    def __init__(self):
        self.dx = 0.0
        self.left = 0

    def take_motion(self):
        d, self.dx = (self.dx, 0.0), 0.0
        return d

    def leave_space(self):
        self.left += 1


class App:
    def __init__(self, space_path):
        self.log = lambda *a: None
        self.space_path = space_path
        self.settings = {"cursor_speed": 5, "cursor_follows_head": True}
        self.capture = Cap()
        self.head = None
        self.glasses = None


def make(tmp_path):
    app = App(str(tmp_path / "space.json"))
    return app, SV.SpaceView(app)


def frame(sv, app, t, dx):
    app.capture.dx = dx
    sv.frame(t, (1.0, 0.0, 0.0, 0.0), [], (1920, 1080), True)


def test_left_push_leaves_the_space_pointer(tmp_path):
    app, sv = make(tmp_path)
    t = 100.0
    i = -1
    for i in range(40):
        frame(sv, app, t, -30.0)  # 30 px a frame to the left: 1.2 deg at speed 5
        t += 1 / 144
        if app.capture.left:
            break
    assert app.capture.left == 1 and 0 <= i <= 29, (i, sv.cursor, sv.push_left)


def test_reaching_the_edge_alone_does_not_leave(tmp_path):
    app, sv = make(tmp_path)
    t = 100.0
    for _ in range(22):  # 22 x 1.2 = 26.4 deg: just short of the 28 deg limit, no push past it
        frame(sv, app, t, -30.0)
        t += 1 / 144
    assert sv.cursor[0] < SV.CURSOR_LIMIT[0] - 0.5 and app.capture.left == 0 and sv.push_left == 0.0


def test_a_small_right_nudge_takes_back_part_of_the_push(tmp_path):
    app, sv = make(tmp_path)
    t = 100.0
    for _ in range(26):  # at the edge with a bit of push built up (26 x 1.2 = 31.2 deg)
        frame(sv, app, t, -30.0)
        t += 1 / 144
    built = sv.push_left
    assert 0.0 < built < SV.LEAVE_PUSH_DEG and app.capture.left == 0
    frame(sv, app, t, 5.0)  # 0.2 deg to the right: takes back 0.2 deg, does not reset it
    assert 0.0 < sv.push_left < built
    t += 1 / 144
    for _ in range(10):
        frame(sv, app, t, -30.0)
        t += 1 / 144
        if app.capture.left:
            break
    assert app.capture.left == 1
