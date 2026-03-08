export interface LaunchSignalInput {
  contract_address:    string;
  name:                string;
  ticker:              string;
  holder_count:        number;
  lp_sol:              number;
  lp_locked:           boolean;
  age_minutes:         number;
  volume_1h:           number;
  buy_count_1h:        number;
  sell_count_1h:       number;
  top10_concentration: number;
  market_cap:          number;
}

export type GyrattVerdict = "HOT_SPIN" | "SPINNING" | "COOLING" | "DEAD_RAT";

export interface GyrattMetrics {
  spin_velocity:  number;
  rat_spread:     number;
  meta_lock:      number;
  liquidity_grip: number;
  buzz_score:     number;
}

export interface SpinReport {
  spin_id:          string;
  contract_address: string;
  verdict:          GyrattVerdict;
  metrics:          GyrattMetrics;
  final_score:      number;
  signals:          string[];
  timestamp:        number;
}
