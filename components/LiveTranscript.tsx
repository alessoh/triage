"use client";

import * as React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { DiarizedSegment } from "@/lib/types";

interface Props {
  segments: DiarizedSegment[];
  partial?: DiarizedSegment | null;
}

export function LiveTranscript({ segments, partial }: Props) {
  const ref = React.useRef<HTMLDivElement>(null);
  React.useEffect(() => {
    ref.current?.scrollTo({
      top: ref.current.scrollHeight,
      behavior: "smooth",
    });
  }, [segments, partial]);
  return (
    <Card>
      <CardHeader>
        <CardTitle>Live transcript</CardTitle>
      </CardHeader>
      <CardContent>
        <div
          ref={ref}
          className="h-72 overflow-y-auto rounded-md border border-[var(--border)] bg-[var(--background)] p-3 text-sm"
        >
          {segments.length === 0 && !partial && (
            <p className="text-[var(--muted)]">
              Speak naturally; transcription will appear here.
            </p>
          )}
          {segments.map((s, i) => (
            <div key={i} className="mb-2">
              <Badge variant="muted" className="mr-2 align-middle">
                {s.speaker}
              </Badge>
              <span>{s.text}</span>
            </div>
          ))}
          {partial && (
            <div className="opacity-60">
              <Badge variant="muted" className="mr-2 align-middle">
                {partial.speaker}
              </Badge>
              <span>{partial.text}</span>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
