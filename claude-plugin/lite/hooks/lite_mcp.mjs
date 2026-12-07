// Minimal local MCP stdio adapter for the existing pure calculators.
import { once } from 'node:events'
import { guard, isPlainObject } from './engines/common.js'
import { split } from './engines/split.js'
import { macros } from './engines/macros.js'
import { cardio } from './engines/cardio.js'
import { SPLIT_TOOL, MACROS_TOOL, CARDIO_TOOL } from './engines/schemas.js'

const tools = [SPLIT_TOOL, MACROS_TOOL, CARDIO_TOOL]
const handlers = new Map(tools.map((tool, i) => [tool.name, [split, macros, cardio][i]]))
const versions = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05']
let initialized = false
const error = (code, message) => ({ error: { code, message } })

function request({ method, params }) {
  if (method === 'initialize') {
    if (!isPlainObject(params) || typeof params.protocolVersion !== 'string') return error(-32602, 'Invalid initialization')
    initialized = true
    const protocolVersion = versions.includes(params.protocolVersion) ? params.protocolVersion : versions[0]
    return { result: { protocolVersion, capabilities: { tools: {} }, serverInfo: { name: 'axiom-coach-lite', version: '0.1.0' } } }
  }
  if (method === 'ping') return { result: {} }
  if (!initialized) return error(-32002, 'Initialize the session first')
  if (method === 'tools/list') return { result: { tools } }
  if (method !== 'tools/call') return error(-32601, 'Method not found')
  if (!isPlainObject(params) || !handlers.has(params.name) ||
      (params.arguments !== undefined && !isPlainObject(params.arguments))) return error(-32602, 'Unknown tool or invalid arguments')
  let result, isError = false
  try {
    result = guard(handlers.get(params.name), params.arguments)
    isError = Object.hasOwn(JSON.parse(result), 'error')
  } catch {
    result = '{"error":"Calculator failed; no result was produced. Do not work out numbers another way."}'
    isError = true
  }
  return { result: { content: [{ type: 'text', text: result }], isError } }
}

async function handle(line) {
  let response, id = null
  try {
    const row = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(line))
    if (!isPlainObject(row) || row.jsonrpc !== '2.0' || typeof row.method !== 'string') response = error(-32600, 'Invalid request')
    else if (!Object.hasOwn(row, 'id')) return
    else if (typeof row.id !== 'number' && typeof row.id !== 'string') response = error(-32600, 'Invalid request id')
    else { id = row.id; response = request(row) }
  } catch { response = error(-32700, 'Invalid JSON') }
  if (!process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, ...response }) + '\n')) await once(process.stdout, 'drain')
}

// Read newline-delimited frames with a hard byte cap before decoding.
const MAX = 128 * 1024
let line = Buffer.alloc(0)
for await (const chunk of process.stdin) {
  let start = 0
  for (let i = 0; i <= chunk.length; i++) {
    if (i !== chunk.length && chunk[i] !== 10) continue
    if (line.length + i - start > MAX) {
      process.exitCode = 1
      process.stdin.destroy()
      break
    }
    line = Buffer.concat([line, chunk.subarray(start, i)])
    if (i < chunk.length) { await handle(line); line = Buffer.alloc(0) }
    start = i + 1
  }
  if (process.exitCode) break
}
