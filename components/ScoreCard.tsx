import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { ScoreResult } from "@/lib/types";

interface Props {
  score: ScoreResult;
}

function bandVariant(score: ScoreResult): "danger" | "warning" | "muted" {
  if (!score.fired) return "muted";
  if (score.risk_band === "high" || score.risk_band === "level_1")
    return "danger";
  return "warning";
}

export function ScoreCard({ score }: Props) {
  const variant = bandVariant(score);
  const rangeText =
    score.score_range && (score.score === null || score.missing_inputs?.length)
      ? `range ${score.score_range[0]}–${score.score_range[1]}`
      : null;
  return (
    <Card className={score.fired ? "border-l-4 border-l-[var(--danger)]" : ""}>
      <CardHeader className="flex flex-row items-center justify-between gap-2">
        <CardTitle>{score.name}</CardTitle>
        <div className="flex items-center gap-2">
          {score.score !== null && (
            <span className="text-sm font-mono text-[var(--muted)]">
              {String(score.score)}
            </span>
          )}
          {rangeText && (
            <span className="text-xs text-[var(--muted)]">{rangeText}</span>
          )}
          <Badge variant={variant}>{score.fired ? "FIRED" : "no fire"}</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <p className="mb-2 text-sm">{score.summary}</p>
        {score.contributing.length > 0 && (
          <ul className="ml-4 list-disc text-xs text-[var(--muted)]">
            {score.contributing.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>
        )}
        {score.missing_inputs && score.missing_inputs.length > 0 && (
          <p className="mt-2 text-xs text-[var(--warning)]">
            Inputs still required: {score.missing_inputs.join(", ")}
          </p>
        )}
      </CardContent>
    </Card>
  );
}
