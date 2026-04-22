export type GyrattVerdict = "HOT_SPIN" | "SPINNING" | "COOLING" | "DEAD_RAT";
export interface GyrattMetrics { spin_velocity: number; rat_spread: number; meta_lock: number; liquidity_grip: number; buzz_score: number; }
export interface SpinReport { spin_id: string; contract_address: string; verdict: GyrattVerdict; metrics: GyrattMetrics; final_score: number; signals: string[]; timestamp: number; }
