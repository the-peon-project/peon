#!/usr/bin/python3
import fcntl
import logging
import time, threading
import os
from pathlib import Path
import json
import re
from datetime import datetime
from dateutil.relativedelta import relativedelta
from modules import schedule_file
from modules.servers import server_start, server_stop, server_restart, servers_get_all

interval = 30 # Seconds


class _ScheduleFileLock:
    """F6: exclusive lock serializing read-modify-write cycles on schedule.json.

    The scheduler tick thread and the HTTP request threads both mutate the same
    file; without a lock a concurrent read-modify-write can drop events or
    leave a torn JSON document. The flock also covers multiple worker
    processes, not just threads within one process.
    """

    def __init__(self):
        self._lock_path = f"{schedule_file}.lock"
        self._fh = None

    def __enter__(self):
        os.makedirs(os.path.dirname(self._lock_path), exist_ok=True)
        self._fh = open(self._lock_path, "a+")
        fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc_info):
        try:
            fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
        finally:
            self._fh.close()
            self._fh = None
        return False


def schedule_read_from_disk():
    if (Path(schedule_file)).exists():
        with open(schedule_file, 'r') as f:
            schedule = json.load(f)
        return schedule
    else:
        return []

def schedule_write_to_disk(schedule):
    # Write to a temp file and atomically replace, so a crash mid-write can
    # never leave schedule.json truncated/torn (F6).
    tmp_path = f"{schedule_file}.tmp.{os.getpid()}"
    with open(tmp_path, 'w') as json_file:
        json.dump(schedule, json_file)
    os.replace(tmp_path, schedule_file)

def schedule_add_event(server_uid, epoch_time, action="stop"):
    try:
        with _ScheduleFileLock():
            schedule=schedule_read_from_disk()
            schedule.append(dict({
                "server_uid" : server_uid,
                "time" : epoch_time,
                "action" : action
            }))
            schedule_write_to_disk(schedule)
        return { "status" : "success", "response" : "Added scheduled event." }
    except Exception as e:
        logging.error(f"schedule_add_event.nok. {e}")
        return { "error" : f"An error occured when scheduling the [{action}] event." }

def add_delta(start_time,interval):
    # F16: validate the interval up front. The old code indexed findall()
    # results directly, so any non-matching input (e.g. "foo", None) raised an
    # uncaught IndexError.
    if not isinstance(interval, str) or not re.match(r"^\d+\w$", interval):
        return { "error" : "Invalid time interval. Expected a number followed by a single unit, e.g. 5m." }
    data = (re.findall(r'(\d+)(\w)', interval))[0]
    multiplier=int(data[0])
    granularity=data[1]
    if granularity.lower() == "d":
        event_time = start_time + relativedelta(days=multiplier)
    elif granularity.lower() == "h":
        event_time = start_time + relativedelta(hours=multiplier)
    elif granularity.lower() == "m":
        event_time = start_time + relativedelta(minutes=multiplier)
    elif granularity.lower() == "s":
        event_time = start_time + relativedelta(seconds=multiplier)
    else:
        return { "error": "Invalid time interval. Options are (d)ays,(h)ours,(m)inutes,(s)econds. e.g. 5h" }
    return { "response" : event_time }

def schedule_add_timeout_event(server_uid, interval, action="stop"):
    now = datetime.today()
    result = add_delta(now,interval)
    if "response" in result:
        epoch_time = int(time.mktime(result["response"].timetuple()))
        return schedule_add_event(server_uid, epoch_time, action)
    else: return result

def scheduler_change_event(list_index, epoch_time):
    try:
        with _ScheduleFileLock():
            schedule=schedule_read_from_disk()
            schedule[list_index]["time"] = epoch_time
            schedule_write_to_disk(schedule)
    except IndexError:
        return { "error" : f"Invalid schedule entry index [{list_index}]." }
    except Exception as e:
        logging.error(f"scheduler_change_event.nok. {e}")
        return { "error" : "Could not change the scheduled event." }
    return { "response" : "Changed scheduled date/time." }

def scheduler_delete_event(list_index):
    try:
        with _ScheduleFileLock():
            schedule=schedule_read_from_disk()
            del schedule[list_index]
            schedule_write_to_disk(schedule)
    except IndexError:
        return { "error" : f"Invalid schedule entry index [{list_index}]." }
    except Exception as e:
        logging.error(f"scheduler_delete_event.nok. {e}")
        return { "error" : "Could not remove the scheduled event." }
    return { "response" : "Removed scheduled event." }

def filter_schedule(schedule, servers):
    server_lookup = {
        f"{server['game_uid']}.{server['servername']}": server
        for server in servers
    }
    filtered_schedule = []
    for entry in schedule:
        try:
            server_uid = entry["server_uid"]
            action = entry["action"]
        except (TypeError, KeyError):
            # F16: a malformed entry must not take the whole tick down.
            logging.warning(f"[filter_schedule] Dropping malformed schedule entry: {entry}")
            continue
        if server_uid not in server_lookup:
            continue
        server = server_lookup[server_uid]
        container_state = server.get("container_state", "")
        if action == "stop" and container_state == "exited":
            continue
        if action == "start" and container_state == "running":
            continue
        filtered_schedule.append(entry)
    return filtered_schedule

def _scheduler_tick_once():
    now = int(time.mktime(datetime.today().timetuple()))
    due_actions = []
    # F6: the whole read -> decide -> write cycle happens under the lock.
    # F16: servers_get_all() is a docker call; run it outside the lock.
    servers = servers_get_all()
    with _ScheduleFileLock():
        schedule = schedule_read_from_disk()
        filtered = filter_schedule(schedule, servers)
        schedule_changed = schedule != filtered
        kept_schedule = []
        for item in filtered:
            try:
                is_due = int(item["time"]) <= now
            except (KeyError, TypeError, ValueError):
                logging.warning(f"[scheduler_tick] Dropping malformed schedule entry: {item}")
                schedule_changed = True
                continue
            if is_due:
                due_actions.append(item)
                schedule_changed = True  # Drop actioned event from list (only save 'to come' events)
            else:
                kept_schedule.append(dict(item))
        if schedule_changed:
            schedule_write_to_disk(kept_schedule)
    for item in due_actions:
        try:
            if item["action"] == "start":
                server_start(item["server_uid"])
            elif item["action"] == "stop":
                server_stop(item["server_uid"])
            elif item["action"] == "restart":
                server_restart(item["server_uid"])
        except Exception as e:
            logging.error(f"[scheduler_tick] Failed to run [{item['action']}] for [{item.get('server_uid')}]: {e}")

def scheduler_tick():
    # F16: a tick error must never kill the loop. The body is guarded and the
    # next tick is always (re)scheduled, even when this one failed.
    try:
        _scheduler_tick_once()
    except Exception as e:
        logging.error(f"[scheduler_tick] Unexpected error in scheduler tick: {e}")
    threading.Timer(interval, scheduler_tick).start()

def scheduler_remove_exisiting_stop(server_uid):
    # F6: this is also a read-modify-write cycle on schedule.json.
    with _ScheduleFileLock():
        schedules = schedule_read_from_disk()
        new_schedule = []
        for item in schedules:
            if item["server_uid"] == server_uid and item["action"] == "stop":
                logging.debug(f"Removing {item} from schedule.")
            else:
                new_schedule.append(item)
        schedule_write_to_disk(new_schedule)

def scheduler_stop_request(server_uid,args):
    result = { "response" : "NOW" }
    if "interval" in args and args["interval"] != None:
        scheduler_remove_exisiting_stop(server_uid)
        result = schedule_add_timeout_event(server_uid,args["interval"])
    if "epoch_time" in args and args["epoch_time"] != None:
        if re.search("^[0-9]{10}$", str(args["epoch_time"])): # Check that it appears to be a valid Epoch number
            scheduler_remove_exisiting_stop(server_uid)
            result = schedule_add_event(server_uid,args["epoch_time"])
        else:
            result = { "error" : "Non-epoch time value provided for scheduler" }
    return result

if __name__ == "__main__":
    output = schedule_add_timeout_event("vrising.countjugular", interval="2m", action="start")
    print (output)
