#!/bin/bash
set -euo pipefail

# ---------------------------------------------------------------------------
# PEON deployment composer.
# Generates docker-compose.yml from the fragments in ./config/docker-compose,
# updates .env, and brings the stack up. Run from the peon root (or anywhere:
# the script cd's to its own directory, so it is location-independent).
# ---------------------------------------------------------------------------

# Anchor all relative paths to the script's own directory (the peon root).
script_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$script_dir"

config_file_location="./config/docker-compose"
if [ ! -d "$config_file_location" ]; then
    echo " [x] Compose fragment directory not found: $config_file_location"
    echo "     Run this script from a valid peon checkout."
    exit 1
fi

get_compose_command() {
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

# Ensure .env exists and contains every key from .env.sample.
ensure_env_defaults() {
    local sample_file=".env.sample"
    local env_file=".env"

    if [ ! -f "$sample_file" ]; then
        echo " [x] $sample_file not found; cannot initialise $env_file."
        return 1
    fi

    if [ ! -f "$env_file" ]; then
        cp "$sample_file" "$env_file"
        return 0
    fi

    local line key
    while IFS= read -r line || [ -n "$line" ]; do
        case "$line" in
            ""|\#*) continue ;;
        esac
        key="${line%%=*}"
        if ! grep -q "^${key}=" "$env_file"; then
            printf "\n%s\n" "$line" >> "$env_file"
        fi
    done < "$sample_file"
}

# Set a single .env variable to a value, without exposing the value through
# sed substitution (no delimiter/escape issues, no literal quoting).
set_env_var() {
    local key="$1" value="$2"
    local tmp
    tmp="$(mktemp)"
    awk -v k="$key" -v v="$value" 'BEGIN{FS=OFS="="} $1==k {print k "=" v; next} {print}' .env > "$tmp"
    # Append the key if the sample file had not provided it
    if ! grep -q "^${key}=" "$tmp"; then
        printf '%s=%s\n' "$key" "$value" >> "$tmp"
    fi
    mv "$tmp" .env
}

# Generate random values for service secrets left empty in .env.
# The WebUI backend refuses to start without a real SECRET_KEY (fail-closed
# guard in backend/core/config.py), and PEON_SERVICE_KEY authenticates the
# Discord bot's service-to-service calls against the WebUI.
ensure_secret_defaults() {
    local key current
    for key in SECRET_KEY PEON_SERVICE_KEY; do
        current="$(awk -F= -v k="$key" '$1==k {print substr($0, index($0, "=")+1); exit}' .env 2>/dev/null)"
        if [ -z "$current" ]; then
            set_env_var "$key" "$(openssl rand -hex 32)"
            echo " [i] Generated a random value for ${key}"
        fi
    done
}

draw_menu_header() {
    clear
    width=$1 title=$2 heading=$3 bar_heavy="" bar_light=""                                                                  # Collect passed parameters and create empty strings
    if (($width % 2)); then width=$(($width + 1)); fi                                                                       # Make sure that width is even
    if ((${#title} % 2)); then title+=" "; fi                                                                               # Make sure that title has an even amount of characters (for formatting purposes)
    if ((${#heading} % 2)); then heading+=" "; fi                                                                           # Make sure that heading has an even amount of characters (for formatting purposes)
    title_size=${#title} heading_size=${#heading}                                                                           # Get the sizes of the title and the heading strings
    if (($width < $title_size)); then width=$title_size; fi                                                                 # If the title is bigger than the preset width, autoscale the width
    if (($width < $heading_size)); then width=$heading_size; fi                                                             # If the heading is bigger than the preset width, autoscale the width
    width=$(($width + 8))                                                                                                   # Set total menu width to include additional special characters
    for ((i = 1; i <= $width; i++)); do bar_heavy+="━"; done                                                                # Create the width of the heavy line for the box
    for ((i = 1; i <= $(($width - 4)); i++)); do bar_light+="─"; done                                                       # Create the width of the light line for the box
    mid_bar=$(sed -e "s/./┯/2" <<<$bar_heavy)                                                                               # Mid line for menu boxes. Insert first lower box anchor
    mid_bar=$(sed -e "s/./┯/$(($width - 1))" <<<$mid_bar)                                                                   # Mid line for menu boxes. Insert second lower box anchor
    title_gap=$(printf "%*s%s" $((($width - $title_size) / 2)) '' "$title")                                                 # Add whitespaces to centre the title text in the menu box
    heading_gap=$(printf "%*s%s" $((($width - $heading_size - 4) / 2)) '' "$heading")                                       # Add whitespaces to centre the heading text in the menu box
    printf "┏$bar_heavy┓\n┃$title_gap┃\n┗$mid_bar┛\n  │$heading_gap│\n  └$bar_light┘\n" # Print out menu
}

help_information() {
    echo "Usage: $0 [OPTIONS]"
    echo "  -o, --orchestrator   Enable PEON Orchestrator"
    echo "  -k, --apikey <key>   Configure custom PEON Orchestrator API key"
    echo "  -w, --webui          Enable PEON Web User Interface"
    echo "  -p, --proxy          Enable reverse proxy with automatic Let's Encrypt certificates"
    echo "  -m, --proxy-domain   Public domain for reverse proxy (e.g. server.example.com)"
    echo "  -e, --proxy-email    Email used for Let's Encrypt registration"
    echo "  -c, --cache          Enable shared download cache proxy"
    echo "  -d, --documentation  Enable PEON documentation"
    echo "  -1, --dbot <token>   Enable PEON Discord bot (token required)"
    echo "  -h, --help           Show help"
    exit 0
}

# APP START
orc=false
web=false
proxy=false
cache=false
docs=false
bot_discord=false
apikey=""
proxy_domain=""
proxy_email=""
discord_key=""
invalid="Invalid choice. Please try again.\n"
compose_command="$(get_compose_command || true)"

if [ -z "$compose_command" ]; then
    echo "Docker Compose is not available. Install either 'docker compose' or 'docker-compose'."
    exit 1
fi

if [ "$#" -eq 0 ]; then
    draw_menu_header 35 "P E O N" "RE/CONFIGURE"
    read -n 1 -p "Enable Orchestrator (orc)? [y]/n: " choice
    printf "\n"
    case "$choice" in
        y|Y|""  ) orc=true ;;
        n|N     ) orc=false ;;
        *       ) printf "$invalid"; exit 1;;
    esac
    read -rp "Set Orchestrator API key (enter for default): " apikey_input
    if [ ! -z "$apikey_input" ]; then
        apikey="$apikey_input"
    fi
    read -n 1 -p "Enable Web Managament (webui)? [y]/n: " choice
    printf "\n"
    case "$choice" in
        y|Y|""  ) web=true ;;
        n|N     ) web=false ;;
        *       ) printf "$invalid"; exit 1;;
    esac
    if [[ "$web" = "true" ]]; then
        read -n 1 -p "Enable reverse proxy with automatic Let's Encrypt certificates? [y]/n: " choice
        printf "\n"
        case "$choice" in
            y|Y|""  ) proxy=true ;;
            n|N      ) proxy=false ;;
            *        ) printf "$invalid"; exit 1;;
        esac
    fi
    if [[ "$proxy" = "true" ]]; then
        read -rp "Set reverse proxy domain (e.g. server.example.com): " proxy_domain_input
        if [ ! -z "$proxy_domain_input" ]; then
            proxy_domain="$proxy_domain_input"
        else
            echo " [x] Reverse proxy domain is required when proxy is enabled."
            exit 1
        fi
        read -rp "Set Let's Encrypt contact email: " proxy_email_input
        if [ ! -z "$proxy_email_input" ]; then
            proxy_email="$proxy_email_input"
        else
            echo " [x] Let's Encrypt email is required when proxy is enabled."
            exit 1
        fi
    fi
    read -n 1 -p "Enable shared download cache proxy? [y]/n: " choice
    printf "\n"
    case "$choice" in
        y|Y|""  ) cache=true ;;
        n|N     ) cache=false ;;
        *       ) printf "$invalid"; exit 1;;
    esac
    read -n 1 -p "Enable Development Documentation (docs)? y/[n]: " choice
    printf "\n"
    case "$choice" in
        y|Y     ) docs=true ;;
        n|N|""  ) docs=false ;;
        *       ) printf "$invalid"; exit 1;;
    esac
    read -n 1 -p "Enable Bot - Discord (bot.discord)? y/[n]: " choice
    printf "\n"
    case "$choice" in
        y|Y     ) bot_discord=true
                read -rp "Configure Discord token: " discord_bot
                if [ ! -z "$discord_bot" ]; then
                    discord_key="$discord_bot"
                else
                    echo " [x] A Discord bot Token must be provided."
                    exit 1
                fi;;
        n|N|""  ) bot_discord=false ;;
        *       ) printf "$invalid"; exit 1;;
    esac
else
    while getopts ":owpcd1:k:m:e:h-:" opt; do
        case ${opt} in
            o ) orc=true ;;
            w ) web=true ;;
            p ) proxy=true ;;
            c ) cache=true ;;
            d ) docs=true ;;
            1 )
                bot_discord=true
                discord_key="${OPTARG:-}"
                ;;
            k )
                apikey="${OPTARG:-}"
                ;;
            m )
                proxy_domain="${OPTARG:-}"
                ;;
            e )
                proxy_email="${OPTARG:-}"
                ;;
            h ) help_information; exit 0 ;;
            - )
                case ${OPTARG} in
                    orchestrator ) orc=true ;;
                    webui ) web=true ;;
                    proxy ) proxy=true ;;
                    cache ) cache=true ;;
                    documentation ) docs=true ;;
                    dbot )
                        # --dbot consumes the next argument as the token
                        if [ "$OPTIND" -gt "$#" ]; then
                            echo " [x] --dbot requires a Discord bot token argument."
                            exit 1
                        fi
                        bot_discord=true
                        discord_key="${!OPTIND}"
                        OPTIND=$((OPTIND + 1))
                        ;;
                    apikey )
                        if [ "$OPTIND" -gt "$#" ]; then
                            echo " [x] --apikey requires a value argument."
                            exit 1
                        fi
                        apikey="${!OPTIND}"
                        OPTIND=$((OPTIND + 1))
                        ;;
                    proxy-domain )
                        if [ "$OPTIND" -gt "$#" ]; then
                            echo " [x] --proxy-domain requires a value argument."
                            exit 1
                        fi
                        proxy_domain="${!OPTIND}"
                        OPTIND=$((OPTIND + 1))
                        ;;
                    proxy-email )
                        if [ "$OPTIND" -gt "$#" ]; then
                            echo " [x] --proxy-email requires a value argument."
                            exit 1
                        fi
                        proxy_email="${!OPTIND}"
                        OPTIND=$((OPTIND + 1))
                        ;;
                    help ) help_information; exit 0 ;;
                    * )
                        echo "Unknown parameter: --$OPTARG"
                        help_information
                        exit 1
                        ;;
                esac
                ;;
            * )
                echo "Unknown parameter: -$OPTARG"
                help_information
                exit 1
                ;;
        esac
    done
fi

# Validate the Discord bot token requirement in both modes.
if [[ "$bot_discord" = "true" && -z "$discord_key" ]]; then
    echo " [x] The Discord bot requires a token (interactive prompt, -1 <token>, or --dbot <token>)."
    exit 1
fi

if [[ "$proxy" = "true" && "$web" != "true" ]]; then
    echo " [x] Reverse proxy requires web UI to be enabled."
    exit 1
fi

if [[ "$proxy" = "true" && ( -z "$proxy_domain" || -z "$proxy_email" ) ]]; then
    echo " [x] --proxy requires both --proxy-domain and --proxy-email in non-interactive mode."
    exit 1
fi

# APPLCATION
new_compose="docker-compose.yml.tmp"
printf "# - AUTOMATICALLY GENERATED BY DEPLOYMENT SCRIPT-\n# - Changes here will be overwritten. - \n" > "$new_compose"
cat "$config_file_location/01_network.yml"   >> "$new_compose"
if [[ "$orc" = "true" ]]; then
    cat "$config_file_location/02_orc.yml"       >> "$new_compose"
fi
if [[ "$web" = "true" ]]; then
    cat "$config_file_location/03_webui.yml"     >> "$new_compose"
fi
if [[ "$proxy" = "true" ]]; then
    cat "$config_file_location/06_proxy.yml"     >> "$new_compose"
fi
if [[ "$cache" = "true" ]]; then
    cat "$config_file_location/04_cache.yml"     >> "$new_compose"
fi
if [[ "$docs" = "true" ]]; then
    cat "$config_file_location/05_docs.yml"      >> "$new_compose"
fi
if [[ "$bot_discord" = "true" ]]; then
    cat "$config_file_location/20_bots.yml"      >> "$new_compose"
fi
if [[ "$web" = "true" || "$cache" = "true" || "$proxy" = "true" ]]; then
    printf "\n" >> "$new_compose"
    cat <<'EOF' >> "$new_compose"
volumes:
EOF
        if [[ "$web" = "true" ]]; then
                cat <<'EOF' >> "$new_compose"
    db:
EOF
        fi
        if [[ "$cache" = "true" ]]; then
                cat <<'EOF' >> "$new_compose"
    peon-cache-squid:
EOF
        fi
        if [[ "$proxy" = "true" ]]; then
                cat <<'EOF' >> "$new_compose"
    peon-proxy-data:
    peon-proxy-config:
EOF
        fi
fi

# Warn (and require confirmation) when the new configuration removes
# services that are currently deployed, so volumes/data are never orphaned
# by surprise. We never pass --volumes to `down`, so data survives.
if [ -f docker-compose.yml ]; then
    removed_services=""
    # Extract only service names (lines inside the services: block), not volume names
    for svc in $(awk '/^services:/{ins=1; next} /^[a-z]/{ins=0} ins && /^  [a-z.]+:$/ {gsub(/:/,""); print $1}' docker-compose.yml | sort -u); do
        if ! grep -q "^  ${svc}:" "$new_compose"; then
            removed_services="${removed_services} ${svc}"
        fi
    done
    if [ -n "$removed_services" ]; then
        echo " [!] This reconfiguration removes the following services:$removed_services"
        echo "     Their containers will be stopped; named volumes and data are kept."
        read -rp " Continue? y/[n]: " confirm_remove
        if [[ "${confirm_remove,,}" != "y" ]]; then
            echo "Aborted. docker-compose.yml was not modified."
            rm -f "$new_compose"
            exit 1
        fi
    fi
fi
mv "$new_compose" docker-compose.yml
# SETTINGS
ensure_env_defaults
ensure_secret_defaults
set_env_var "PEON_CACHE_ENABLED" "$( [[ "$cache" = "true" ]] && echo true || echo false )"
if [[ "$proxy" = "true" ]]; then
    set_env_var "PEON_PROXY_ENABLED" "true"
    set_env_var "PEON_WEBUI_HOST_PORT" "8080"
    set_env_var "PEON_PROXY_DOMAIN" "$proxy_domain"
    set_env_var "PEON_PROXY_EMAIL" "$proxy_email"
else
    set_env_var "PEON_PROXY_ENABLED" "false"
    set_env_var "PEON_WEBUI_HOST_PORT" "80"
fi
if [ ! -z "$apikey" ]; then
    set_env_var "PEON_API_KEY" "$apikey"
fi
if [ ! -z "$discord_key" ]; then
    set_env_var "DISCORD_TOKEN" "$discord_key"
fi
printf "\n\n - Settings - "
# Never dump the full .env (it contains the API key and Discord token).
# Show the effective flags with secret values redacted.
mask() {
    local v="$1"
    if [ -z "$v" ]; then echo "(unset)"; else echo "${v:0:4}****"; fi
}
grep -E '^(PEON_CACHE_ENABLED|PEON_PROXY_ENABLED|PEON_WEBUI_HOST_PORT|PEON_PROXY_DOMAIN|PEON_PROXY_EMAIL)=' .env
echo "PEON_API_KEY=$(mask "$apikey")"
if [[ "$bot_discord" = "true" ]]; then
    echo "DISCORD_TOKEN=$(mask "$discord_key")"
fi
# CONFIGURE BANNER
# Idempotent /etc/motd update: only rewrite when the content actually
# differs, and never force elevated privileges.
if [ -f ./media/banner ]; then
    if [ -w /etc/motd ] || [ ! -e /etc/motd ]; then
        if ! cmp -s ./media/banner /etc/motd 2>/dev/null; then
            cat ./media/banner > /etc/motd
        fi
    elif command -v sudo >/dev/null 2>&1 && sudo -n true >/dev/null 2>&1; then
        if ! sudo cmp -s ./media/banner /etc/motd 2>/dev/null; then
            sudo tee /etc/motd >/dev/null < ./media/banner
        fi
    else
        echo " [!] Skipping /etc/motd update; elevated write access is not available."
    fi
fi
# ADD PEON ENV
# Idempotent ~/.bashrc alias: append only once, never duplicate, never fail
# the deployment if the file is not writable.
bashrc_alias_line="alias peon='docker exec -it peon.orc peon'"
if [ -f ~/.bashrc ] && ! grep -qF "$bashrc_alias_line" ~/.bashrc; then
    if [ -w ~/.bashrc ]; then
        printf '\n%s\n' "$bashrc_alias_line" >> ~/.bashrc
        echo " [i] Added peon alias to ~/.bashrc (open a new shell to use it)."
    else
        echo " [!] ~/.bashrc is not writable; the 'peon' alias was not added."
    fi
fi
# START UP APPLICATION
# Note: no --volumes flag, ever. Data volumes outlive reconfiguration.
$compose_command up --remove-orphans -d
