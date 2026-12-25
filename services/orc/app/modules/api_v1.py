#!/usr/bin/python3
import asyncio
import logging
import os
import shutil
from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from modules import prefix, settings
from .peon import get_warcamp_name
from .servers import *
from .servers import _validate_uid_part
from .plans import *
from .security import *
from .scheduler import *
router = APIRouter()


def _require_authorized(request: Request) -> None:
    if not authorized(request.headers):
        raise HTTPException(status_code=401, detail="Not authorized")


async def _request_payload(request: Request) -> dict[str, Any]:
    try:
        payload = await request.json()
        if isinstance(payload, dict):
            return payload
    except Exception:
        pass
    return {}


def _error_body(info: str) -> dict[str, str]:
    """Consistent error envelope (F9) for non-HTTP error payloads."""
    return {"status": "error", "info": info}


def _container_started_epoch(container) -> int | None:
    """Return container start time as epoch seconds when available."""
    try:
        started_at = container.attrs.get("State", {}).get("StartedAt")
        if not started_at or started_at.startswith("0001-01-01"):
            return None
        return int(datetime.fromisoformat(started_at.replace("Z", "+00:00")).timestamp())
    except Exception:
        return None


def _server_logs_payload(server_uid: str, lines: int = 200, session_only: bool = True) -> dict[str, Any]:
    """Return logs payload for a server container."""
    try:
        container = client.containers.get(f"{prefix}{server_uid}")
    except Exception:
        raise HTTPException(status_code=404, detail=f"Server container not found for [{server_uid}]")

    try:
        tail_lines = max(1, min(lines, 2000))
        log_kwargs: dict[str, Any] = {
            "tail": tail_lines,
            "timestamps": False,
            "stdout": True,
            "stderr": True,
        }

        if session_only:
            started_epoch = _container_started_epoch(container)
            if started_epoch:
                log_kwargs["since"] = started_epoch

        raw_logs = container.logs(**log_kwargs)
        decoded_logs = raw_logs.decode("utf-8", errors="replace") if raw_logs else ""

        return {
            "server_uid": server_uid,
            "container_state": container.status,
            "session_only": session_only,
            "lines": tail_lines,
            "logs": decoded_logs.splitlines(),
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Failed to fetch server logs for [{server_uid}]. {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch server logs: {e}")


@router.get("/orchestrator")
def get_orchestrator(request: Request):
    logging.info("APIv1 [GET] Orchestrator")
    _require_authorized(request)
    # F9: this cannot raise -- the dead try/except that mapped a guaranteed
    # success path onto a 404 has been removed.
    return {"version": os.environ.get("VERSION", "-.-.-")}


@router.get("/server/{action}/{server_uid}")
def get_server(action: str, server_uid: str, request: Request):
    # sync def: FastAPI runs this in a worker thread pool, so the blocking
    # docker/fs work below does not stall the event loop (F5).
    logging.info(f"APIv1 [GET] Server <{server_uid}>")
    _require_authorized(request)

    try:
        container = client.containers.get(f"{prefix}{server_uid}")
    except Exception:
        # F9: the container genuinely does not exist -> 404.
        raise HTTPException(
            status_code=404,
            detail=_error_body(f"Server [{server_uid}] was not found."),
        )

    try:
        if action == "logs":
            try:
                lines = int(request.query_params.get("lines", 200))
            except Exception:
                lines = 200
            session_raw = str(request.query_params.get("session_only", "true")).strip().lower()
            session_only = session_raw not in {"0", "false", "no", "off"}
            return _server_logs_payload(server_uid=server_uid, lines=lines, session_only=session_only)

        server = server_get_server(container)
        if action == "stats":
            server["stats"] = server_get_stats(server_uid)
        elif action == "save":
            file_path = server_download_files(server_uid)
            # F8: a failed backup yields None (or a missing file) -- surface a
            # precise 500 instead of building a FileResponse on a None path.
            if not file_path or not os.path.isfile(file_path):
                raise HTTPException(
                    status_code=500,
                    detail=_error_body("There was an issue creating the server backup."),
                )
            return FileResponse(path=file_path, filename=os.path.basename(file_path))
        return server
    except HTTPException:
        raise
    except Exception as e:
        # F9: an internal failure is a 500, not a 404.
        logging.error(f"Failed to get server information. {e}")
        raise HTTPException(
            status_code=500,
            detail=_error_body("There was an issue getting the server."),
        )


def _server_put_result(action: str, server_uid: str, args: dict[str, Any]) -> tuple[int, Any]:
    """Blocking PUT /server/<action>/<uid> logic, run off the event loop (F5).

    Returns (http_status_code, body). Kept as a plain sync function so the
    endpoint can dispatch it to a worker thread.
    """
    clean_on_fail = False
    server_uid_parts = server_uid.split('.')
    args['game_uid'] = server_uid_parts[0]

    if len(server_uid_parts) < 2:
        if 'create' not in action:
            return 400, {
                "status": "error",
                "info": f"For the requested action [{action}] a warcamp name is required. You only provided [{server_uid}]",
            }
        args['warcamp'] = get_warcamp_name()
        server_uid = f"{args['game_uid']}.{args['warcamp']}"
    else:
        args['warcamp'] = server_uid_parts[1]

    # F2: every part must be a plain identifier, otherwise the derived
    # server_path (used for create/copy/rmtree) could escape the servers root.
    if not all(_validate_uid_part(part) for part in server_uid.split('.')):
        return 400, _error_body(f"Invalid server uid [{server_uid}].")

    args['server_path'] = f"{settings['path']['servers']}/{args['game_uid']}/{args['warcamp']}"

    result: dict[str, Any] = {"status": "success"}

    if action == "create":
        logging.debug("create.01. Check if there are preloaded server files.")
        if not os.path.isdir(args['server_path']):
            clean_on_fail = True
        logging.debug("create.02. Trigger [create_new_warcamp] with with settings.")
        result = create_new_warcamp(config_peon=settings, user_settings=args)
        if 'success' in result['status']:
            if args.get('start_later'):
                logging.info("create.03. Server created successfully. No-start flag set.")
                return 200, {
                    "status": "success",
                    "info": f"The server files for [{args['warcamp']}] were created, but the server was not started, in accordance with the provided settings.",
                }
            logging.debug("create.03. Server created successfully.")
            action = 'start'

    if action == "update":
        mode = args.get('mode', 'full')
        logging.debug("update.01. Running update sequence.")
        result = server_update(server_uid, mode.lower())
        if result['status'] != "success":
            return 400, result
        return 200, result

    if action == "start":
        logging.debug("start.01. Check and configure server shutdown time.")
        result = scheduler_stop_request(server_uid, args)
        if "response" not in result:
            return 400, result
        logging.debug("start.02. Trigger the startup of the server.")
        result = server_start(server_uid)
    elif action == "stop":
        logging.debug("stop.01. Check if automated shutdown is being requested server shutdown time.")
        result = scheduler_stop_request(server_uid, args)
        if "response" in result and result["response"] == "NOW":
            logging.debug("[stop][02] Triggering server shutdown.")
            scheduler_remove_exisiting_stop(server_uid)
            result = server_stop(server_uid)
    elif action == "restart":
        logging.debug("restart.01. Restarting server.")
        result = server_restart(server_uid)
    elif action == "description":
        try:
            logging.debug("description.01. Updating the server description.")
            result = server_update_description(server_uid=server_uid, description=args["description"])
        except Exception:
            return 400, {"status": "error", "info": "The description argument was incorrectly provided."}
    elif action == "skip":
        logging.debug("skip.01. Skip additional actions requested.")
    else:
        return 404, {"status": "error", "info": result.get('info', f"Unsupported action [{action}].")}

    if "success" in result["status"]:
        # F5: the old code slept 0.5s (blocking the event loop) hoping the
        # container had registered by now. The status snapshot is best-effort:
        # if the container is not (yet) visible we return the action result.
        logging.debug("Fetching the status of the server.")
        try:
            server = server_get_server(client.containers.get(f"{prefix}{server_uid}"))
            return 200, server
        except Exception:
            return 200, result

    if clean_on_fail:
        if args.get('noclean'):
            logging.info("Do not clean on failure flag was set.")
        else:
            logging.warning(f"Removing server {server_uid} folder from filesystem.")
            shutil.rmtree(args['server_path'], ignore_errors=True)
    return 400, result


@router.put("/server/{action}/{server_uid}")
async def put_server(action: str, server_uid: str, request: Request):
    logging.info(f"APIv1 [PUT] server <{action}> <{server_uid}>")
    _require_authorized(request)

    args = await _request_payload(request)

    # F5: the action performs blocking shell/docker/fs work -- run it in a
    # worker thread so the event loop is never stalled.
    status_code, body = await asyncio.to_thread(_server_put_result, action, server_uid, args)
    if status_code != 200:
        raise HTTPException(status_code=status_code, detail=body)
    return body


@router.delete("/server/{action}/{server_uid}")
async def delete_server(action: str, server_uid: str, request: Request):
    logging.info(f"APIv1 [DEL] server <{action}> <{server_uid}>")
    _require_authorized(request)

    args = await _request_payload(request)
    note = ""
    if action not in ["destroy", "eradicate"]:
        raise HTTPException(status_code=404, detail={"error": f"Incorrect action [{action}] provided"})

    # The destroy action is an intended, explicit delete of exactly the server
    # identified by {server_uid}. Validation in servers._server_working_dir
    # guarantees no other path/container can be targeted (F2).
    if action in ("destroy", "eradicate"):
        logging.debug("Removing the server container environment.")
        result = await asyncio.to_thread(server_delete, server_uid)  # F5: blocking docker work off the loop
        if 'success' not in result['status']:
            raise HTTPException(
                status_code=500,  # F9: an internal failure is a 500, not a 404
                detail={
                    "status": "error",
                    "info": result.get('info') or f"Failed to remove the server [{server_uid}]",
                    "exception": f"{result.get('exception', '')}",
                },
            )
        note = f"Server {server_uid} was removed. "

    if args.get("eradicate") or action == "eradicate":
        logging.debug("Removing the server & user data from the filesystem.")
        purge = await asyncio.to_thread(server_delete_files, server_uid)  # F5: blocking fs work off the loop
        # server_delete_files reports failures instead of swallowing them: a
        # failed purge leaves game files on disk, so surface it honestly
        # (F9: an internal failure is a 500).
        if isinstance(purge, dict) and "success" not in purge.get("status", ""):
            raise HTTPException(
                status_code=500,
                detail={
                    "status": "error",
                    "info": f"The server was removed, but purging its files failed: {purge.get('info', 'unknown error')}",
                },
            )
        note = note + f"All files for {server_uid} have been purged."
    return {"status": "success", "info": note}


@router.get("/servers")
def get_servers(request: Request):
    logging.info("APIv1 [GET] servers - list all servers")
    _require_authorized(request)
    return servers_get_all()


@router.put("/servers")
def put_servers(request: Request):
    logging.info("APIv1 [PUT] servers - import")
    _require_authorized(request)
    servers_import()
    return servers_get_all()


@router.get("/plans")
def get_plans(request: Request):
    logging.info("APIv1 [GET] plans")
    _require_authorized(request)
    if plans := get_plans_local(config_peon=settings):
        return plans
    raise HTTPException(status_code=404, detail="There was an issue getting the local plans list.")


@router.put("/plans")
def put_plans(request: Request):
    logging.info("APIv1 [PUT] plans <update>")
    _require_authorized(request)

    old_plans = get_plans_local(settings) or []
    result = update_latest_plans_from_repository()
    if 'success' not in result['status']:
        raise HTTPException(status_code=404, detail=result)

    new_plans = get_plans_local(settings)
    if new_plans is None:
        raise HTTPException(status_code=404, detail={"status": "error", "info": "There was an issue getting the local plans list."})
    differences = {}
    for new_dict in new_plans:
        game_uid = new_dict['game_uid']
        found = False
        for old_dict in old_plans:
            if old_dict['game_uid'] == game_uid:
                found = True
                break
        if not found:
            differences[game_uid] = new_dict
    configure_plan_permissions()
    return {"new_recipies": differences}


@router.get("/plan/{game_uid}")
def get_plan(game_uid: str, request: Request):
    logging.info(f"APIv1 [GET] plans <{game_uid}>")
    _require_authorized(request)

    if settings_data := get_all_required_settings(config_peon=settings, game_uid=game_uid):
        return settings_data
    raise HTTPException(status_code=404, detail=f"Could not get the settings for [{game_uid}]")
