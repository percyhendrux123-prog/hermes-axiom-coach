// The two guards of the stdio server (claude-plugin/lite/hooks/lite_mcp.mjs) that need raw input.
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

const SERVER = fileURLToPath(new URL('../lite/hooks/lite_mcp.mjs', import.meta.url))
const run = (input) => spawnSync(process.execPath, [SERVER], { input, encoding: 'utf8', timeout: 10000 })

test('nothing is listed or called before initialize', () => {
  const p = run('{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n')
  assert.equal(p.status, 0, p.stderr)
  assert.equal(JSON.parse(p.stdout).error.code, -32002)
})

test('a line over 128 KiB ends the process without an answer', () => {
  const ping = (pad) => JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'ping', params: { pad } }) + '\n'
  assert.deepEqual(JSON.parse(run(ping('x')).stdout).result, {})
  const big = run(ping('x'.repeat(128 * 1024)))
  assert.equal(big.status, 1)
  assert.equal(big.stdout, '')
})
