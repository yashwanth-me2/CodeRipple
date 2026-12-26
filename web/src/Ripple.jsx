import { BOX, layout } from './layout.js'

export default function Ripple({ ripple }) {
  const { boxes, arrows, width, height } = layout(ripple)
  return (
    <div className="picture">
      <svg width={width + 2} height={height + 2} viewBox={`-1 -1 ${width + 2} ${height + 2}`} role="img"
        aria-label="Arrows from the changed methods to the affected methods and test classes">
        <defs>
          <marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
            <path d="M0 0L10 5L0 10z" className="head" />
          </marker>
        </defs>
        {arrows.map(({ id, x1, y1, x2, y2 }) => (
          <path key={id} className="arrow" markerEnd="url(#head)"
            d={`M${x1} ${y1}C${x1 + 30} ${y1} ${x2 - 30} ${y2} ${x2} ${y2}`} />
        ))}
        {boxes.map((box) => (
          <g key={box.id} className={box.kind}>
            <rect x={box.x} y={box.y} width={BOX.width} height={BOX.height} rx="8" />
            <text x={box.x + BOX.width / 2} y={box.y + BOX.height / 2}>{box.label}</text>
          </g>
        ))}
      </svg>
    </div>
  )
}
