export type Mode = "development" | "test" | "autonomous";

export interface Controls {
  selected_mode: Mode;
  mode_ceiling: Mode;
  effective_mode: Mode;
  autonomous_activated_at: string | null;
  kill_switch_engaged: boolean;
  publishing_paused: boolean;
  automation_running: boolean;
  scheduler_heartbeat_at: string | null;
  redis_mirror_updated?: boolean;
}

export interface MetricTotal {
  value: number | null;
  sample_size: number;
  available: boolean;
}

export interface PillarPerformance {
  pillar: string;
  published: number;
  avg_views: number | null;
  views_sample_size: number;
  views_available: boolean;
}

export interface Overview {
  controls: Controls;
  daily_reel_target: number;
  timezone: string;
  reels_produced: number;
  reels_published: number;
  failed_jobs_7d: number;
  total_views: MetricTotal;
  total_reach: MetricTotal;
  follower_growth_30d: { value: number | null; available: boolean };
  pillar_performance: PillarPerformance[];
  ai_spend_month_usd: number;
  research_credits_used_month: number;
}

export interface ContentRow {
  id: string;
  content_key: string;
  pillar: string;
  topic: string;
  status: string;
  slot_at: string | null;
  duration_s: number | null;
  last_error: string | null;
  updated_at: string;
}

export interface Slot {
  position: number;
  local_time: string;
  weekday_mask: number;
  enabled: boolean;
}

export interface Pillar {
  key: string;
  name: string;
  enabled: boolean;
  sub_topics: string[];
  max_per_day: number;
}

export interface AppSettingsPayload {
  timezone: string;
  daily_reel_target: number;
  max_daily_reel_target: number;
  pillars: Pillar[];
  slots: Slot[];
}

export interface Budget {
  period_month: string | null;
  monthly_limit_usd: string | null;
  per_video_limit_usd: string | null;
  research_credit_limit: number | null;
}
