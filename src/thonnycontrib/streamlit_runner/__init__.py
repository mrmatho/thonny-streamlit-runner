"""Thonny plugin: run and stop Streamlit apps from the IDE.

Adds *Run Streamlit* / *Stop Streamlit* commands (Run menu and toolbar)
and a "Streamlit" view that shows the server's output.
"""
from __future__ import annotations

import os
import re
import tkinter as tk
from tkinter import messagebox, ttk

from .process import StreamlitProcess, build_command

_VIEW_ID = "StreamlitView"
_state: dict = {}
_ERROR_LEVEL = re.compile(r"\b(?:ERROR|CRITICAL)\b", re.IGNORECASE)
_PYTHON_EXCEPTION = re.compile(
    r"\b[A-Za-z_]\w*(?:Error|Exception|Interrupt|Exit|Iteration):"
)


class StreamlitView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.text = tk.Text(self, state="disabled", wrap="word", height=10)
        self.text.tag_configure("error", foreground="red")
        scroll = ttk.Scrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self._in_traceback = False

    def append(self, line: str) -> None:
        if "Traceback (most recent call last):" in line:
            self._in_traceback = True

        is_error = (
            self._in_traceback
            or _ERROR_LEVEL.search(line)
            or _PYTHON_EXCEPTION.search(line)
        )
        self.text.configure(state="normal")
        if is_error:
            self.text.insert("end", line, "error")
        else:
            self.text.insert("end", line)
        self.text.see("end")
        self.text.configure(state="disabled")

        if self._in_traceback and _PYTHON_EXCEPTION.search(line):
            self._in_traceback = False


def _python_executable() -> str | None:
    """Prefer the interpreter Thonny is configured to run scripts with."""
    from thonny import get_runner

    try:
        return get_runner().get_local_executable() or None
    except Exception:
        return None


def _current_editor():
    from thonny import get_workbench

    return get_workbench().get_editor_notebook().get_current_editor()


def _editor_path(editor) -> str | None:
    # get_filename() in Thonny 5.0, get_target_path() in newer releases.
    for getter in ("get_filename", "get_target_path"):
        try:
            path = getattr(editor, getter)()
            if path:
                return path
        except Exception:
            continue
    return None


def _view() -> StreamlitView:
    from thonny import get_workbench

    return get_workbench().get_view(_VIEW_ID)


def _post(fn) -> None:
    """Run *fn* on the Tk thread."""
    from thonny import get_workbench

    get_workbench().after(0, fn)


def _is_running() -> bool:
    proc = _state.get("proc")
    return proc is not None and proc.running


def run_streamlit() -> None:
    from thonny import get_workbench

    editor = _current_editor()
    if editor is None:
        return
    try:
        if editor.is_modified():
            editor.save_file()
    except Exception:
        pass
    script = _editor_path(editor)
    if not script:
        messagebox.showinfo("Streamlit", "Save the file before running it with Streamlit.")
        return
    if _is_running():
        stop_streamlit()

    get_workbench().show_view(_VIEW_ID, set_focus=False)
    view = _view()
    view.append(f"$ streamlit run {script}\n")

    proc = StreamlitProcess(
        on_output=lambda line: _post(lambda: view.append(line)),
        on_exit=lambda code: _post(lambda: view.append(f"[exited with code {code}]\n")),
    )
    _state["proc"] = proc
    try:
        proc.start(
            build_command(script, executable=_python_executable()),
            cwd=os.path.dirname(script) or None,
        )
    except OSError as exc:
        view.append(f"Failed to start Streamlit: {exc}\n")


def stop_streamlit() -> None:
    proc = _state.get("proc")
    if proc is not None:
        proc.stop()


def load_plugin() -> None:
    from thonny import get_workbench

    wb = get_workbench()
    wb.add_view(StreamlitView, "Streamlit", "se", visible_by_default=False)
    wb.add_command(
        "run_streamlit",
        "run",
        "Run current script with Streamlit",
        run_streamlit,
        default_sequence="<Control-F5>",
        group=40,
        image="run-current-script",
        caption="Streamlit",
        include_in_toolbar=True,
    )
    wb.add_command(
        "stop_streamlit",
        "run",
        "Stop Streamlit",
        stop_streamlit,
        tester=_is_running,
        group=40,
        image="stop",
        caption="Stop Streamlit",
        include_in_toolbar=True,
    )
    wb.bind("WorkbenchClose", lambda e: stop_streamlit(), True)
