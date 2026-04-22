import { createHash } from "crypto";
import type { LaunchSignalInput, GyrattVerdict, GyrattMetrics, SpinReport } from "./types";

const META: Record<string, string[]> = {
  ai:      ["ai","agent","gpt","llm","bot","neural","agi","model","claude","think"],
  animals: ["cat","rat","frog","bear","wolf","ape","dog","fish","owl","fox"],
  culture: ["based","sigma","chad","giga","mega","ultra","god","king","lord","goat"],
  solana:  ["sol","solana","bonk","jup","pump","ray","drift","mean"],
  meme:    ["moon","gem","fire","wen","ser","gm","wagmi","ngmi","fren","degen"],
};
const NOISE    = new Set(["inu","elon","safe","doge2","test","copy","fork","fake","v2","2025"]);
const HYPE     = new Set(["moon","god","king","gem","fire","pump","goat","mega","giga","ultra"]);
const DEAD_W   = new Set(["safe","inu","elon","test","copy","fork","fake","v2","classic","old"]);

function spinVelocity(s: LaunchSignalInput): number {
  let sc = 40;
  const total = s.buy_count_1h + s.sell_count_1h;
  if (total > 0) {
    const br = s.buy_count_1h / total;
    if (br >= 0.75) sc += 25;
    else if (br >= 0.60) sc += 15;
    else if (br >= 0.50) sc += 5;
    else if (br < 0.35) sc -= 20;
  }
  if (s.lp_sol > 0) {
    const r = s.volume_1h / (s.lp_sol * 150);
    if (r >= 3.0) sc += 20;
    else if (r >= 1.0) sc += 10;
    else if (r >= 0.3) sc += 3;
    else if (r < 0.05) sc -= 15;
  }
  if (s.age_minutes <= 15 && s.buy_count_1h >= 50) sc += 15;
  else if (s.age_minutes <= 30 && s.buy_count_1h >= 30) sc += 8;
  else if (s.age_minutes > 120 && s.buy_count_1h < 10) sc -= 15;
  return Math.max(0, Math.min(100, sc));
}

function ratSpread(s: LaunchSignalInput): number {
  let sc = 40;
  const rate = s.holder_count / Math.max(s.age_minutes, 1);
  if (rate >= 5.0) sc += 25;
  else if (rate >= 2.0) sc += 15;
  else if (rate >= 0.5) sc += 5;
  else if (rate < 0.1) sc -= 15;
  if (s.holder_count >= 500) sc += 20;
  else if (s.holder_count >= 200) sc += 10;
  else if (s.holder_count >= 50) sc += 3;
  else if (s.holder_count < 20) sc -= 20;
  if (s.top10_concentration <= 0.20) sc += 15;
  else if (s.top10_concentration <= 0.35) sc += 5;
  else if (s.top10_concentration >= 0.60) sc -= 20;
  return Math.max(0, Math.min(100, sc));
}

function metaLock(s: LaunchSignalInput): number {
  const words = new Set((s.name + " " + s.ticker).toLowerCase().split(/\s+/));
  let sc = 30;
  if ([...words].some(w => NOISE.has(w))) sc -= 25;
  for (const kws of Object.values(META)) {
    if (kws.some(k => words.has(k))) sc += 18;
  }
  const t = s.ticker;
  if (t.length >= 3 && t.length <= 5) sc += 10;
  else if (t.length > 8) sc -= 10;
  return Math.max(0, Math.min(100, sc));
}

function liquidityGrip(s: LaunchSignalInput): number {
  let sc = 40;
  if (s.lp_locked) sc += 30; else sc -= 20;
  if (s.lp_sol >= 50) sc += 20;
  else if (s.lp_sol >= 20) sc += 12;
  else if (s.lp_sol >= 5) sc += 5;
  else if (s.lp_sol < 1) sc -= 20;
  const lpUsd = s.lp_sol * 150;
  if (lpUsd > 0 && s.market_cap > 0) {
    const r = s.market_cap / lpUsd;
    if (r <= 5) sc += 10;
    else if (r <= 15) sc += 3;
    else if (r >= 50) sc -= 15;
  }
  return Math.max(0, Math.min(100, sc));
}

function buzzScore(s: LaunchSignalInput): number {
  const words = new Set((s.name + " " + s.ticker).toLowerCase().split(/\s+/));
  let sc = 50;
  const t = s.ticker.toUpperCase();
  if (t.length >= 3 && t.length <= 5) sc += 15;
  else if (t.length === 6) sc += 5;
  else if (t.length > 8) sc -= 15;
  if ([...words].some(w => HYPE.has(w))) sc += 15;
  if ([...words].some(w => DEAD_W.has(w))) sc -= 30;
  if (s.name.split(" ").length <= 2) sc += 5;
  else if (s.name.split(" ").length >= 5) sc -= 10;
  return Math.max(0, Math.min(100, sc));
}

function verdict(score: number): GyrattVerdict {
  if (score >= 75) return "HOT_SPIN";
  if (score >= 55) return "SPINNING";
  if (score >= 35) return "COOLING";
  return "DEAD_RAT";
}

function spinId(addr: string): string {
  return createHash("sha256").update(addr).digest("hex").slice(0, 8).toUpperCase();
}

function analyze(s: LaunchSignalInput): SpinReport {
  const metrics: GyrattMetrics = {
    spin_velocity:  spinVelocity(s),
    rat_spread:     ratSpread(s),
    meta_lock:      metaLock(s),
    liquidity_grip: liquidityGrip(s),
    buzz_score:     buzzScore(s),
  };
  const score = metrics.spin_velocity*0.25 + metrics.rat_spread*0.25 +
                metrics.meta_lock*0.20 + metrics.liquidity_grip*0.20 + metrics.buzz_score*0.10;
  return {
    spin_id: spinId(s.contract_address), contract_address: s.contract_address,
    verdict: verdict(score), metrics, final_score: Math.round(score*100)/100,
    signals: [], timestamp: Date.now()/1000,
  };
}

// ── output ────────────────────────────────────────────────────────────────
const V_COLOR: Record<GyrattVerdict, string> = {
  HOT_SPIN: "\x1b[92m", SPINNING: "\x1b[93m", COOLING: "\x1b[33m", DEAD_RAT: "\x1b[91m",
};
const R = "\x1b[0m"; const B = "\x1b[1m"; const D = "\x1b[2m";
function bar(v: number, w=20) { const f=Math.round(v/100*w); return "█".repeat(f)+"░".repeat(w-f); }

const args = process.argv.slice(2);
const get = (f: string, d=""): string => { const i=args.indexOf(f); return i!==-1 ? args[i+1]??d : d; };

const input: LaunchSignalInput = {
  contract_address: get("--address","unknown"), name: get("--name","?"), ticker: get("--ticker","?"),
  holder_count: +get("--holders","100"), lp_sol: +get("--lp","5"),
  lp_locked: args.includes("--locked"), age_minutes: +get("--age","30"),
  volume_1h: +get("--vol","10000"), buy_count_1h: +get("--buys","30"),
  sell_count_1h: +get("--sells","20"), top10_concentration: +get("--top10","0.30"),
  market_cap: +get("--mcap","100000"),
};

const r = analyze(input);
const vc = V_COLOR[r.verdict];
const w = 50;
console.log(`\n┌${"─".repeat(w)}┐`);
console.log(`│  ${B}${r.spin_id}${R}  $D$${input.ticker}${R}   ${vc}${B}${r.verdict}${R}`);
console.log(`│  Score: ${B}${r.final_score.toFixed(1)}/100${R}`);
console.log(`├${"─".repeat(w)}┤`);
for (const [k,v] of Object.entries(r.metrics))
  console.log(`│  ${D}${k.padEnd(18)}${R}  ${bar(v as number)}  ${(v as number).toFixed(1)}`);
console.log(`└${"─".repeat(w)}┘\n`);
