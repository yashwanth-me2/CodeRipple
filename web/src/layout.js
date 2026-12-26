// Decide where each box and arrow of the ripple picture goes.
export const BOX = { width: 205, height: 44 }
const GAP = { x: 32, y: 14 }

export function layout(ripple) {
  // One column per step away from the change. A test class sits just right of the
  // furthest code it calls, so its arrows do not run behind other boxes.
  const steps = Object.fromEntries(ripple.methods.map((m) => [m.name, m.step]))
  const testColumn = (name) =>
    1 + Math.max(-1, ...ripple.arrows.filter(([, to]) => to === name).map(([from]) => steps[from]))
  const items = [
    ...ripple.methods.map((m) => ({
      id: m.name,
      label: m.name,
      column: m.step,
      kind: m.step === 0 ? 'changed' : 'affected',
    })),
    ...ripple.test_classes.map((t) => ({
      id: t.name,
      label: `${t.name}: ${t.count}`,
      column: testColumn(t.name),
      kind: 'test',
    })),
  ]

  const rows = {}
  const boxes = items.map((item) => {
    const row = rows[item.column] ?? 0
    rows[item.column] = row + 1
    return { ...item, x: item.column * (BOX.width + GAP.x), y: row * (BOX.height + GAP.y) }
  })

  const byId = Object.fromEntries(boxes.map((box) => [box.id, box]))
  const arrows = ripple.arrows
    .map(([from, to]) => [byId[from], byId[to]])
    // Calls within one column or back to an earlier one would only clutter the picture.
    .filter(([from, to]) => from.column < to.column)
    .map(([from, to]) => ({
      id: `${from.id}>${to.id}`,
      x1: from.x + BOX.width,
      y1: from.y + BOX.height / 2,
      x2: to.x,
      y2: to.y + BOX.height / 2,
    }))

  return {
    boxes,
    arrows,
    width: Math.max(0, ...boxes.map((box) => box.x + BOX.width)),
    height: Math.max(0, ...boxes.map((box) => box.y + BOX.height)),
  }
}
