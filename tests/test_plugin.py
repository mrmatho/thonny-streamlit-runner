import sys
from types import SimpleNamespace
from unittest.mock import Mock

from thonnycontrib import streamlit_runner


def test_toolbar_commands_have_run_and_stop_icons(monkeypatch):
    workbench = Mock()
    monkeypatch.setitem(sys.modules, "thonny", SimpleNamespace(get_workbench=lambda: workbench))

    streamlit_runner.load_plugin()

    commands = {call.args[0]: call for call in workbench.add_command.call_args_list}
    run = commands["run_streamlit"]
    stop = commands["stop_streamlit"]
    assert run.kwargs["image"] == "run-current-script"
    assert stop.kwargs["image"] == "stop"
    assert run.kwargs["include_in_toolbar"] is True
    assert stop.kwargs["include_in_toolbar"] is True
    assert run.args[3] is streamlit_runner.run_streamlit
    assert stop.args[3] is streamlit_runner.stop_streamlit
    assert stop.kwargs["tester"] is streamlit_runner._is_running


def test_error_output_is_colored_red():
    view = streamlit_runner.StreamlitView.__new__(streamlit_runner.StreamlitView)
    view.text = Mock()
    view._in_traceback = False

    view.append("ERROR: server failed\n")

    view.text.insert.assert_called_once_with("end", "ERROR: server failed\n", "error")


def test_python_traceback_is_colored_through_exception():
    view = streamlit_runner.StreamlitView.__new__(streamlit_runner.StreamlitView)
    view.text = Mock()
    view._in_traceback = False
    traceback_lines = [
        "Traceback (most recent call last):\n",
        '  File "app.py", line 1, in <module>\n',
        "ValueError: invalid value\n",
        "Server started\n",
    ]

    for line in traceback_lines:
        view.append(line)

    assert [call.args for call in view.text.insert.call_args_list] == [
        ("end", traceback_lines[0], "error"),
        ("end", traceback_lines[1], "error"),
        ("end", traceback_lines[2], "error"),
        ("end", traceback_lines[3]),
    ]
