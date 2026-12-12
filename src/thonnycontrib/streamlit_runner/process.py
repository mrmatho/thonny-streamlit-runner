"""Tk-independent management of a ``streamlit run`` subprocess."""
from __future__ import annotations

import subprocess
import sys
import threading
from typing import Callable, Sequence


def build_command(
    script: str,
    executable: str | None = None,
    port: int | None = None,
    extra_args: Sequence[str] = (),
) -> list[str]:
    """Return the argv used to launch *script* with Streamlit."""
    cmd = [executable or sys.executable, "-m", "streamlit", "run", script]
    if port is not None:
        cmd += ["--server.port", str(port)]
    cmd += list(extra_args)
    return cmd


class StreamlitProcess:
    """Runs one Streamlit app and streams its output to a callback.

    *on_output* and *on_exit* are called from a background thread; callers
    must marshal to the GUI thread themselves. *on_exit* receives the
    return code.
    """

    def __init__(
        self,
        on_output: Callable[[str], None],
        on_exit: Callable[[int], None],
    ) -> None:
        self._on_output = on_output
        self._on_exit = on_exit
        self._proc: subprocess.Popen | None = None

    @property
    def running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def start(self, cmd: Sequence[str], cwd: str | None = None) -> None:
        if self.running:
            raise RuntimeError("Streamlit is already running")
        self._proc = subprocess.Popen(
            list(cmd),
            cwd=cwd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        threading.Thread(target=self._pump, args=(self._proc,), daemon=True).start()

    def _pump(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            self._on_output(line)
        self._on_exit(proc.wait())

    def stop(self, timeout: float = 5.0) -> None:
        proc = self._proc
        if proc is None or proc.poll() is not None:
            return
        proc.terminate()
        try:
            proc.wait(timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
