"""Host check of the launcher's zombie collection (no X server needed).

    python -I -B -X utf8 Z:\\proshivka\\linux2\\tests\\launch_test.py Z:\\proshivka\\linux2\\src\\desktop
"""
import importlib.util
import sys
from pathlib import Path


class FakeProc:
    def __init__(self, returncode=None):
        self.returncode, self.polls = returncode, 0

    def poll(self):
        self.polls += 1
        return self.returncode


def load(path):
    spec = importlib.util.spec_from_file_location('focus_under_test', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    focus = load(Path(sys.argv[1]) / 'focus.py')
    launcher = object.__new__(focus.WindowLauncher)
    running, finished = FakeProc(), FakeProc(0)
    launcher.starting = {'settings': running, 'web': finished}
    launcher.reap()
    assert running.polls == 1 and finished.polls == 1, 'every tracked program is polled once'
    # An empty table (nothing started yet, or a fresh reader) is fine.
    launcher.starting = {}
    launcher.reap()
    # open() must return at once for shortcuts it does not start.
    assert launcher.open('files') is None
    print('launch_test: 3 checks PASS')


main()
