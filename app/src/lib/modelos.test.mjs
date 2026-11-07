import assert from 'node:assert/strict'
import { aplicar, dhondt, estimarFlujos, inferenciaEcologica, backtestSwing } from './modelos.js'

// D'Hondt: classic example 100k/80k/30k/20k, 8 seats → 4/3/1/0 (no threshold).
assert.deepEqual(dhondt({ A: 100000, B: 80000, C: 30000, D: 20000 }, 8, 0), { A: 4, B: 3, C: 1 })
// Threshold: quota = 230000/8 = 28750, 50% = 14375 → D (10000) excluded.
assert.equal(dhondt({ A: 100000, B: 90000, C: 30000, D: 10000 }, 8).D, undefined)
// Blank votes raise the quota; if nobody passes, every list competes.
assert.deepEqual(dhondt({ A: 50, B: 49 }, 2, 0.5, 100), { A: 2 })
assert.deepEqual(dhondt({ A: 10, B: 9 }, 2, 0.5, 100), { A: 1, B: 1 })

// Scenario keeps totals, applies alliance then swing.
const r = aplicar({ x: 60, y: 40 }, { alianzas: [{ de: 'y', a: 'x', tasa: 0.5 }] })
assert.equal(Math.round(r.x), 80); assert.equal(Math.round(r.y), 20)
// Two alliances of 50% from one family give away all of it, never more; a rate of 250% is capped at 100%.
const r2 = aplicar({ x: 60, y: 40, z: 0 }, { alianzas: [{ de: 'y', a: 'x', tasa: 0.5 }, { de: 'y', a: 'z', tasa: 0.5 }] })
assert.deepEqual([r2.x, r2.y, r2.z].map(Math.round), [80, 0, 20])
assert.equal(Math.round(aplicar({ x: 60, y: 40 }, { alianzas: [{ de: 'y', a: 'x', tasa: 2.5 }] }).x), 100)
const s = aplicar({ x: 50, y: 50 }, { swing: { x: 10 }, turnout: 10 })
assert.equal(Math.round(s.x + s.y), 110)
// +10 points means +10 points (it used to be diluted to +4.5 by renormalising).
assert.equal(Math.round(s.x / 1.1), 60)
const s3 = aplicar({ x: 50, y: 30, z: 20 }, { swing: { x: -10 } }) // y and z absorb +10 in proportion 3:2
assert.deepEqual([s3.x, s3.y, s3.z].map(Math.round), [40, 36, 24])

// Flows: every A vote is distributed, so totals per origin are preserved.
const F = estimarFlujos({ u: { v: { a: 60, b: 40 } } }, { u: { v: { c: 70, d: 30 } } }, new Set(['a', 'b']), new Set(['c', 'd']))
assert.equal(Math.round(F['a|c'] + F['a|d']), 60)
assert.equal(Math.round(F['a|c']), 42)

// Ecological inference recovers a known transfer matrix from heterogeneous units (a: 90% → c; b: 20% → c),
// where the proportional method returns the mixture; Duncan–Davis bounds contain the truth.
const UA = {}, UB = {}
for (let k = 0; k < 40; k++) {
  const a = 100 + 20 * k, b = 900 - 20 * k
  UA[k] = { v: { a, b } }; UB[k] = { v: { c: 0.9 * a + 0.2 * b, d: 0.1 * a + 0.8 * b } }
}
const top = [new Set(['a', 'b']), new Set(['c', 'd'])]
const ei = inferenciaEcologica(UA, UB, ...top)
assert.ok(Math.abs(ei.beta.a.c - 0.9) < 0.02 && Math.abs(ei.beta.b.c - 0.2) < 0.02, JSON.stringify(ei.beta))
assert.ok(Math.abs(ei.F['a|c'] / ei.TA.a - 0.9) < 0.02)
const truth = 0.9 * ei.TA.a
assert.ok(ei.cotas['a|c'][0] <= truth && truth <= ei.cotas['a|c'][1])
assert.ok(ei.desajuste < 0.01 && ei.cobertura === 1 && ei.unidades === 40)
const P = estimarFlujos(UA, UB, ...top)
assert.ok(Math.abs(P['a|c'] / ei.TA.a - 0.9) > 0.15) // the naive method is far off here
// Every A vote is placed, as in the baseline.
assert.ok(Math.abs(Object.entries(ei.F).filter(([k]) => k.startsWith('a|')).reduce((t, [, v]) => t + v, 0) - ei.TA.a) < 1)

// Self-flow (A → A) reproduces both margins exactly (IPF iterates until the rows converge, not a fixed 100 passes).
const self = inferenciaEcologica(UA, UA, top[0], top[0])
for (const i of ['a', 'b']) for (const side of [0, 1]) {
  const t = Object.entries(self.F).filter(([k]) => k.split('|')[side] === i).reduce((s, [, v]) => s + v, 0)
  assert.ok(Math.abs(t - self.TA[i]) < 0.01, `${i} ${side} ${t} ${self.TA[i]}`)
}

// Backtest: a perfectly uniform swing has zero error and better than "no change".
const b = backtestSwing({ m1: { x: 60, y: 40 }, m2: { x: 30, y: 70 } }, { m1: { x: 65, y: 35 }, m2: { x: 35, y: 65 } })
assert.ok(b.mae < 1e-9 && b.maeSinSwing > 4.9 && b.aciertoGanador === 1)

console.log('modelos OK')
