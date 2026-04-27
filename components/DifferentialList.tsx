import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { DifferentialItem } from "@/lib/types";

interface Props {
  items: DifferentialItem[];
}

function urgencyVariant(
  u: DifferentialItem["urgency"],
): "danger" | "warning" | "muted" {
  if (u === "immediate") return "danger";
  if (u === "urgent") return "warning";
  return "muted";
}

export function DifferentialList({ items }: Props) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Differential to consider</CardTitle>
      </CardHeader>
      <CardContent>
        {items.length === 0 && (
          <p className="text-sm text-[var(--muted)]">
            No differential proposed for this snapshot.
          </p>
        )}
        <ul className="space-y-3">
          {items.map((d, i) => (
            <li
              key={i}
              className="flex items-start justify-between gap-3 rounded-md border border-[var(--border)] p-3"
            >
              <div>
                <p className="font-medium">{d.condition}</p>
                <p className="text-xs text-[var(--muted)]">{d.rationale}</p>
              </div>
              <Badge variant={urgencyVariant(d.urgency)}>{d.urgency}</Badge>
            </li>
          ))}
        </ul>
        <p className="mt-3 text-xs italic text-[var(--muted)]">
          Differential is informational. Acuity recommendation comes from the
          deterministic scoring layer below.
        </p>
      </CardContent>
    </Card>
  );
}
