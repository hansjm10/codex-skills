# Shell Desktop MCP Tool Workflows

Naming note: MCP tools use dotted names (`renderer.status`, `logs.since`, `probe.webgpuHealth`).
Codex wrappers typically map dots to underscores (for example `mcp__idle-engine-shell-desktop__renderer_status`).

## Tool Catalog

- `mcp__idle-engine-shell-desktop__health`: backend/gateway availability signal.
- `mcp__idle-engine-shell-desktop__sim_status`: current sim lifecycle and step metadata.
- `mcp__idle-engine-shell-desktop__sim_start`: start tick loop.
- `mcp__idle-engine-shell-desktop__sim_pause`: pause tick loop.
- `mcp__idle-engine-shell-desktop__sim_resume`: resume paused loop.
- `mcp__idle-engine-shell-desktop__sim_step`: advance by N steps while paused.
- `mcp__idle-engine-shell-desktop__sim_stop`: stop and dispose worker.
- `mcp__idle-engine-shell-desktop__sim_enqueue`: enqueue runtime commands deterministically.
- `mcp__idle-engine-shell-desktop__window_info`: read bounds/url/devtools state.
- `mcp__idle-engine-shell-desktop__window_resize`: set window width/height.
- `mcp__idle-engine-shell-desktop__window_devtools`: open/close/toggle devtools.
- `mcp__idle-engine-shell-desktop__window_screenshot`: capture bounded PNG bytes.
- `mcp__idle-engine-shell-desktop__input_controlEvent`: inject control event into shell control scheme.
- `mcp__idle-engine-shell-desktop__asset_list`: list compiled assets under root.
- `mcp__idle-engine-shell-desktop__asset_read`: read asset file content.
- `renderer.status`: renderer diagnostics snapshot (`#output`, error banner, renderer state).
- `logs.tail`: latest structured diagnostics logs (optional filters + bounded limit).
- `logs.since`: incremental structured diagnostics logs newer than cursor ID.
- `probe.webgpuHealth`: machine-readable WebGPU health state (`ok` | `lost` | `recovered`).

## Standard Sequences

### 1) Deterministic Regression Snapshot

1. `health`
2. `sim_status`
3. `sim_start` (if not running)
4. `sim_pause`
5. `sim_step` with `steps: 120`
6. `window_resize` (e.g. `1280x720`)
7. `window_screenshot`
8. `sim_status`

### 2) Runtime Debug Triage

1. `health`
2. `window_info`
3. `window_devtools` with `action: "open"`
4. `sim_status`
5. If running: `sim_pause` then `sim_step` with `steps: 1`
6. `window_screenshot`

### 3) Content Inspection + Exercise

1. `asset_list` with path + bounded `maxEntries`
2. `asset_read` with discovered file path + bounded `maxBytes`
3. `sim_enqueue` with targeted runtime command(s)
4. `sim_step` (paused flow) or `sim_resume` (live flow)
5. `sim_status`

### 4) Diagnostics Triage (Renderer/WebGPU)

1. `health`
2. `renderer.status`
3. `logs.tail` with filters (example: `source=renderer`, `subsystem=webgpu`, `severity=error`)
4. `probe.webgpuHealth`
5. If sim state is relevant: `sim_status` and optional `sim_pause` + `sim_step` before recapturing logs/probe

### 5) Incremental Recovery Polling

1. `logs.tail` with scenario filters and capture `nextCursor`
2. Trigger action (input event, enqueue command, or pause/step)
3. `logs.since` with prior cursor and same filters
4. `probe.webgpuHealth`
5. Record new cursor for subsequent polling

## Parameter Notes

- `sim_step.steps`: omit for default single-step; set integer for deterministic batches.
- `sim_enqueue.commands`: each command must be an object (not a string). Minimum accepted shape is `{ type: string }`.
- `sim_enqueue` example:

```json
{
  "commands": [
    {
      "type": "TEST_COMMAND",
      "payload": { "source": "mcp" },
      "priority": 1
    }
  ]
}
```
- `window_devtools.action`: use `open`, `close`, or `toggle`.
- After `window_devtools`, call `window_info` to confirm `devToolsOpen` changed.
- Headless caveat: some environments report success for `window_devtools` while `devToolsOpen` remains `false`.
- `window_resize`: always pass both `width` and `height` integers.
- `input_controlEvent`: always pass `intent` and `phase`; add `value`/`metadata` only if needed.
- `input_controlEvent` example:

```json
{
  "intent": "collect",
  "phase": "start",
  "value": 1,
  "metadata": { "source": "mcp-skill-test" }
}
```
- `asset_list.path`: relative path from compiled assets root.
- `asset_read.maxBytes`: cap reads to avoid oversized payloads.
- `logs.tail.limit`: integer 1..1000 (defaults to 100).
- `logs.tail` filters: `source` in `main|renderer`; `severity` in `debug|info|warn|error`; `subsystem` must be non-empty.
- `logs.since.cursor`: required integer >= 0; response includes `nextCursor` for follow-up polling.
- `probe.webgpuHealth`: use for assertions; prefer this over parsing human-readable logs.

## Startup Commands (Repo)

- Direct headless shell with MCP:
  - `pnpm shell:desktop:headless`
- Gateway + backend split:
  - `pnpm shell:desktop:mcp:gateway`
  - `pnpm shell:desktop:headless:gateway-backend`
- Smoke test:
  - `pnpm shell:desktop:mcp:smoke`

## Failure Handling

- If `health` reports backend down in gateway mode, start backend and retry.
- If screenshot is blank or stale, capture `sim_status`, then pause/step and recapture.
- If an asset path fails, re-list parent directory and select an existing path.
- If diagnostics logs are noisy, tighten `source/subsystem/severity` filters before expanding scope.
- If WebGPU appears unstable, pair `probe.webgpuHealth` with `logs.since` cursor polling to separate transient loss from persistent failure.

## Full Surface Validation Checklist

Use this checklist for periodic MCP coverage sweeps:

1. `health` -> smoke test.
2. Baseline snapshot: `sim_status`, `window_info`, `renderer.status`, `probe.webgpuHealth`.
3. Window tools: `window.resize`, `window.screenshot`, `window.devtools`, then `window.info`.
4. Sim/input tools: `input.controlEvent`, `sim.pause`, `sim.step`, `sim.enqueue`, `sim.resume`, `sim.stop`, `sim.start`, `sim.status`.
5. Asset tools: `asset.list` (root and recursive), `asset.read` on a discovered file.
6. Diagnostics tools: `logs.tail` and `logs.since` with a tracked cursor.
7. Restore expected defaults (window size + sim running state) and recapture baseline.
