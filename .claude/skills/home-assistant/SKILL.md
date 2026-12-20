---
name: home-assistant
description: Work on the owner's live Home Assistant hub (Penguin Frog) through its REST and WebSocket APIs. Use when asked to add or rename lights and devices, set areas, build or change a dashboard, create automations, scripts or helpers, expose entities to voice, test a voice sentence, read the hub's logs, or check what is on the hub.
---

# Home Assistant on the hub

The hub runs Home Assistant OS. You reach it from this computer over the home network, with two shell variables the owner keeps in their shell profile:

| Variable | Holds |
| --- | --- |
| `HA_HUB_HOST` | The hub's address. It serves on port 80, so no port is needed. Base URL: `http://${HA_HUB_HOST}` |
| `HA_ADMIN_TOKEN` | A long-lived access token for an admin user |

If a Bash call says they are unset, run the command through `zsh -ic '...'`, which loads the profile. If they are still missing, ask the owner. Don't look for the values anywhere else.

## Keep the values private

- Never print, echo or log the token or the hub's address, and never write them into a file in this repository (it is public). Use the helpers below: they pass the token to `curl` on stdin.
- Strip addresses from output you show: `| sed -E 's/([0-9]{1,3}\.){3}[0-9]{1,3}/<ip>/g'`.
- Docs and examples use `${HA_HUB_HOST}` and `${HA_ADMIN_TOKEN}`, never real values. See "Variables in shell commands" in `CLAUDE.md`.

## The two helpers

Both live next to this file. Call them by full path, from `.claude/skills/home-assistant/` at the repository root.

```sh
.claude/skills/home-assistant/ha.sh /api/states
.claude/skills/home-assistant/ha.sh /api/services/light/turn_on -X POST -d '{"entity_id": "light.tv_lamp"}'
node .claude/skills/home-assistant/ws.mjs '{"type": "config/area_registry/list"}' '{"type": "lovelace/dashboards/list"}'
```

- `ha.sh <path> [curl options]`: REST. Sends JSON. Pipe the reply into `python3 -c` to pick out fields: `/api/states` alone is large.
- `ws.mjs <command> [...]`: WebSocket. Leave out `id`; it adds them. It prints one JSON array of results in order, with `{"error": ...}` in place of a failed command. Python here has no WebSocket library, so use this (Node 22's built-in WebSocket).

Write long JSON bodies to a file in the scratchpad and pass `-d @file.json`, which also avoids quoting trouble.

## Which API does what

Registries, helpers, dashboards and voice settings are WebSocket only. Everything else is REST.

| Task | Call |
| --- | --- |
| Version, state (`RUNNING`), loaded components | REST `GET /api/config` |
| States: all, or one entity | REST `GET /api/states`, `GET /api/states/<entity_id>` |
| Run an action (`light.turn_on`, `homeassistant.restart`) | REST `POST /api/services/<domain>/<service>`. Add `?return_response` for actions that return data, such as `shell_command` |
| Render a template | REST `POST /api/template` with `{"template": "..."}` |
| History | REST `GET /api/history/period/<ISO start>?end_time=<ISO end>&filter_entity_id=<ids>` |
| Integrations already added (config entries) | REST `GET /api/config/config_entries/entry`, add `?domain=<domain>` |
| Add an integration (config flow) | REST `POST /api/config/config_entries/flow` with `{"handler": "<domain>"}`, then `POST /api/config/config_entries/flow/<flow_id>` with each step's fields. `DELETE` the same path to cancel |
| Change an integration's options | Same, under `/api/config/config_entries/options/flow`, with `{"handler": "<entry_id>"}` |
| Devices the hub has discovered but not added | WS `config_entries/flow/progress` |
| Integrations that can be added | REST `GET /api/config/config_entries/flow_handlers?type=integration` |
| Devices, entities, areas | WS `config/device_registry/list`, `config/entity_registry/list`, `config/area_registry/list` (and `/create`) |
| Rename a device, set its area | WS `config/device_registry/update` with `device_id`, `name_by_user`, `area_id` |
| Rename an entity ID, set its area, hide it | WS `config/entity_registry/update` with `entity_id`, `new_entity_id`, `area_id`, `hidden_by` (`"user"` or `null`) |
| Remove a stale entity | WS `config/entity_registry/remove` with `entity_id` |
| Helpers (`input_number`, `input_boolean`, ...) | WS `input_number/list`, `input_number/create`, and the same for each helper type |
| Automations and scripts made in the UI | REST `GET`/`POST`/`DELETE /api/config/automation/config/<id>` and `/api/config/script/config/<id>`. POST the whole config as JSON. It reloads by itself |
| Dashboards | WS `lovelace/dashboards/list`, `lovelace/dashboards/create` (`url_path`, `title`, `icon`, `show_in_sidebar`, `require_admin`), `lovelace/dashboards/update` and `/delete` (`dashboard_id`) |
| A dashboard's views and cards | WS `lovelace/config` with `url_path`, `lovelace/config/save` with `url_path` and the whole `config`. Leave `url_path` out for the default dashboard |
| Which entities voice can use | WS `homeassistant/expose_entity/list`, `homeassistant/expose_entity` with `assistants: ["conversation"]`, `entity_ids`, `should_expose` |
| Test a voice sentence without running it | WS `conversation/agent/homeassistant/debug` with `language: "en"`, `sentences: [...]`, and the satellite's `device_id` so "the lights" means its area |
| Run a voice sentence for real | REST `POST /api/conversation/process` with `{"text": "...", "language": "en"}`. This performs the action |
| Voice pipelines | WS `assist_pipeline/pipeline/list` |
| Check the configuration | REST `POST /api/config/core/check_config`, look for `"result": "valid"` |
| Home Assistant's log | REST `GET /api/hassio/core/logs?lines=600` with `-H 'Accept: text/plain'`. Strip colors with `sed -E 's/\x1b\[[0-9;]*m//g'` |
| An app's (add-on's) log | REST `GET /api/hassio/addons/<slug>/logs`. Find the slug with WS `supervisor/api`, `{"endpoint": "/addons", "method": "get"}` |
| Debug logging for one integration, until restart | WS `logger/integration_log_level` with `integration`, `level: "DEBUG"`, `persistence: "none"`. Set `level: "NOTSET"` after |

## Recipes

### Add lights

1. Look first: WS `config_entries/flow/progress` for discovered devices, `/api/states` for `light.` entities that already exist.
2. If the integration offers the device, finish its flow. Otherwise start one by handler. Read each reply's `type`, `step_id`, `data_schema` and `errors` before sending the next step, and stop on `type: "abort"` to report the `reason`.
3. Give each new device a name and area with `config/device_registry/update`, then its entity a matching ID with `config/entity_registry/update` and `new_entity_id`.
4. Check voice: `homeassistant/expose_entity/list`, then a few sentences through `conversation/agent/homeassistant/debug`. Use names in Penguin Frog's style if the owner asks for suggestions.
5. To group bulbs as one light, use the `group` config flow: start it, send `{"next_step_id": "light"}`, then `{"name": "...", "entities": [...], "hide_members": true}`. Hidden members are not exposed to voice; expose them again if each bulb should answer by name.

### Build or change a dashboard

1. List dashboards and read the one to change with `lovelace/config`. Save a copy to the scratchpad before changing it.
2. A new dashboard needs a `url_path` with a hyphen in it (`frame-control`, not `frame`). Create it, then save its config.
3. `lovelace/config/save` replaces the whole config: read, change, write back. Never save a partial config.
4. Only use entity IDs that exist in `/api/states`. Cards from the Marketplace need their resource installed first; prefer built-in cards (`tile`, `entities`, `button`, `markdown`, `history-graph`) unless the owner asks.
5. An empty or auto-generated default dashboard answers `lovelace/config` with `config_not_found`. Saving to it takes it over from the auto-generated one, so ask first.

### Change something that needs a restart

1. Run `check_config`. Don't restart unless it says `valid`.
2. Tell the owner you are restarting, then `POST /api/services/homeassistant/restart`.
3. Wait about 20 seconds, then poll `/api/config` every few seconds until `state` is `RUNNING`.

## Gotchas

- **The API can't edit `configuration.yaml`.** `shell_command`, `rest_command` and other YAML-only settings have to be pasted in by the owner, with the File editor app. Give them the exact block and say where it goes, then check it with `check_config` and the restart above.
- **A restart drops every open config flow.** Their `flow_id`s answer 404 afterwards. Start the flow again.
- **Flows can be slow.** Bluetooth and discovery steps can take a minute or two: use `-m 150` on that call.
- **An automation's entity ID comes from its `alias`**, not its config `id`. `id: frame_apply_change_rate` with alias "Frame: apply a new change rate" becomes `automation.frame_apply_a_new_change_rate`.
- **`/api/conversation/process` really runs the action.** Use the `debug` command to test wording.
- **Discovery takes a moment.** After a change, wait a few seconds before reading states or the registry.
- Bluetooth devices: WS `bluetooth/subscribe_advertisements` lists what the hub hears. Close the script after 20 to 30 seconds.

## Ask before

- Deleting a device, entity, integration, automation or dashboard.
- Restarting Home Assistant or rebooting the hub.
- Overwriting a dashboard or automation the owner made by hand.

Reading, adding and renaming as asked needs no extra confirmation.

## Keep the repo in step

When a change on the hub is something a step page describes (a dashboard, an automation, a helper, a light), update the page in the same session, following `CLAUDE.md`. Say plainly what was done on the hub and what was only written down. The hub's own entity IDs and names are fine in docs; addresses, tokens and device MAC addresses are not.

## References

- [REST API](https://developers.home-assistant.io/docs/api/rest/)
- [WebSocket API](https://developers.home-assistant.io/docs/api/websocket/)
- Dashboard commands: `homeassistant/components/lovelace/websocket.py` and `dashboard.py` in [home-assistant/core](https://github.com/home-assistant/core/tree/dev/homeassistant/components/lovelace). Registry commands: `homeassistant/helpers/` and `homeassistant/components/config/` in the same repository. Config-flow and automation endpoints are the ones the frontend uses and are not in the API docs; read `homeassistant/components/config/` when a call fails.
