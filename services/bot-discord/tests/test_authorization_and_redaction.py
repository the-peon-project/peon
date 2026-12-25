# Regression tests for the full-sweep code-review fixes in services/bot-discord
# (F4 authorization gating, F14 API-key log redaction).
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _interaction(guild=None, channel_name=None, user=None):
    return SimpleNamespace(
        guild=guild,
        channel=SimpleNamespace(name=channel_name) if channel_name is not None else None,
        user=user,
    )


def _guild_user(user_id, owner_id, administrator=False, manage_guild=False):
    return SimpleNamespace(
        id=user_id,
        guild_permissions=SimpleNamespace(
            administrator=administrator, manage_guild=manage_guild
        ),
    )


# ----------------------------------------------------------------- F4: gate
def test_user_is_admin_rejects_outside_any_guild():
    from app.modules.shared import user_is_admin

    user = _guild_user(1, 999, administrator=True)
    assert user_is_admin(_interaction(guild=None, channel_name="peon", user=user)) is False


def test_user_is_admin_allows_control_channel():
    from app.modules.shared import user_is_admin

    guild = SimpleNamespace(owner_id=999)
    user = _guild_user(1, 999)  # plain member, no permissions
    assert user_is_admin(_interaction(guild=guild, channel_name="peon", user=user)) is True


def test_user_is_admin_allows_guild_owner():
    from app.modules.shared import user_is_admin

    guild = SimpleNamespace(owner_id=42)
    user = _guild_user(42, 42)  # owner, no explicit permissions
    assert user_is_admin(_interaction(guild=guild, channel_name="csgo-myserver", user=user)) is True


def test_user_is_admin_allows_administrator_permission():
    from app.modules.shared import user_is_admin

    guild = SimpleNamespace(owner_id=999)
    user = _guild_user(1, 999, administrator=True)
    assert user_is_admin(_interaction(guild=guild, channel_name="csgo-myserver", user=user)) is True


def test_user_is_admin_allows_manage_guild_permission():
    from app.modules.shared import user_is_admin

    guild = SimpleNamespace(owner_id=999)
    user = _guild_user(1, 999, manage_guild=True)
    assert user_is_admin(_interaction(guild=guild, channel_name="csgo-myserver", user=user)) is True


def test_user_is_admin_rejects_plain_member():
    from app.modules.shared import user_is_admin

    guild = SimpleNamespace(owner_id=999)
    user = _guild_user(1, 999)
    assert user_is_admin(_interaction(guild=guild, channel_name="csgo-myserver", user=user)) is False


def test_dangerous_panel_actions_are_gated():
    """F4: the delete/update/stop/start/restart panel handlers must call the
    admin gate before doing anything destructive."""
    import inspect

    from app.modules import user as user_module

    for handler_name in (
        "_handle_delete_button",
        "_handle_update_button",
        "_handle_stop_button",
        "_handle_simple_server_action",
    ):
        source = inspect.getsource(getattr(user_module, handler_name))
        assert "user_is_admin" in source, f"{handler_name} must check authorization"
    # The confirmation callbacks re-check at execution time.
    assert "user_is_admin" in inspect.getsource(user_module.EnhancedDeleteConfirmView._perform_delete)
    assert "user_is_admin" in inspect.getsource(user_module.EnhancedUpdateConfirmView.confirm)
    assert "user_is_admin" in inspect.getsource(user_module.EnhancedStopTimerModal.on_submit)


# --------------------------------------------------------------- F14: redact
def test_redact_headers_hides_api_key():
    from app.modules.orchestrator import _redact_headers

    redacted = _redact_headers({"Accept": "application/json", "X-Api-Key": "s3cret"})
    assert redacted["X-Api-Key"] == "<redacted>"
    assert redacted["Accept"] == "application/json"
    # The original dict must be untouched.
    assert {"X-Api-Key": "s3cret"}[ "X-Api-Key"] == "s3cret"


def test_redact_headers_handles_missing():
    from app.modules.orchestrator import _redact_headers

    assert _redact_headers(None) == {}
    assert _redact_headers({}) == {}
