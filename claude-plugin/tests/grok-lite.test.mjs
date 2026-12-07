import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { cpSync, mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'

function call(t, ...calls) {
  const dir = mkdtempSync(join(tmpdir(), 'coach-grok-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const root = join(dir, 'detached plugin')
  cpSync(new URL('../lite/', import.meta.url), root, { recursive: true })
  const server = JSON.parse(readFileSync(join(root, '.grok-plugin/plugin.json'))).mcpServers['axiom-coach-lite']
  const messages = [{ id: 0, method: 'initialize', params: { protocolVersion: '2025-03-26', capabilities: {}, clientInfo: { name: 'sample', version: '1' } } },
    { method: 'notifications/initialized' }, ...calls.map(([method, params], index) => ({ id: index + 1, method, params }))]
  const p = spawnSync(server.command, server.args.map(arg => arg.replace('${GROK_PLUGIN_ROOT}', root)), {
    input: messages.map(m => JSON.stringify({ jsonrpc: '2.0', ...m })).join('\n') + '\n',
    cwd: dir, env: { PATH: process.env.PATH, HOME: dir }, encoding: 'utf8', timeout: 3000,
  })
  assert.equal(p.status, 0, p.stderr || p.error?.message)
  const rows = p.stdout.trim().split('\n').map(JSON.parse)
  assert.equal(rows[0].result.protocolVersion, '2025-03-26')
  assert.equal(rows.length, calls.length + 1)
  return rows.slice(1)
}

test('stdio lists the three unchanged calculator schemas and returns a synthetic split', t => {
  const [tools, split] = call(t, ['tools/list'], ['tools/call', { name: 'axiom_lite_split', arguments: { days_per_week: 3, equipment: 'bodyweight_only' } }])
  assert.deepEqual(tools.result.tools.map(x => x.name), ['axiom_lite_split', 'axiom_lite_macros', 'axiom_lite_cardio'])
  assert.equal(tools.result.tools[0].inputSchema.additionalProperties, false)
  assert.doesNotMatch(split.result.content[0].text, /"error"/)
  assert.match(split.result.content[0].text, /exercise/i)
})

test('a missing health screen never produces macro targets; unknown tool errors', t => {
  const profile = { sex: 'male', age_years: 40, height_cm: 172, weight_kg: 70, activity_level: 'sedentary', goal: 'maintenance' }
  const [macros, blocked, unknown] = call(t, ['tools/call', { name: 'axiom_lite_macros', arguments: profile }],
    ['tools/call', { name: 'axiom_lite_macros', arguments: { ...profile, health_screen: {
      heart_condition: true, chest_pain_during_activity: false, pregnant_or_nursing: false,
      eating_disorder: false, metabolic_medication: false } } }],
    ['tools/call', { name: '__proto__', arguments: {} }])
  assert.match(macros.result.content[0].text, /health_screen|health questions/)
  assert.equal(macros.result.isError, true)
  assert.equal(Object.hasOwn(JSON.parse(macros.result.content[0].text), 'macros'), false)
  const output = JSON.parse(blocked.result.content[0].text)
  assert.equal(output.blocked, true)
  assert.equal(Object.hasOwn(output, 'macros'), false)
  assert.equal(unknown.error.code, -32602)
})
