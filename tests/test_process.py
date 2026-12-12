import sys
import time

from thonnycontrib.streamlit_runner.process import StreamlitProcess, build_command


def test_build_command_defaults():
    assert build_command("app.py", executable="py") == ["py", "-m", "streamlit", "run", "app.py"]


def test_build_command_port_and_args():
    cmd = build_command("app.py", executable="py", port=8600, extra_args=["--server.headless", "true"])
    assert cmd[5:] == ["--server.port", "8600", "--server.headless", "true"]


def _wait(pred, timeout=5):
    end = time.time() + timeout
    while time.time() < end and not pred():
        time.sleep(0.02)
    return pred()


def test_streams_output_and_reports_exit():
    lines, codes = [], []
    p = StreamlitProcess(lines.append, codes.append)
    p.start([sys.executable, "-c", "print('hello')"])
    assert _wait(lambda: codes)
    assert lines == ["hello\n"] and codes == [0]


def test_stop_terminates_process():
    codes = []
    p = StreamlitProcess(lambda _l: None, codes.append)
    p.start([sys.executable, "-c", "import time; time.sleep(60)"])
    assert p.running
    p.stop()
    assert not p.running
    assert _wait(lambda: codes)
