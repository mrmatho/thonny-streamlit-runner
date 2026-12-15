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
