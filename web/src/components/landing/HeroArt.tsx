/** Hero collage: factory, bill, fabric and product tag, cut into interlocking tiles. */

const TILES = {
  fabric:
    "M54 92H158Q171 92 174 104L183 150Q188 178 183 206L174 252Q171 264 158 264H54Q38 264 38 248V108Q38 92 54 92Z",
  factory: "M184 12H338Q354 12 360 27L390 110Q395 124 380 124H212Q200 124 196 113L166 32Q160 12 184 12Z",
  bill: "M213 132H380Q400 132 399 152L395 222Q394 240 376 240H208Q190 240 191 222L195 150Q196 132 213 132Z",
  tag: "M208 248H380Q396 248 390 264L362 345Q356 360 340 360H182Q160 360 167 340L195 260Q199 248 208 248Z",
};

// Decorative pattern, not a scannable code
const QR = ["1110101", "1010011", "1110110", "0001011", "1101101", "0110010", "1011101"];

export function HeroArt() {
  return (
    <svg viewBox="0 0 440 380" className="w-full" role="img" aria-label="A factory, an electricity bill, recycled fabric rolls and a product tag with a QR code">
      <defs>
        {Object.entries(TILES).map(([id, d]) => (
          <clipPath key={id} id={`tile-${id}`}>
            <path d={d} />
          </clipPath>
        ))}
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#cfe0d6" />
          <stop offset="1" stopColor="#f0f5ec" />
        </linearGradient>
      </defs>

      <g clipPath="url(#tile-factory)">
        <rect x="150" y="0" width="260" height="130" fill="url(#sky)" />
        <circle cx="326" cy="46" r="19" className="fill-volt" />
        <path d="M150 92Q220 62 290 84T420 70V130H150Z" fill="#9dbbaa" />
        <path d="M196 124V80L222 62V80L248 62V80L274 62V80L300 62V124Z" className="fill-forest" />
        <path d="M222 62V80L196 80ZM248 62V80L222 80ZM274 62V80L248 80ZM300 62V80L274 80Z" fill="#3d6a58" />
        <rect x="300" y="76" width="64" height="50" fill="#2d5143" />
        <rect x="312" y="36" width="9" height="42" fill="#17332a" />
        {[206, 228, 250, 272].map((x) => (
          <rect key={x} x={x} y="92" width="13" height="11" rx="1.5" className="fill-volt" />
        ))}
        {[310, 328, 346].map((x) => (
          <rect key={x} x={x} y="88" width="9" height="13" rx="1.5" fill="#cfe0d6" />
        ))}
      </g>

      <g clipPath="url(#tile-fabric)">
        <rect x="30" y="85" width="165" height="190" fill="#dfe8df" />
        <rect x="30" y="238" width="165" height="30" fill="#b9cabd" />
        {[
          [68, 214, "#214336", "#3d6a58"],
          [116, 214, "#8fc41a", "#b6dd5c"],
          [164, 214, "#5f8f79", "#8db5a2"],
          [92, 172, "#5f8f79", "#8db5a2"],
          [140, 172, "#214336", "#3d6a58"],
          [116, 130, "#8fc41a", "#b6dd5c"],
        ].map(([x, y, dark, light]) => (
          <g key={`${x}-${y}`} transform={`translate(${x} ${y})`}>
            <circle r="24" fill={String(dark)} />
            <g fill="none" stroke={String(light)} strokeWidth="1.6">
              <circle r="19.5" />
              <circle r="15.5" />
              <circle r="11.5" />
            </g>
            <circle r="7" fill="#f4f5f4" />
            <circle r="3.6" fill="#17332a" />
          </g>
        ))}
      </g>

      <g clipPath="url(#tile-bill)">
        <rect x="180" y="125" width="230" height="125" className="fill-forest" />
        <g transform="rotate(-4 290 190)">
          <rect x="228" y="146" width="132" height="120" rx="5" fill="#17332a" opacity=".5" />
          <rect x="224" y="142" width="132" height="120" rx="5" fill="#fff" />
          <path d="M248 152l-9 14h7l-3 11 11-15h-7z" className="fill-forest" />
          <rect x="264" y="155" width="54" height="6" rx="3" className="fill-forest" />
          <rect x="264" y="166" width="34" height="4" rx="2" fill="#b9c4be" />
          <rect x="236" y="184" width="46" height="4" rx="2" fill="#b9c4be" />
          <rect x="310" y="184" width="32" height="4" rx="2" fill="#b9c4be" />
          <rect x="232" y="195" width="116" height="20" rx="4" className="fill-volt" />
          <text x="238" y="209" fontSize="10" fontWeight="600" className="fill-ink">48,250 kWh</text>
          <path d="M331 205l4 4 7-8" fill="none" stroke="#214336" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
          <rect x="236" y="223" width="60" height="4" rx="2" fill="#b9c4be" />
        </g>
      </g>

      <g clipPath="url(#tile-tag)">
        <rect x="155" y="242" width="245" height="125" fill="#c5d6cb" />
        <path d="M155 332Q230 300 290 326T400 310V367H155Z" fill="#8db5a2" />
        <path d="M196 244Q206 290 240 296" fill="none" stroke="#17332a" strokeWidth="1.8" />
        <g transform="rotate(7 285 305)">
          <path d="M238 266H334Q340 266 340 272V342Q340 348 334 348H238L224 330V284Z" fill="#17332a" opacity=".25" transform="translate(4 4)" />
          <path d="M238 266H334Q340 266 340 272V342Q340 348 334 348H238L224 330V284Z" fill="#fff" />
          <circle cx="236" cy="306" r="4.5" fill="#8db5a2" />
          <g transform="translate(252 283)" className="fill-ink">
            {QR.flatMap((row, y) =>
              [...row].map((cell, x) =>
                cell === "1" ? <rect key={`${x}${y}`} x={x * 6.6} y={y * 6.6} width="6.6" height="6.6" /> : null,
              ),
            )}
          </g>
          <rect x="308" y="285" width="23" height="5" rx="2.5" className="fill-forest" />
          <rect x="308" y="296" width="17" height="4" rx="2" fill="#b9c4be" />
          <circle cx="317" cy="320" r="8" className="fill-volt" />
          <path d="M313 320l3 3 5-6" fill="none" stroke="#214336" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      </g>

      <g className="fill-volt">
        <path d="M402 290q3 24 24 27-21 3-24 27-3-24-24-27 21-3 24-27Z" />
        <path d="M374 276q1.500 11 11 12.500-9.500 1.500-11 12.500-1.500-11-11-12.500 9.500-1.500 11-12.500Z" />
      </g>
      <Seal x={46} y={252} />
    </svg>
  );
}

function Seal({ x, y }: { x: number; y: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle r="41" fill="none" stroke="#214336" strokeWidth="5" strokeDasharray="5 3.050" />
      <circle r="40" className="fill-forest" />
      <g className="animate-seal motion-reduce:animate-none">
        <path id="seal-ring" d="M0-26A26 26 0 1 1-.01-26" fill="none" />
        <text fontSize="9.500" fontWeight="600" fill="#fff">
          <textPath href="#seal-ring" textLength="158">
            Verified records • Verified records •
          </textPath>
        </text>
      </g>
      <circle r="13" className="fill-volt" />
      <path d="M-5 0l4 4 7-8" fill="none" stroke="#214336" strokeWidth="2.400" strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );
}
