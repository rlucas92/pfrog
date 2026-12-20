#!/bin/sh
# Calls the hub's REST API: ha.sh <path> [curl options...]
# The token goes to curl on stdin, so it never shows in the command line or the process list.
# Example: ha.sh /api/services/light/turn_on -X POST -d '{"entity_id": "light.tv_lamp"}'
: "${HA_HUB_HOST:?HA_HUB_HOST is not set}" "${HA_ADMIN_TOKEN:?HA_ADMIN_TOKEN is not set}"
path=$1; shift
printf 'header = "Authorization: Bearer %s"\n' "$HA_ADMIN_TOKEN" |
  curl -sS -m 60 -K - -H 'Content-Type: application/json' "$@" "http://${HA_HUB_HOST}${path}"
