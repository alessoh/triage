export interface ScoreResult {
  name: string;
  score: number | null;
  fired: boolean;
  risk_band?: string | null;
  contributing: string[];
  inputs: Record<string, unknown>;
  summary: string;
  missing_inputs?: string[];
  score_range?: [number, number] | null;
}

export interface DifferentialItem {
  condition: string;
  rationale: string;
  urgency: "immediate" | "urgent" | "consider";
}

export interface Packet {
  packet_id: string;
  created_at: string;
  snapshot: Record<string, unknown>;
  scores: Record<string, ScoreResult>;
  differential: DifferentialItem[];
  esi_level: number | null;
  esi_summary: string;
  persistence_warning?: string;
}

export interface DiarizedSegment {
  speaker: string;
  text: string;
  is_final: boolean;
}
