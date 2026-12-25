def test_get_plans_requires_auth(client):
    response = client.get("/api/v1/plans")
    assert response.status_code == 401


def test_get_plans_returns_local_plans_sorted_by_title(client, auth_headers, monkeypatch):
    from modules import api_v1
    fake_plans = [
        {"title": "Zeta Game", "game_uid": "zeta"},
        {"title": "Alpha Game", "game_uid": "alpha"},
    ]
    monkeypatch.setattr(api_v1, "get_plans_local", lambda config_peon: sorted(fake_plans, key=lambda p: p["title"]))
    response = client.get("/api/v1/plans", headers=auth_headers)
    assert response.status_code == 200
    titles = [p["title"] for p in response.json()]
    assert titles == ["Alpha Game", "Zeta Game"]


def test_get_plans_404s_when_local_plans_missing(client, auth_headers, monkeypatch):
    from modules import api_v1
    monkeypatch.setattr(api_v1, "get_plans_local", lambda config_peon: None)
    response = client.get("/api/v1/plans", headers=auth_headers)
    assert response.status_code == 404


def test_get_plan_returns_required_settings(client, auth_headers, monkeypatch):
    from modules import api_v1
    monkeypatch.setattr(
        api_v1, "get_all_required_settings",
        lambda config_peon, game_uid: {"SERVER_NAME": "", "description": f"A PEON game server for {game_uid}."},
    )
    response = client.get("/api/v1/plan/ark", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["description"] == "A PEON game server for ark."


def test_get_plan_404s_for_unknown_game(client, auth_headers, monkeypatch):
    from modules import api_v1
    monkeypatch.setattr(api_v1, "get_all_required_settings", lambda config_peon, game_uid: None)
    response = client.get("/api/v1/plan/does-not-exist", headers=auth_headers)
    assert response.status_code == 404


def test_put_plans_404s_when_local_plans_missing(client, auth_headers, monkeypatch):
    from modules import api_v1
    monkeypatch.setattr(api_v1, "get_plans_local", lambda config_peon: None)
    monkeypatch.setattr(api_v1, "update_latest_plans_from_repository", lambda: {"status": "success"})
    response = client.put("/api/v1/plans", headers=auth_headers)
    assert response.status_code == 404


def test_put_plans_happy_path(client, auth_headers, monkeypatch):
    from modules import api_v1
    fake_plans = [{"title": "Ark", "game_uid": "ark"}]
    monkeypatch.setattr(api_v1, "get_plans_local", lambda config_peon: fake_plans)
    monkeypatch.setattr(api_v1, "update_latest_plans_from_repository", lambda: {"status": "success"})
    response = client.put("/api/v1/plans", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == {"new_recipies": {}}


def test_update_build_file_dollar_escaping_conventions(tmp_path, monkeypatch):
    """Env values reach compose with '$' neutralised for BOTH recipe
    conventions: '$$'-pre-escaped values pass through untouched (deployed-orc
    convention), bare '$' references get escaped (naive convention)."""
    from modules import plans

    servers_root = tmp_path / "servers"
    server_path = servers_root / "testgame" / "test"
    server_path.mkdir(parents=True)
    monkeypatch.setitem(plans.settings, "path", {"servers": str(servers_root)})
    monkeypatch.setenv("HOST_DIR", str(tmp_path / "host"))
    monkeypatch.delenv("PEON_CACHE_ENABLED", raising=False)

    config = {
        "metadata": {
            "container_name": "peon.warcamp.testgame.test",
            "hostname": "peon.warcamp.testgame",
            "image": "umlatt/steamcmd",
        },
        "ports": [{"PORT": ["27015", "tcp/udp"]}],
        "environment": {
            "BARE_REF": "$MAP",            # convention (b): escape it
            "PRE_ESCAPED_REF": "$$MAP",    # convention (a): leave untouched
            "PLAIN": "hello world",
        },
        "volumes": {"~!/user": "/home/steam/data"},
    }
    result = plans.update_build_file(str(server_path), config)
    assert result["status"] == "success"
    env = result["manifest"]["services"]["server"]["environment"]
    env_map = dict(entry.split("=", 1) for entry in env)
    assert env_map["BARE_REF"] == "$$MAP"
    assert env_map["PRE_ESCAPED_REF"] == "$$MAP"
    assert env_map["PLAIN"] == "hello world"
    # the manifest on disk carries the same escaped values compose will read
    on_disk = (server_path / "docker-compose.yml").read_text()
    assert "BARE_REF=$$MAP" in on_disk
    assert "PRE_ESCAPED_REF=$$MAP" in on_disk
