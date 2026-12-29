/** Original vector drawings, so no image files and no licences to manage.
 *  They follow the theme through CSS variables. */
function Wheel({ x, y, r = 17 }: { x: number; y: number; r?: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle r={r} fill="#10162a" stroke="#f4f0e7" strokeWidth="2" />
      <g className="wheel">
        <circle r={r * 0.45} fill="#c9cede" />
        <path d={`M0 ${-r * 0.45}V${r * 0.45}M${-r * 0.45} 0H${r * 0.45}`} stroke="#10162a" strokeWidth="2.5" />
      </g>
    </g>
  );
}

export function Truck() {
  return (
    <svg viewBox="0 0 260 140" role="img" aria-label="Camion de livraison">
      <rect x="6" y="20" width="158" height="86" rx="8" fill="var(--signal)" />
      <path d="M22 38h126M22 88h126" stroke="#fff" strokeOpacity=".35" strokeWidth="3" />
      <text x="85" y="71" textAnchor="middle" fill="#fff" fontSize="22" fontWeight="800" fontFamily="var(--display)">SmartLogi</text>
      <path d="M170 46h44c6 0 10 2 13 7l19 27c2 3 3 6 3 10v16h-79z" fill="#e8ebf5" />
      <path d="M181 55h30c3 0 5 1 7 4l14 21h-51z" fill="#3b4a7a" />
      <rect x="240" y="88" width="10" height="9" rx="3" fill="#ffd166" />
      <rect x="6" y="104" width="244" height="9" rx="4" fill="#232c47" />
      <Wheel x={44} y={114} /><Wheel x={86} y={114} /><Wheel x={214} y={114} />
    </svg>
  );
}

export function Van() {
  return (
    <svg viewBox="0 0 220 130" role="img" aria-label="Fourgonnette de livraison">
      <path d="M10 34c0-9 7-16 16-16h108c8 0 13 3 18 9l30 36 22 7c5 2 8 6 8 11v20c0 4-3 7-7 7H17c-4 0-7-3-7-7z" fill="#e8ebf5" />
      <path d="M122 30h15c4 0 7 1 9 4l24 29h-48zM78 30h34v33H78z" fill="#3b4a7a" />
      <path d="M10 76h202v12H10z" fill="var(--signal)" />
      <path d="M26 36h36v30H26z" fill="none" stroke="#9aa3bf" strokeWidth="2.5" />
      <path d="M26 46h36M44 36v30" stroke="#9aa3bf" strokeWidth="2.5" />
      <rect x="203" y="90" width="9" height="8" rx="3" fill="#ffd166" />
      <Wheel x={54} y={108} /><Wheel x={172} y={108} />
    </svg>
  );
}

export function Scooter() {
  return (
    <svg viewBox="0 0 180 130" role="img" aria-label="Scooter de livraison">
      <rect x="12" y="24" width="54" height="46" rx="7" fill="var(--signal)" />
      <path d="M26 36h26v22H26zM39 36v22" fill="none" stroke="#fff" strokeWidth="2.5" />
      <path d="M18 74h58l12 24h32l14-40h14l-20 52H62c-4-16-17-24-30-24l-22 6c0-10 3-18 8-18z" fill="#e8ebf5" />
      <path d="M134 62l-10-30h18" fill="none" stroke="#c9cede" strokeWidth="6" strokeLinecap="round" />
      <path d="M58 72h30" stroke="#10162a" strokeWidth="9" strokeLinecap="round" />
      <Wheel x={38} y={108} /><Wheel x={146} y={108} />
    </svg>
  );
}

/** A truck, a van and a scooter crossing a road. */
export function Road() {
  return (
    <div className="road" aria-hidden>
      <div className="drive d1"><Truck /></div>
      <div className="drive d2"><Van /></div>
      <div className="drive d3"><Scooter /></div>
    </div>
  );
}
