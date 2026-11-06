import assert from 'node:assert/strict'
import { aplicar, dhondt, estimarFlujos } from './modelos.js'

// D'Hondt: classic example 100k/80k/30k/20k, 8 seats → 4/3/1/0 (no threshold).
assert.deepEqual(dhondt({ A: 100000, B: 80000, C: 30000, D: 20000 }, 8, 0), { A: 4, B: 3, C: 1 })
// Threshold: quota = 230000/8 = 28750, 50% = 14375 → D (10000) excluded.
assert.equal(dhondt({ A: 100000, B: 90000, C: 30000, D: 10000 }, 8).D, undefined)

// Scenario keeps totals, applies alliance then swing.
const r = aplicar({ x: 60, y: 40 }, { alianzas: [{ de: 'y', a: 'x', tasa: 0.5 }] })
assert.equal(Math.round(r.x), 80); assert.equal(Math.round(r.y), 20)
const s = aplicar({ x: 50, y: 50 }, { swing: { x: 10 }, turnout: 10 })
assert.equal(Math.round(s.x + s.y), 110)
assert.ok(s.x > s.y)

// Flows: every A vote is distributed, so totals per origin are preserved.
const F = estimarFlujos({ u: { v: { a: 60, b: 40 } } }, { u: { v: { c: 70, d: 30 } } }, new Set(['a', 'b']), new Set(['c', 'd']))
assert.equal(Math.round(F['a|c'] + F['a|d']), 60)
assert.equal(Math.round(F['a|c']), 42)

console.log('modelos OK')
