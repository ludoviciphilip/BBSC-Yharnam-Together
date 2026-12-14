"""The card glow (Launcher.pointer_moved): a card destroyed while it was lit (a page rebuilt under the
pointer) must not raise on every later pointer move. It did: the tween's first step hit the dead
widget, the exception skipped `hot_card = hot`, and each move wrote another traceback (33 MB of
launcher-errors.txt in a few sessions)."""
import os
import sys
import tkinter as tk
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'launcher'))
import bbport_launcher_win as lw  # noqa: E402


class CardGlowTest(unittest.TestCase):
    def setUp(self):
        if not os.environ.get('DISPLAY') and sys.platform != 'win32':
            self.skipTest('needs a display')
        self.root = tk.Tk()
        self.root.withdraw()
        ui = types.SimpleNamespace(tk=tk, cards=set(), hot_card=None,
                                   motion=lw.Motion(self.root, tk.TclError, True))
        ui.light = types.MethodType(lw.Launcher.light, ui)
        ui.card_alive = types.MethodType(lw.Launcher.card_alive, ui)
        ui.pointer_moved = types.MethodType(lw.Launcher.pointer_moved, ui)
        self.ui = ui

    def tearDown(self):
        self.root.destroy()

    def card(self):
        frame = tk.Frame(self.root, highlightthickness=1)
        frame.corners = []
        self.ui.cards.add(frame)
        return frame

    def test_dead_lit_card(self):
        ui = self.ui
        first = self.card()
        ui.pointer_moved(types.SimpleNamespace(widget=first))
        self.assertIs(ui.hot_card, first)
        first.destroy()  # the page is rebuilt while the card is lit
        second = self.card()
        ui.pointer_moved(types.SimpleNamespace(widget=second))  # raised TclError before the fix
        self.assertIs(ui.hot_card, second)
        self.assertNotIn(first, ui.cards)
        ui.pointer_moved(types.SimpleNamespace(widget=self.root))
        self.assertIsNone(ui.hot_card)

    def test_tween_on_dead_widget(self):
        frame = tk.Frame(self.root)
        frame.destroy()
        motion = self.ui.motion
        motion.tween('k', 100, 0.0, 1.0, lambda v: frame.configure(bg='red'))
        self.assertNotIn('k', motion.tweens)


if __name__ == '__main__':
    unittest.main()
