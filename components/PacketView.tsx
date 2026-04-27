import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScoreCard } from "./ScoreCard";
import { DifferentialList } from "./DifferentialList";
import type { Packet } from "@/lib/types";

interface Props {
  packet: Packet;
  showAuditLink?: boolean;
}

const ESI_LABEL: Record<number, string> = {
  1: "Immediate threat",
  2: "High-risk situation",
  3: "Multiple resources",
  4: "Single resource",
  5: "No resources",
};

function esiVariant(level: number | null): "danger" | "warning" | "muted" {
  if (level === 1 || level === 2) return "danger";
  if (level === 3) return "warning";
  return "muted";
}

export function PacketView({ packet, showAuditLink = true }: Props) {
  const scoreEntries = Object.values(packet.scores).filter(
    (s) => s.name !== "ESI",
  );
  scoreEntries.sort((a, b) => Number(b.fired) - Number(a.fired));
  const esi = packet.esi_level;

  return (
    <div className="space-y-4">
      <Card className="border-l-8 border-l-[var(--danger)]">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg">Recommended ESI</CardTitle>
            <Badge variant={esiVariant(esi)}>
              ESI {esi ?? "—"}
              {esi !== null && esi in ESI_LABEL ? ` · ${ESI_LABEL[esi]}` : ""}
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-sm">{packet.esi_summary}</p>
          {packet.scores.ESI?.contributing?.length > 0 && (
            <ul className="ml-4 mt-2 list-disc text-xs text-[var(--muted)]">
              {packet.scores.ESI.contributing.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>

      <DifferentialList items={packet.differential} />

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        {scoreEntries.map((s) => (
          <ScoreCard key={s.name} score={s} />
        ))}
      </div>

      <div className="flex items-center justify-between text-xs text-[var(--muted)]">
        <span>
          Packet ID:{" "}
          <span className="font-mono text-[var(--foreground)]">
            {packet.packet_id}
          </span>{" "}
          · Created {new Date(packet.created_at).toLocaleString()}
        </span>
        {showAuditLink && (
          <Link
            href={`/packet/${packet.packet_id}`}
            className="underline underline-offset-2"
          >
            View audit trail →
          </Link>
        )}
      </div>

      {packet.persistence_warning && (
        <p className="rounded-md border border-[var(--warning)] p-2 text-xs text-[var(--warning)]">
          {packet.persistence_warning}
        </p>
      )}
    </div>
  );
}
