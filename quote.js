// 格物 GEWU · 公开运行时内核（无依赖，Web 标准）
// 与 gewu/cost.py + cost/engine.py 逐位对齐；改公式必须两边同改并跑 tools/edge_parity.py
export const VERSION = "1.2.0";

export const PROC = {
  laser:   { rate: 120.0, setup_s: 120,  t_min: 0.5, t_max: 6.0,  speed_mm_min: 3000.0, lead_days: 3 },
  bend:    { rate: 90.0,  setup_s: 300,  t_min: 0.5, t_max: 4.0,  sec_per_bend: 12.0,   lead_days: 3 },
  weld:    { rate: 110.0, setup_s: 240,  t_min: 0.8, t_max: 8.0,  sec_per_part: 45.0,   lead_days: 4 },
  cnc3:    { rate: 260.0, setup_s: 900,  t_min: 1.0, t_max: 60.0, mrr_mm3_min: 8000.0, lead_days: 5 },
  molding: { rate: 150.0, setup_s: 1800, t_min: 1.0, t_max: 8.0,  cycle_s: 45.0, tooling_cny: 12000.0, lead_days: 12 },
};

export const REQUIRED = ["process", "qty", "w", "h", "t", "holes", "hole_d", "bends", "volume_mm3", "mass_kg", "material_cny_kg"];

const r2 = (x) => Math.round((x + Number.EPSILON) * 100) / 100;
const r3 = (x) => Math.round((x + Number.EPSILON) * 1000) / 1000;

export function unitMinutes(p, w, h, holes, holeD, bends, volume) {
  if (p === "laser") return (2 * (w + h) + holes * Math.PI * holeD) / PROC.laser.speed_mm_min;
  if (p === "bend") return bends * PROC.bend.sec_per_bend / 60;
  if (p === "weld") return PROC.weld.sec_per_part / 60;
  if (p === "cnc3") return volume / PROC.cnc3.mrr_mm3_min;
  if (p === "molding") return PROC.molding.cycle_s / 60;
  throw new Error("未知工艺 " + p);
}

export function check(p, t, qty) {
  const c = PROC[p];
  if (!c) return [{ code: "P_UNKNOWN", detail: "未知工艺 " + p }];
  const errs = [];
  if (!(c.t_min <= t && t <= c.t_max)) {
    errs.push({ code: "P_THICK", detail: `${p} 只做 ${c.t_min.toFixed(1)}–${c.t_max.toFixed(1)}mm，图是 ${t.toFixed(1)}mm` });
  }
  if (p === "molding" && qty < 200) errs.push({ code: "P_MOQ", detail: "注塑低于 200 件，模具摊销不划算" });
  return errs;
}

export function quote(a, opt = {}) {
  const margin = opt.margin ?? 0.18, overhead = opt.overhead ?? 0.12;
  const { process, qty, w, h, t, holes, hole_d, bends, volume_mm3, mass_kg, material_cny_kg } = a;
  const errs = check(process, t, qty);
  if (errs.length) return { process, ok: false, errors: errs };
  const c = PROC[process];
  const mins = unitMinutes(process, w, h, holes, hole_d, bends, volume_mm3);
  const runtime = mins * c.rate / 60;
  const setup = c.setup_s * c.rate / 3600;
  const tooling = c.tooling_cny || 0;
  const material = mass_kg * material_cny_kg;
  const unit = (runtime + material) * (1 + overhead) * (1 + margin);
  const batch = unit * qty + setup * (1 + overhead) * (1 + margin) + tooling;
  return {
    process, ok: true, qty,
    unit_cny: r2(unit), batch_cny: r2(batch),
    setup_cny: r2(setup), tooling_cny: tooling,
    runtime_min: r3(mins), lead_days: c.lead_days,
    material_cny: r2(material),
  };
}

export function missingFields(a) {
  const miss = REQUIRED.filter((k) => a[k] === undefined || a[k] === null || a[k] === "");
  if (miss.length) return miss;
  for (const k of REQUIRED) {
    if (k === "process") { if (typeof a[k] !== "string") return [k]; continue; }
    if (!Number.isFinite(Number(a[k]))) return [k];
  }
  return [];
}