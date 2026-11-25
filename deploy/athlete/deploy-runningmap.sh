#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
umask 077

command_pattern='^deploy ([0-9a-f]{40}) (sha256:[0-9a-f]{64}) ([[:alnum:]-]+(\[bot\])?)$'
if [[ ! ${SSH_ORIGINAL_COMMAND:-} =~ $command_pattern ]]; then
    echo 'Expected a Running Map revision and GHCR digest.' >&2
    exit 2
fi
revision=${BASH_REMATCH[1]}
digest=${BASH_REMATCH[2]}
actor=${BASH_REMATCH[3]}
image="ghcr.io/vaserv/runningmap@$digest"
root=/srv/runningmap

exec 9>"$root/.deploy.lock"
flock -w 120 9
previous=$(readlink -f "$root/current")
if [[ "$previous" != "$root/releases/"* || ! -f "$previous/.env" ]]; then
    echo 'The current Running Map release is missing.' >&2
    exit 1
fi

registry_config=$(mktemp -d)
trap 'rm -rf -- "$registry_config"' EXIT
docker --config "$registry_config" login ghcr.io --username "$actor" --password-stdin
docker --config "$registry_config" pull "$image"
image_revision=$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$image")
if [[ "$image_revision" != "$revision" ]]; then
    echo 'The pulled image revision does not match the tested commit.' >&2
    exit 1
fi

release=$(mktemp -d "$root/releases/${revision:0:12}-${digest:7:12}.XXXXXX")
install -D -m 0644 "$previous/compose.production.yml" "$release/compose.production.yml"
install -D -m 0644 "$previous/deploy/providers/default.conf" "$release/deploy/providers/default.conf"
awk '!/^[[:space:]]*(export[[:space:]]+)?RUNNINGMAP_IMAGE[[:space:]]*=/' "$previous/.env" > "$release/.env"
printf '\nRUNNINGMAP_IMAGE=%s\n' "$image" >> "$release/.env"

start_app() {
    docker compose --env-file "$1/.env" -f "$1/compose.production.yml" \
        up -d --no-deps --no-build --pull never --wait --wait-timeout 60 runningmap
}

check_public_health() {
    curl --fail --silent --show-error --retry 3 --retry-all-errors --max-time 5 \
        https://runningmap.athlete.rghf.nl/api/health >/dev/null
}

if start_app "$release" && check_public_health; then
    ln -sfn "$previous" "$root/previous"
    ln -sfn "$release" "$root/current"
    printf 'Running Map deployed at revision %s\n' "$revision"
else
    echo 'Deployment failed. Restoring the previous Running Map release.' >&2
    if ! start_app "$previous" || ! check_public_health; then
        echo 'The restored release failed verification. Check Running Map on Athlete.' >&2
    fi
    exit 1
fi
