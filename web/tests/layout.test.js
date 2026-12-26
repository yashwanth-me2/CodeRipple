import assert from 'node:assert/strict'
import { test } from 'node:test'
import { layout } from '../src/layout.js'

const ripple = {
  methods: [{ name: 'A.changed', step: 0 }, { name: 'B.caller', step: 1 }],
  test_classes: [{ name: 'ATest', count: 3 }, { name: 'BTest', count: 1 }],
  arrows: [['A.changed', 'B.caller'], ['A.changed', 'ATest'], ['B.caller', 'BTest'], ['B.caller', 'A.changed']],
}

test('changed code is on the left, and each test class is right of what it calls', () => {
  const [changed, caller, aTest, bTest] = layout(ripple).boxes
  assert.ok(changed.x < caller.x)
  assert.equal(aTest.x, caller.x)
  assert.ok(bTest.x > caller.x)
  assert.equal(aTest.label, 'ATest: 3')
})

test('arrows only point to the right', () => {
  assert.deepEqual(layout(ripple).arrows.map((a) => a.id), ['A.changed>B.caller', 'A.changed>ATest', 'B.caller>BTest'])
})

test('an empty result gives an empty picture', () => {
  const empty = layout({ methods: [], test_classes: [], arrows: [] })
  assert.deepEqual([empty.boxes.length, empty.width, empty.height], [0, 0, 0])
})
