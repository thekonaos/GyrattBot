<template>
  <div class="app">
    <header>
      <h1>GYRATT<span>BOT</span></h1>
      <p>solana launch scanner — every token is a rotation signal</p>
    </header>
    <div class="cards">
      <SpinCard v-for="r in reports" :key="r.spin_id" :report="r" ticker="GYRT" />
    </div>
  </div>
</template>
<script setup lang="ts">
import { ref, onMounted } from "vue";
import SpinCard from "./SpinCard.vue";
import type { SpinReport } from "./types";
const reports = ref<SpinReport[]>([]);
onMounted(async () => {
  try {
    const r = await fetch("http://localhost:8000/scan", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contract_address: "DemoLaunchXXXXXXXXXXXXXXXXXXXX",
        name: "Gyratt Rat", ticker: "GYRT", holder_count: 350,
        lp_sol: 18.0, lp_locked: true, age_minutes: 12,
        volume_1h: 95000, buy_count_1h: 110, sell_count_1h: 28,
        top10_concentration: 0.20, market_cap: 480000,
      }),
    });
    reports.value = [await r.json()];
  } catch { /* oracle offline */ }
});
</script>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#030805;color:#e2e8f0;font-family:'Inter',sans-serif;min-height:100vh}
.app{max-width:680px;margin:0 auto;padding:40px 20px}
header{text-align:center;margin-bottom:40px}
header h1{font-size:2.4rem;font-weight:900;letter-spacing:.1em;color:#4ade80}
header h1 span{color:#86efac}
header p{color:#374151;font-size:.85rem;margin-top:6px;letter-spacing:.04em}
.cards{display:flex;flex-direction:column;gap:20px}
</style>
