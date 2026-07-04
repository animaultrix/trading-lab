import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";

const candles = [
  [65, 178, 130, 154, true],
  [105, 160, 108, 136, true],
  [145, 172, 136, 158, false],
  [185, 152, 98, 126, true],
  [225, 136, 92, 112, true],
  [265, 128, 102, 120, false],
  [305, 148, 112, 138, false],
  [345, 142, 94, 112, true],
  [385, 126, 78, 98, true],
  [425, 116, 86, 108, false],
  [465, 134, 96, 122, false],
  [505, 142, 114, 130, false],
  [545, 138, 90, 104, true],
  [585, 112, 70, 90, true],
  [625, 104, 76, 96, false],
  [665, 116, 84, 108, false],
  [705, 126, 92, 100, true],
  [745, 108, 72, 86, true],
  [785, 96, 62, 78, true],
  [825, 88, 54, 66, true],
] as const;

function SimulatedChart() {
  return (
    <div className="relative overflow-hidden rounded-xl border border-[#1d2732] bg-[#090e14]">
      <div className="flex items-center justify-between border-b border-[#17202a] px-4 py-3">
        <div className="flex items-center gap-3">
          <span className="text-xs font-semibold text-slate-200">BTC/USDT</span>
          <span className="rounded-md bg-[#17212b] px-2 py-1 text-[10px] font-semibold text-slate-500">
            1H
          </span>
        </div>
        <div className="text-right">
          <p className="font-mono text-sm font-semibold text-slate-100">
            62.118,40
          </p>
          <p className="text-[10px] font-medium text-emerald-400">+1.28 %</p>
        </div>
      </div>
      <svg
        viewBox="0 0 900 310"
        role="img"
        aria-label="Gráfico simulado de BTC/USDT con marcadores de compra y venta"
        className="block h-auto min-h-56 w-full"
      >
        <defs>
          <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#22d3ee" stopOpacity="0.18" />
            <stop offset="100%" stopColor="#22d3ee" stopOpacity="0" />
          </linearGradient>
        </defs>

        {[45, 95, 145, 195, 245].map((y) => (
          <line
            key={`h-${y}`}
            x1="35"
            y1={y}
            x2="865"
            y2={y}
            stroke="#1b2631"
            strokeWidth="1"
            strokeDasharray="3 5"
          />
        ))}
        {[65, 225, 385, 545, 705, 865].map((x) => (
          <line
            key={`v-${x}`}
            x1={x}
            y1="24"
            x2={x}
            y2="260"
            stroke="#151f29"
            strokeWidth="1"
          />
        ))}

        <path
          d="M35 214 C95 198, 125 205, 175 174 S260 144, 305 170 S400 112, 455 144 S535 160, 575 114 S675 139, 725 104 S805 78, 865 54 L865 260 L35 260 Z"
          fill="url(#chartFill)"
        />

        {candles.map(([x, high, low, close, up], index) => {
          const bodyTop = Math.min(close, high + 14);
          const bodyHeight = Math.max(8, Math.abs(close - (high + 14)));
          const color = up ? "#34d399" : "#fb7185";

          return (
            <g key={`${x}-${index}`} opacity="0.56">
              <line
                x1={x}
                y1={low}
                x2={x}
                y2={high}
                stroke={color}
                strokeWidth="2"
              />
              <rect
                x={x - 5}
                y={bodyTop}
                width="10"
                height={bodyHeight}
                rx="2"
                fill={color}
              />
            </g>
          );
        })}

        <path
          d="M35 214 C95 198, 125 205, 175 174 S260 144, 305 170 S400 112, 455 144 S535 160, 575 114 S675 139, 725 104 S805 78, 865 54"
          fill="none"
          stroke="#67e8f9"
          strokeWidth="3"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        <g transform="translate(183 174)">
          <circle r="8" fill="#090e14" stroke="#34d399" strokeWidth="3" />
          <path d="M0 4 V-4 M-3 -1 L0 -4 L3 -1" stroke="#34d399" />
          <rect x="-25" y="14" width="50" height="21" rx="7" fill="#123127" />
          <text
            x="0"
            y="28"
            textAnchor="middle"
            fill="#6ee7b7"
            fontSize="10"
            fontWeight="700"
          >
            COMPRA
          </text>
        </g>

        <g transform="translate(456 144)">
          <circle r="8" fill="#090e14" stroke="#fb7185" strokeWidth="3" />
          <path d="M0 -4 V4 M-3 1 L0 4 L3 1" stroke="#fb7185" />
          <rect x="-22" y="-36" width="44" height="21" rx="7" fill="#3b1821" />
          <text
            x="0"
            y="-22"
            textAnchor="middle"
            fill="#fda4af"
            fontSize="10"
            fontWeight="700"
          >
            VENTA
          </text>
        </g>

        <g transform="translate(708 104)">
          <circle r="8" fill="#090e14" stroke="#34d399" strokeWidth="3" />
          <path d="M0 4 V-4 M-3 -1 L0 -4 L3 -1" stroke="#34d399" />
          <rect x="-25" y="14" width="50" height="21" rx="7" fill="#123127" />
          <text
            x="0"
            y="28"
            textAnchor="middle"
            fill="#6ee7b7"
            fontSize="10"
            fontWeight="700"
          >
            COMPRA
          </text>
        </g>

        <text x="35" y="286" fill="#64748b" fontSize="10">
          18 JUN
        </text>
        <text x="235" y="286" fill="#64748b" fontSize="10">
          20 JUN
        </text>
        <text x="435" y="286" fill="#64748b" fontSize="10">
          22 JUN
        </text>
        <text x="635" y="286" fill="#64748b" fontSize="10">
          24 JUN
        </text>
        <text x="815" y="286" fill="#64748b" fontSize="10">
          26 JUN
        </text>
      </svg>
    </div>
  );
}

export function MarketChart() {
  return (
    <Card>
      <CardHeader
        title="Gráfico simulado"
        eyebrow="Market preview"
        trailing={
          <div className="hidden items-center gap-4 text-[10px] text-slate-500 sm:flex">
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              Compra
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-rose-400" />
              Venta
            </span>
          </div>
        }
      />
      <div className="p-4">
        <SimulatedChart />
      </div>
    </Card>
  );
}
