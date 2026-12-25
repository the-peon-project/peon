#!/bin/bash
set -u

STD='\033[0;0;39m'
RED_HL='\033[0;41;30m'
GREEN_HL='\033[0;42;30m'
BLUE='\033[0;34m'
RED='\033[0;31m'
GREEN='\033[0;32m'
ORANGE='\033[0;33m'
menu_size=35
app_name="P E O N - C L I"

# Resolve the peon installation root from the CLI config file.
# Returns 0 on success, 1 if the path cannot be resolved.
require_rootpath() {
    local config_file="$1"
    if [[ ! -f "$config_file" || ! -s "$config_file" ]]; then
        echo "PEON-CLI is not configured."
        echo "Expected a peon installation path in: $config_file"
        return 1
    fi
    rootpath="$(head -n 1 "$config_file" | tr -d '[:space:]')"
    if [[ -z "$rootpath" || ! -d "$rootpath" ]]; then
        echo " [x] PEON installation path '$rootpath' (from $config_file) does not exist."
        echo "     Remove $config_file and re-run to reconfigure."
        return 1
    fi
    rootpath="$(cd "$rootpath" && pwd)"
    return 0
}

pause() {
    printf "\n"
    read -rp "Press [Enter] key to continue..." _
}

# Detect a working docker compose command. Prefers the modern
# 'docker compose' (v2) plugin, falls back to legacy docker-compose (v1).
# Prints the command on stdout; returns 1 if neither is available.
detect_compose_command() {
    if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
        echo "docker compose"
        return 0
    fi
    if command -v docker-compose >/dev/null 2>&1; then
        echo "docker-compose"
        return 0
    fi
    return 1
}

# Run a compose command using whichever compose implementation is
# installed. The project directory is PEON_COMPOSE_DIR if set, otherwise
# the current working directory — peon infrastructure actions set
# PEON_COMPOSE_DIR to $rootpath, game server actions rely on the caller
# already being in the server's directory (which holds its compose file).
compose_run() {
    local compose_cmd
    if ! compose_cmd="$(detect_compose_command)"; then
        echo " [x] No docker compose command found (neither 'docker compose' nor 'docker-compose')."
        return 1
    fi
    local project_dir="${PEON_COMPOSE_DIR:-$PWD}"
    (cd "$project_dir" && $compose_cmd "$@")
}

# Interactive container selector shared by the whiptail-based helpers.
# Prints the chosen container name on stdout; returns 1 if cancelled/empty.
select_container_whiptail() {
    local prompt="$1"
    local line selected exit_status
    local containers
    containers="$(docker ps --format '{{.Names}}\t{{.State}}' | sort)"
    if [[ -z "$containers" ]]; then
        echo "No running containers found." >&2
        return 1
    fi
    if ! command -v whiptail >/dev/null 2>&1; then
        echo " [!] whiptail is not installed (optional TUI). Falling back to plain list." >&2
        echo "Running containers:" >&2
        echo "$containers" >&2
        read -rp "Enter container name: " selected
    else
        selected=""
        while [[ -z "$selected" ]]; do
            selected="$(whiptail --title "Select a container" --menu "$prompt" 20 60 10 $containers 3>&1 1>&2 2>&3)"
            exit_status=$?
            if [[ $exit_status -eq 1 ]]; then
                echo "No container selected. Exiting..." >&2
                return 1
            elif [[ $exit_status -eq 255 ]]; then
                echo "Cancelled. Exiting..." >&2
                return 1
            elif ! docker ps -q --filter "name=$selected" >/dev/null 2>&1; then
                echo "Container not found. Please try again." >&2
                sleep 2
                selected=""
            fi
        done
    fi
    echo "$selected"
}

# Guarded container exec: refuses names that are not known running
# containers, so a typo cannot become an arbitrary docker exec target.
safe_docker_exec() {
    local container="$1"
    shift
    if ! docker ps -aq --filter "name=^${container}$" | grep -q .; then
        echo " [x] Container '$container' not found." >&2
        return 1
    fi
    docker exec -it "$@" "$container" bash
}

draw_menu_header() {
    local width="$1" title="$2" heading="$3" bar_heavy="" bar_light=""
    local title_size heading_size i
    if ((${#title} % 2)); then title+=" "; fi
    if ((${#heading} % 2)); then heading+=" "; fi
    title_size=${#title} heading_size=${#heading}
    if (($width < $title_size)); then width=$title_size; fi
    if (($width < $heading_size)); then width=$heading_size; fi
    if (($width % 2)); then width=$((width + 1)); fi
    width=$((width + 8))
    for ((i = 1; i <= $width; i++)); do bar_heavy+="━"; done
    for ((i = 1; i <= $((width - 4)); i++)); do bar_light+="─"; done
    local mid_bar
    mid_bar=$(sed -e "s/./┯/2" <<<"$bar_heavy")
    mid_bar=$(sed -e "s/./┯/$((width - 1))" <<<"$mid_bar")
    local title_gap heading_gap
    title_gap=$(printf "%*s%s" $((($width - $title_size) / 2)) '' "$title")
    heading_gap=$(printf "%*s%s" $((($width - $heading_size - 4) / 2)) '' "$heading")
    printf "┏$bar_heavy┓\n┃$title_gap┃\n┗$mid_bar┛\n  │$heading_gap│\n  └$bar_light┘\n"
}

centre_align_to_menu() {
    local width="$1" text="$2"
    local text_size spaces=""
    text_size=${#text}
    if (($width % 2)); then width=$((width + 1)); fi
    if (($width > $text_size)); then
        width=$((width + 8))
        spaces=$(printf "%*s%s" $((($width - $text_size) / 2)) '' "$text")
    else
        spaces="$text"
    fi
    echo "$spaces"
}

list_all_containers() {
    local result
    while :; do
        draw_menu_header "$menu_size" "$app_name" "A L L   C O N T A I N E R S"
        docker ps -a --format "{{.Names}}\t{{.State}}" | sort | awk -F '\t' '{if ($2 == "exited") {$2 = "\033[31mexited\033[0m"} else if ($2 == "running") {$2 = "\033[32mrunning\033[0m"}; print $1 "\t" $2}' | column -t -s $'\t'

        result=""
        read -rn 1 -t 5 result || true
    done
}
