from unittest.mock import MagicMock, patch

from nara.docker.docker_manager import CONTAINER_NAME, IMAGE_NAME, DockerManager


def test_build_invokes_docker_build():
    manager = DockerManager()
    with patch("nara.docker.docker_manager.subprocess.run") as run:
        manager.build()
    args = run.call_args[0][0]
    assert args[:3] == ["docker", "build", "-t"]
    assert IMAGE_NAME in args


def test_run_creates_isolated_network_and_publishes_to_loopback():
    manager = DockerManager()
    with patch("nara.docker.docker_manager.subprocess.run") as run:
        manager.run()
    calls = [c[0][0] for c in run.call_args_list]
    assert ["docker", "rm", "-f", CONTAINER_NAME] in calls
    assert any(c[:3] == ["docker", "network", "create"] for c in calls)
    run_call = next(c for c in calls if c[:2] == ["docker", "run"])
    assert "--network" in run_call
    assert "127.0.0.1:5901:5901" in run_call
    assert "127.0.0.1:6080:6080" in run_call
    assert "127.0.0.1:8080:8080" in run_call
    assert "--cap-drop" in run_call


def test_exec_runs_inside_the_named_container():
    manager = DockerManager()
    mock_result = MagicMock(stdout="out", stderr="")
    with patch("nara.docker.docker_manager.subprocess.run", return_value=mock_result) as run:
        output = manager.exec("whoami")
    args = run.call_args[0][0]
    assert args == ["docker", "exec", CONTAINER_NAME, "bash", "-c", "whoami"]
    assert output == "out"


def test_reset_removes_then_runs():
    manager = DockerManager()
    with patch.object(manager, "run") as run_method, patch("nara.docker.docker_manager.subprocess.run") as run:
        manager.reset()
    assert run.call_args[0][0] == ["docker", "rm", "-f", CONTAINER_NAME]
    run_method.assert_called_once()


def test_is_running_true_when_inspect_reports_true():
    manager = DockerManager()
    mock_result = MagicMock(stdout="true\n")
    with patch("nara.docker.docker_manager.subprocess.run", return_value=mock_result):
        assert manager.is_running() is True


def test_is_running_false_when_container_missing():
    manager = DockerManager()
    mock_result = MagicMock(stdout="")
    with patch("nara.docker.docker_manager.subprocess.run", return_value=mock_result):
        assert manager.is_running() is False
