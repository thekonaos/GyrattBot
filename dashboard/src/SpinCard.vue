<template>
  <div class="card">
    <div class="top">
      <div>
        <span class="sid">{{ report.spin_id }}</span>
        <span class="ticker">${{ ticker }}</span>
        <span class="verdict" :class="report.verdict.toLowerCase().replace('_','-')">{{ report.verdict }}</span>
      </div>
      <div class="score">{{ report.final_score.toFixed(1) }}<span class="denom">/100</span></div>
    </div>
    <div class="addr">{{ report.contract_address }}</div>
    <div class="metrics">
      <div v-for="(val, key) in report.metrics" :key="key" class="metric">
        <span class="mname">{{ labels[key] }}</span>
        <div class="track"><div class="fill" :style="{ width: val + '%' }" /></div>
        <span class="mval">{{ val.toFixed(1) }}</span>
      </div>
    </div>
    <div class="signals">
      <div v-for="(line, i) in report.signals" :key="i" class="line">{{ line }}</div>
    </div>
  </div>
</template>
<script setup lang="ts">
import type { SpinReport } from "./types";
defineProps<{ report: SpinReport; ticker?: string }>();
const labels: Record<string, string> = {
  spin_velocity: "Spin Velocity", rat_spread: "Rat Spread",
  meta_lock: "Meta Lock", liquidity_grip: "Liquidity Grip", buzz_score: "Buzz Score",
};
</script>
<style scoped>
.card{background:#080d0a;border:1px solid #1a2e1f;border-radius:12px;padding:24px}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.sid{font-size:.72rem;color:#2d4a35;margin-right:8px;font-family:monospace}
.ticker{font-size:.8rem;color:#4ade80;margin-right:10px;font-weight:700}
.verdict{font-weight:800;font-size:1.1rem;letter-spacing:.06em}
.verdict.hot-spin{color:#4ade80}.verdict.spinning{color:#facc15}.verdict.cooling{color:#fb923c}.verdict.dead-rat{color:#ef4444}
.score{font-size:1.6rem;font-weight:700;color:#86efac}
.denom{font-size:.9rem;color:#2d4a35}
.addr{font-size:.72rem;color:#2d4a35;margin-bottom:18px;word-break:break-all;font-family:monospace}
.metrics{display:flex;flex-direction:column;gap:8px;margin-bottom:18px}
.metric{display:grid;grid-template-columns:140px 1fr 40px;align-items:center;gap:10px}
.mname{font-size:.74rem;color:#6b7280}
.track{height:4px;background:#1a2e1f;border-radius:4px;overflow:hidden}
.fill{height:100%;background:#16a34a;border-radius:4px;transition:width .4s}
.mval{font-size:.74rem;color:#9ca3af;text-align:right}
.signals{border-top:1px solid #1a2e1f;padding-top:14px;display:flex;flex-direction:column;gap:4px}
.line{font-size:.72rem;color:#4b5563;font-family:monospace}
</style>
