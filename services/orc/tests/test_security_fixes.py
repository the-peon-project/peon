# Regression tests for the full-sweep code-review fixes (F1, F2, F3, F6, F8,
# F9, F16, F17, F18) in services/orc.
import socket
from datetime import datetime
from unittest.mock import MagicMock


# ---------------------------------------------------------------- F1: shell
def test_execute_shell_runs_argv_without_a_shell(monkeypatch):
    from modules import shell

    executed = {}

    def fake_check_output(argv, **kwargs):
        executed["argv"] = argv
        executed["kwargs"] = kwargs
        return b"ok\n"

    monkeypatch.setattr(shell.subprocess, "check_output", fake_check_output)
    out = shell.execute_shell(["echo", "a && rm -rf / ; $(reboot)"])
    assert out == ["ok"]
    # The metacharacter string must stay a single literal argument.
    assert executed["argv"] == ["echo", "a && rm -rf / ; $(reboot)"]
    assert executed["kwargs"].get("shell") in (None, False)


# ----------------------------------------------------------------- F2: uid
def test_server_uid_validation_rejects_traversal_and_malformed():
    from modules import servers

    for uid in [
        "../../etc", "..", ".", "ark", "ark..", "ark/warcamp", "ark..warcamp",
        "ark.warcamp..", "ark.warcamp/", "/abs/path", "", None, "ark.-warcamp",
        "ark.wa rcamp",
    ]:
        assert not servers._validate_server_uid(uid), f"{uid!r} must be rejected"
    assert servers._validate_server_uid("ark.warcamp1")
    assert servers._validate_server_uid("enshrouded.minesofazhul")


def test_server_delete_with_traversal_uid_refuses(monkeypatch):
    """F2: destroy must never execute anything for a malformed uid."""
    from modules import servers

    def boom(*a, **k):
        raise AssertionError("no shell execution may happen for a malformed uid")

    monkeypatch.setattr(servers, "execute_shell", boom)
    monkeypatch.setattr(servers.shutil, "rmtree", boom)
    result = servers.server_delete("../../etc")
    assert result["status"] == "error"
    assert result.get("err_code") == "srv.invaliduid"


def test_server_delete_files_with_traversal_uid_refuses(monkeypatch):
    from modules import servers

    def boom(*a, **k):
        raise AssertionError("no fs operation may happen for a malformed uid")

    monkeypatch.setattr(servers, "execute_shell", boom)
    monkeypatch.setattr(servers.shutil, "rmtree", boom)
    result = servers.server_delete_files("..")
    assert result["status"] == "error"
    assert result.get("err_code") == "srv.invaliduid"


def test_put_server_rejects_dotdot_uid(client, auth_headers):
    response = client.put("/api/v1/server/start/ark..warcamp", headers=auth_headers, json={})
    assert response.status_code == 400
    assert "Invalid server uid" in response.json()["detail"]["info"]


def test_delete_destroy_rejects_traversal_uid(client, auth_headers, fake_docker_client, monkeypatch):
    """F2: a DELETE/destroy with a malformed uid must fail, not delete."""
    from modules import servers

    def boom(*a, **k):
        raise AssertionError("no shell/fs execution may happen for a malformed uid")

    monkeypatch.setattr(servers, "execute_shell", boom)
    monkeypatch.setattr(servers.shutil, "rmtree", boom)
    response = client.request("DELETE", "/api/v1/server/destroy/ark..warcamp", headers=auth_headers, json={})
    assert response.status_code == 500
    assert "Invalid server uid" in response.json()["detail"]["info"]


# ----------------------------------------------------------------- F3: auth
def test_authorization_fails_closed_without_configured_key(monkeypatch):
    from modules import security

    monkeypatch.delenv("API_KEY", raising=False)
    assert security.authorized({"X-Api-Key": "anything"}) is False
    assert security.authorized({}) is False


def test_authorization_accepts_only_the_configured_key(monkeypatch):
    from modules import security

    monkeypatch.setenv("API_KEY", "s3cret-key")
    assert security.authorized({"X-Api-Key": "s3cret-key"}) is True
    assert security.authorized({"X-Api-Key": "old-hardcoded-default"}) is False  # old hardcoded default must not work
    assert security.authorized({"X-Api-Key": "wrong"}) is False


# ------------------------------------------------------- F6: schedule file
def test_schedule_add_event_roundtrip(tmp_path, monkeypatch):
    from modules import scheduler

    monkeypatch.setattr(scheduler, "schedule_file", str(tmp_path / "schedule.json"))
    assert scheduler.schedule_add_event("ark.warcamp1", 1700000000, "stop")["status"] == "success"
    assert scheduler.schedule_add_event("ark.warcamp2", 1700000001, "start")["status"] == "success"
    schedule = scheduler.schedule_read_from_disk()
    assert len(schedule) == 2
    assert schedule[0] == {"server_uid": "ark.warcamp1", "time": 1700000000, "action": "stop"}


def test_schedule_write_is_atomic_no_tmp_left_behind(tmp_path, monkeypatch):
    from modules import scheduler

    monkeypatch.setattr(scheduler, "schedule_file", str(tmp_path / "schedule.json"))
    scheduler.schedule_write_to_disk([{"server_uid": "a.b", "time": 1, "action": "stop"}])
    assert list(tmp_path.glob("*.tmp.*")) == []


# ----------------------------------------------------- F8/F9: save endpoint
def test_get_server_save_returns_500_when_backup_fails(client, auth_headers, fake_docker_client, monkeypatch):
    from modules import api_v1

    fake_docker_client.containers.get.return_value = MagicMock()
    monkeypatch.setattr(api_v1, "server_download_files", lambda uid: None)
    response = client.get("/api/v1/server/save/ark.warcamp1", headers=auth_headers)
    assert response.status_code == 500
    assert response.json()["detail"]["status"] == "error"


# ------------------------------------------------------- F16: interval input
def test_add_delta_rejects_invalid_interval_inputs():
    from modules import scheduler

    for bad in ["foo", "", "5x9", None, "1 0m"]:
        result = scheduler.add_delta(datetime.now(), bad)
        assert "error" in result, f"{bad!r} must be rejected"


def test_add_delta_accepts_valid_interval():
    from modules import scheduler

    result = scheduler.add_delta(datetime.now(), "5m")
    assert "response" in result


# ------------------------------------------------- F17: sensitive env vars
def test_get_all_required_settings_hides_all_sensitive_vars(tmp_path, monkeypatch):
    from modules import plans

    plan = {
        "metadata": {"description": ""},
        "environment": {
            "SERVER_NAME": None,
            "STEAM_ID": "730",
            "STEAM_GSLT": None,
            "STEAM_PASSWORD": None,
        },
    }
    monkeypatch.setattr(plans, "get_local_plan_definition", lambda path: plan)
    settings_data = plans.get_all_required_settings({"path": {"plans": str(tmp_path)}}, "csgo")
    assert settings_data is not None
    assert "SERVER_NAME" in settings_data
    for sensitive in ("STEAM_ID", "STEAM_GSLT", "STEAM_PASSWORD"):
        assert sensitive not in settings_data, f"{sensitive} must not be exposed to clients"


def test_sensitive_env_var_lists_are_consistent():
    from modules import plans

    assert plans.SENSITIVE_ENV_VARS == ("STEAM_ID", "STEAM_GSLT", "STEAM_PASSWORD")
    assert plans.STEAM_MANAGED_VARS == ("STEAM_ID",)


# ------------------------------------------------------- F18: port check
def test_port_available_detects_bound_port_and_bad_values():
    import modules.plans as plans

    held = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    held.bind(("0.0.0.0", 0))
    held.listen(1)
    busy_port = held.getsockname()[1]
    try:
        assert plans._port_available(busy_port, "tcp") is False
        assert plans._port_available("not-a-port", "tcp") is False
        assert plans._port_available(999999, "tcp") is False
        assert plans._port_available(-1, "tcp") is False
    finally:
        held.close()


def test_identify_available_port_group_reports_busy_group(tmp_path, monkeypatch):
    import modules.plans as plans

    held = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    held.bind(("0.0.0.0", 0))
    held.listen(1)
    busy_port = held.getsockname()[1]
    try:
        plan_def = {"ports": [[{"PORT_GAME": [str(busy_port), "tcp"]}]]}
        monkeypatch.setattr(plans, "get_local_plan_definition", lambda path: plan_def)
        result = plans.identify_available_port_group({"path": {"servers": str(tmp_path)}}, "ark", "wc")
        assert result["status"] == "error"
        assert str(busy_port) in result["info"]
    finally:
        held.close()
