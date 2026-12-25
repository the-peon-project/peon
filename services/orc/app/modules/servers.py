#!/usr/bin/python3
import logging
import json
import os
import re
import shutil
import sys
from pathlib import Path
import datetime
sys.path.insert(0,'/app')
from modules import client, prefix, schedule_file, settings
from modules.shell import execute_shell
from modules.plans import *

root_path = "/home/peon"
server_root_path = "{0}/servers".format(root_path)

# F2: server_uid must be exactly "<game_uid>.<warcamp>" with no path separators,
# no ".." segments, and each part a plain identifier. This is the single source of
# truth for what a server uid may look like; every fs/docker operation resolves the
# uid through _server_working_dir, which additionally asserts the resolved path
# stays under the servers root.
SERVER_UID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*\.[a-z0-9][a-z0-9_-]*$")
SERVER_UID_PART_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


class InvalidServerUidError(ValueError):
    """Raised when a server uid is malformed or would resolve outside the server root."""


def _validate_server_uid(server_uid):
    """Return True when server_uid is a strict game.warcamp shape."""
    return isinstance(server_uid, str) and bool(SERVER_UID_RE.match(server_uid))


def _validate_uid_part(part):
    """Return True when a single uid part (game_uid or warcamp) is a plain identifier."""
    return isinstance(part, str) and bool(SERVER_UID_PART_RE.match(part))


def _invalid_uid_error(server_uid):
    return {"status": "error", "info": f"Invalid server uid [{server_uid}].", "err_code": "srv.invaliduid"}


def _server_working_dir(server_uid):
    """Resolve the on-disk path for a server uid.

    F2: raises InvalidServerUidError unless the uid has the strict game.warcamp
    shape AND the resolved (realpath) path stays inside /home/peon/servers. All
    filesystem and docker-compose operations must go through this helper so a
    malformed or malicious uid can never point an operation at any other path.
    """
    if not _validate_server_uid(server_uid):
        raise InvalidServerUidError(f"Invalid server uid: {server_uid!r}")
    working_dir = os.path.realpath(os.path.join(server_root_path, *server_uid.split('.')))
    server_root_real = os.path.realpath(server_root_path)
    if working_dir != server_root_real and not working_dir.startswith(server_root_real + os.sep):
        raise InvalidServerUidError(f"Server uid {server_uid!r} resolves outside the server root")
    return working_dir


def server_get_uid(server):
    return "{0}.{1}".format(server['game_uid'], server['servername'])

def server_get_stats(server_uid):
    logging.debug("Getting stats")
    try:
        return client.containers.get("{0}{1}".format(prefix, server_uid)).stats(stream=False)
    except:
        return "Not available"

def schedule_read_from_disk():
    if (Path(schedule_file)).exists():
        with open(schedule_file, 'r') as f:
            schedule = json.load(f)
        return schedule
    else:
        return []

def server_get_server(server):
    container_type = 'unknown'
    build_version = 'unknown'
    server_full_uid = (server.name).split('.')
    server_path=f"{server_root_path}/{server_full_uid[2]}/{server_full_uid[3]}"
    try:            
        with open(f'{server_path}/config.json', 'r') as file:
            config_data = dict(json.load(file))
        description = config_data['metadata']['description']
    except:
        description = "None - Please add a description"        

    server_state = server.status
    server_config = {}
    try:
        if server.status == "running":
            container_type=execute_shell(["docker", "exec", server.name, "printenv", "CONTAINER_TYPE"])[0]
            build_version=execute_shell(["docker", "exec", server.name, "printenv", "VERSION"])[0]
            for filename in os.listdir(f"{server_path}/config/"):
                if os.path.isdir(os.path.join(f"{server_path}/config/", filename)):
                    continue
                with open(os.path.join(f"{server_path}/config/", filename), 'r') as file:
                    contents = file.read().strip()
                server_config[filename] = contents
    except:
        server_state = "UNKNOWN"
        server_config = {"state" : "OFFLINE"}
    try:
        epoch_time = None
        for item in schedule_read_from_disk():
            if item["server_uid"] == "{0}.{1}".format(server_full_uid[2], server_full_uid[3]):
                epoch_time = item["time"]
    except:
        epoch_time = None
    server = {
        'game_uid': server_full_uid[2],
        'servername': server_full_uid[3],
        'container_type': container_type,
        'build_version': build_version,
        'container_state': server.status,
        'server_state': server_state,
        'server_config': dict(server_config),
        'description': description,
        'time': epoch_time
    }
    return server

def server_check(server_uid):
    logging.debug("Checking if server exists")
    try:
        return client.containers.get("{0}{1}".format(prefix, server_uid))
    except:
        return "error"

def get_exposed_ports():
    logging.debug("Getting exposed ports for all containers")
    exposed_ports = {}
    try:
        # F10: list ALL containers (running and stopped) so the port-conflict
        # check can see port bindings held by stopped containers too.
        containers = client.containers.list(all=True)
        for container in containers:
            container_info = container.attrs
            ports = container_info['NetworkSettings']['Ports']
            exposed_ports[container.name] = ports
    except Exception as e:
        logging.error(f"Error getting exposed ports: {e}")
        return {"status": "error", "info": "Could not retrieve exposed ports.", "exception": str(e)}
    return exposed_ports

def server_port_check(server_uid):
    logging.debug("Checking if server can start")
    try:
        rootpath = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    result = {"status" : "success"}
    current_config=f"{rootpath}/docker-compose.yml"
    # Step 2: Check if the ports are currently in use
    with open(current_config, 'r') as file:
        config_data = yaml.load(file, Loader=yaml.FullLoader)
    ports = []
    for service in config_data['services']:
        try:
            ports.append(config_data['services'][service]['ports'][0].split(":")[0])
        except:
            pass
    exposed_ports = get_exposed_ports()
    # F11: fail closed -- if we cannot enumerate the currently exposed ports we
    # cannot prove this server can bind its ports, so refuse to start it.
    if isinstance(exposed_ports, dict) and exposed_ports.get("status") == "error":
        return {"status": "error", "info": "Could not verify that the server's ports are free.", "err_code": "srv.portcheck", "exception": str(exposed_ports.get("exception", ""))}
    for container in exposed_ports:
        for port in exposed_ports[container]:
            if "".join([char for char in port if char.isdigit()]) in ports:
                logging.debug(f"Server [{server_uid}] cannot start because port [{port}] is in use by [{container}]")
                try:
                    container_uid = ".".join(container.split(".")[-2:])
                except:
                    container_uid = container
                if server_uid != container_uid:
                    result =  {"status" : "error", "info" : f'Server [{container_uid}] is using one or more of the ports required by [{server_uid}]', 'err_code' : 'srv.portsused' }
                else:
                    result = {"status" : "success", "data" : "Server is already running."}
    return result

def servers_get_all():
    logging.debug("Checking existing servers")
    servers = []
    containers = client.containers.list(all=True)
    game_servers = []
    for game_server in containers:
        if prefix in game_server.name:
            game_servers.append(game_server)
    for server in game_servers:
        servers.append(server_get_server(server))
    servers = sorted( servers,key=lambda x: (x["game_uid"], x["servername"]) )
    return servers

def server_update_description(server_uid, description):
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    try:
        logging.debug(f"Updating {server_uid}'s description to [{description}]")
        config_file = f"{working_dir}/config.json"
        with open(config_file, 'r') as json_file:
            server_config = json.load(json_file)
        server_config['metadata']['description']=description
        with open(config_file, 'w') as json_file:
            json.dump(server_config, json_file, indent=4)
        return {"status" : "success"}
    except Exception as e:
        return {"status" : "error", "info" : "Could not update the desciption of the server.", "exception" : f"{e}"}

def docker_compose_do(action,server_uid):
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    container_name = f"{prefix}{server_uid}"

    try:
        if action == 'stop':
            result = execute_shell(["docker", "stop", container_name])
            return {"status": "success", "info": f"{server_uid}", "stdout": f"{result}"}

        if action == 'restart':
            result = execute_shell(["docker", "restart", container_name])
            return {"status": "success", "info": f"{server_uid}", "stdout": f"{result}"}

        # The original flow re-chowned the server tree to the in-container
        # user (1000:1000) before every compose action; keep that semantics
        # as a separate shell-free call (a chown failure still aborts the
        # action, as before).
        execute_shell(["chown", "-R", "1000:1000", "."], cwd=working_dir)
        result = execute_shell(
            ["docker", "compose", "-p", server_uid.replace('.', '_'), *action.split()],
            cwd=working_dir,
        )
        return {"status" : "success", "info" : f"{server_uid}", "stdout" : f"{result}"}
    except Exception as e:
        logging.error(f"docker_compose_do.nok. {e}")
        return {"status" : "error", "info" : f"Could not complete the requested action for [{server_uid}].", "exception" : f"{e}"}

def _directory_size_bytes(path):
    total = 0
    for root, _, files in os.walk(path):
        for filename in files:
            file_path = os.path.join(root, filename)
            try:
                total += os.path.getsize(file_path)
            except OSError:
                continue
    return total

def _resolve_largest_subdir_name(root_path):
    if not os.path.isdir(root_path):
        return None

    largest_name = None
    largest_size = -1
    for folder_name in os.listdir(root_path):
        folder_path = os.path.join(root_path, folder_name)
        if not os.path.isdir(folder_path):
            continue
        folder_size = _directory_size_bytes(folder_path)
        if folder_size > largest_size:
            largest_name = folder_name
            largest_size = folder_size

    return largest_name

def _normalized_relative_path(path_value):
    normalized = os.path.normpath(str(path_value or '').strip())
    if not normalized or normalized == '.':
        return None
    if os.path.isabs(normalized):
        return None
    if normalized.startswith('..'):
        return None
    return normalized

def _apply_environment_autopin_rules(working_dir, server_config):
    try:
        rules = server_config.get('environment_autopin', [])
        if not isinstance(rules, list) or not rules:
            return False

        environment = server_config.setdefault('environment', {})
        has_updates = False

        for rule in rules:
            if not isinstance(rule, dict):
                continue

            env_var = str(rule.get('env_var', '')).strip()
            selector = str(rule.get('selector', '')).strip().lower()
            source_path = _normalized_relative_path(rule.get('source_path'))

            if not env_var or not selector or not source_path:
                continue

            # Do not overwrite explicit user-defined values.
            configured_value = str(environment.get(env_var, '') or '').strip()
            if configured_value:
                continue

            source_root = os.path.join(working_dir, source_path)
            resolved_value = None
            if selector == 'largest_subdir':
                resolved_value = _resolve_largest_subdir_name(source_root)

            if not resolved_value:
                continue

            environment[env_var] = resolved_value
            has_updates = True
            logging.warning(
                f"Auto-pinned environment variable [{env_var}] to [{resolved_value}] "
                f"using selector [{selector}] from [{source_path}]"
            )

        if not has_updates:
            return False

        config_file = os.path.join(working_dir, 'config.json')
        backup_file = f"{config_file}.bak-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(config_file, backup_file)
        with open(config_file, 'w') as json_file:
            json.dump(server_config, json_file, indent=4)
        return True
    except Exception as e:
        logging.error(f"environment.autopin.nok. {e}")
        return False

def server_refresh_manifest(server_uid):
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    config_file = f"{working_dir}/config.json"
    try:
        with open(config_file, 'r') as json_file:
            server_config = json.load(json_file)
        _apply_environment_autopin_rules(working_dir, server_config)
        return update_build_file(server_path=working_dir, config_warcamp=server_config)
    except Exception as e:
        logging.error(f"server_refresh_manifest.nok. {e}")
        return {"status" : "error", "info" : f"Could not refresh the server manifest for [{server_uid}].", "exception" : f"{e}"}

def server_create(server_uid):
    logging.info("Creating server [{0}]".format(server_uid))
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    os.makedirs(working_dir, exist_ok=True)
    if (result := server_refresh_manifest(server_uid))['status'] != 'success': return result
    return docker_compose_do(action='create',server_uid=server_uid)

def server_update(server_uid,mode='full'):
    logging.info(f"Updating server [{server_uid}] (update type = {mode})")
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    docker_compose_do(action="stop",server_uid=server_uid)
    logging.debug(f"update mode {mode}")
    if mode == 'reinit':
        logging.debug("Reinitializing server")
        server_delete_files(server_uid,server_only=True)
    if mode in ['reinit','full','all','image','container']:
        logging.debug("Pulling docker image")
        docker_compose_do(action="pull",server_uid=server_uid)
    if mode in ['reinit','full','all','server','game']:
        logging.debug("Updating server files")
        update_flag = f"{working_dir}/actions/.update"
        if os.path.exists(update_flag):
            os.remove(update_flag)
            logging.debug(".update flag file removed successfully.")
    if (result := server_refresh_manifest(server_uid))['status'] != 'success': return result
    if (result := server_port_check(server_uid))['status'] != 'success': return result
    logging.debug("Starting server")
    return docker_compose_do(action="up -d",server_uid=server_uid)

def server_start(server_uid):
    logging.info("Starting server [{0}]".format(server_uid))
    if (result := server_refresh_manifest(server_uid))['status'] != 'success': return result
    if (result := server_port_check(server_uid))['status'] != 'success': return result
    return docker_compose_do(action="up -d",server_uid=server_uid)

def server_stop(server_uid):
    logging.info("Stopping server [{0}]".format(server_uid))
    return docker_compose_do(action="stop",server_uid=server_uid)

def server_restart(server_uid):
    logging.info("Restarting server [{0}]".format(server_uid))
    return docker_compose_do(action="restart",server_uid=server_uid)

def server_delete(server_uid):
    logging.info("Deleting server [{0}]".format(server_uid))
    return docker_compose_do(action="down",server_uid=server_uid)

def server_delete_files(server_uid,server_only=False):
    # F2: this is an intended delete of the ONE specified server's data -- it must
    # never touch any other path, so the target is resolved through the validated
    # helper and asserted to live under the servers root.
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return _invalid_uid_error(server_uid)
    try:
        if server_only:
            # Equivalent of `rm -rf {working_dir}/data/*` without a shell (no glob
            # expansion happens in argv mode, so the contents are removed directly).
            data_dir = os.path.join(working_dir, "data")
            if os.path.isdir(data_dir):
                for entry in os.listdir(data_dir):
                    entry_path = os.path.join(data_dir, entry)
                    if os.path.isdir(entry_path) and not os.path.islink(entry_path):
                        shutil.rmtree(entry_path)
                    else:
                        os.remove(entry_path)
        else:
            shutil.rmtree(working_dir)
        return {"status": "success"}
    except Exception as e:
        # Report the failure instead of swallowing it: a silently-skipped purge
        # leaks game files on a disk-constrained host while the API says success.
        logging.error(f"Could not delete files in [{working_dir}]. {e}")
        return {"status": "error", "info": f"Could not delete files for [{server_uid}]: {e}"}

def server_backup(server_uid):
    try:
        working_dir = _server_working_dir(server_uid)
    except InvalidServerUidError:
        return None
    try:
        # F8: backups live under the configured "backups" path
        # (/home/peon/backups) -- the old code wrote to a /home/peon/backup
        # directory that is never created, so the zip call failed and the
        # endpoint received None. The directory is created on demand and any
        # failure propagates (returns None) instead of being silently swallowed.
        backup_root = settings['path']['backups']
        os.makedirs(backup_root, exist_ok=True)
        zip_path = f"{backup_root}/{server_uid}-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.zip"
        execute_shell(["zip", "-r", zip_path, ".", "-x", "*data/*"], cwd=working_dir)
        return zip_path
    except Exception as e:
        logging.error(f"Could not back up [{working_dir}]. {e}")
        return None

def server_download_files(server_uid):
    try:
        return server_backup(server_uid=server_uid)
    except Exception as e:
        logging.error(f"Could not get server content for [{server_uid}]. {e}")
        return None

def servers_import():
    # Walk through the directory
    base_path = "/home/peon/servers"
    for root, dirs, files in os.walk(base_path):
        # Split the root directory into parts
        parts = root.split(os.sep)
        # Check if the length of parts is equal to the length of base_path plus 2
        # This indicates a second level folder
        if len(parts) == len(base_path.split(os.sep)) + 2:
            game_uid, warcamp = root.split('/')[-2], root.split('/')[-1]
            # F2: only import well-formed second-level server directories.
            if not _validate_server_uid(f"{game_uid}.{warcamp}"):
                logging.warning(f"[servers_import] Skipping malformed server directory [{root}]")
                continue
            docker_project = f"{game_uid}_{warcamp}"
            # Check if there is a file called `docker-compose.yml` in the root directory
            if "docker-compose.yml" in files:
                if server_check(f"{game_uid}.{warcamp}") != "error":
                    # Already has a container (registered or previously imported); nothing to do.
                    continue
                try:
                    # -f pins the compose file explicitly so the create runs
                    # against exactly this server directory (no shell `cd`).
                    execute_shell(["docker", "compose", "-p", docker_project, "-f", f"{root}/docker-compose.yml", "create"])
                except Exception as e:
                    # One broken/stale server directory must not abort the scan for every other server.
                    logging.error(f"[servers_import] Failed to create server from [{root}]. {e}")

def add_envs(env_vars, content):
    for key in content.keys():
        env_vars[key] = content[key]
    return env_vars

def file_json(path, content):
    with open(path, 'w') as f:
        json.dump(content, f)

def file_txt(path, content):
    with open(path, 'w') as f:
        f.write(content)

# MAIN - for dev purposes
if __name__ == "__main__":
    logging.basicConfig(filename='/var/log/DEV.peon.orc_actions_servers.log', filemode='a',
                        format='%(asctime)s %(thread)d [%(levelname)s] - %(message)s', level=logging.DEBUG)
    print("------------------")
    print(servers_get_all())
    print("------------------")
    print(get_exposed_ports())
    print("------------------")
    print(server_port_check('enshrouded.minesofazhul'))
    print("------------------")
