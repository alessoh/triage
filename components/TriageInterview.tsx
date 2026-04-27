"use client";

import * as React from "react";
import { Mic, Square, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { LiveTranscript } from "./LiveTranscript";
import { PacketView } from "./PacketView";
import { fetchEphemeralKey, startLiveTranscription } from "@/lib/deepgram";
import { finalizeInterview } from "@/lib/api";
import type { DiarizedSegment, Packet } from "@/lib/types";

type Status = "idle" | "starting" | "live" | "finalizing" | "done" | "error";

export function TriageInterview() {
  const [status, setStatus] = React.useState<Status>("idle");
  const [segments, setSegments] = React.useState<DiarizedSegment[]>([]);
  const [partial, setPartial] = React.useState<DiarizedSegment | null>(null);
  const [error, setError] = React.useState<string | null>(null);
  const [packet, setPacket] = React.useState<Packet | null>(null);
  const sessionRef = React.useRef<{ stop: () => Promise<void> } | null>(null);

  const reset = () => {
    setSegments([]);
    setPartial(null);
    setPacket(null);
    setError(null);
  };

  const start = async () => {
    reset();
    setStatus("starting");
    try {
      const key = await fetchEphemeralKey();
      const session = await startLiveTranscription(key, {
        onSegment: (seg) => {
          if (seg.is_final) {
            setSegments((prev) => [...prev, seg]);
            setPartial(null);
          } else {
            setPartial(seg);
          }
        },
        onError: (err) => {
          setError(err.message);
          setStatus("error");
        },
      });
      sessionRef.current = session;
      setStatus("live");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStatus("error");
    }
  };

  const end = async () => {
    setStatus("finalizing");
    try {
      await sessionRef.current?.stop();
    } catch {
      /* ignore */
    }
    sessionRef.current = null;

    const transcript = segments
      .map((s) => `${s.speaker}: ${s.text}`)
      .join("\n");
    if (!transcript.trim()) {
      setError("No transcript captured. Please try again.");
      setStatus("error");
      return;
    }

    try {
      const result = await finalizeInterview(transcript);
      setPacket(result);
      setStatus("done");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
      setStatus("error");
    }
  };

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Triage interview</CardTitle>
            <p className="text-xs text-[var(--muted)]">
              Decision support, not decision automation. Nurse retains
              clinical authority.
            </p>
          </div>
          <Badge variant={status === "live" ? "danger" : "muted"}>
            {status === "live" ? "● LIVE" : status.toUpperCase()}
          </Badge>
        </CardHeader>
        <CardContent>
          <div className="flex gap-3">
            {status === "idle" || status === "error" || status === "done" ? (
              <Button size="lg" onClick={start}>
                <Mic className="h-4 w-4" /> Start interview
              </Button>
            ) : status === "starting" ? (
              <Button size="lg" disabled>
                <Loader2 className="h-4 w-4 animate-spin" /> Connecting…
              </Button>
            ) : status === "live" ? (
              <Button size="lg" variant="danger" onClick={end}>
                <Square className="h-4 w-4" /> End interview
              </Button>
            ) : (
              <Button size="lg" disabled>
                <Loader2 className="h-4 w-4 animate-spin" /> Producing packet…
              </Button>
            )}
            {status === "done" && packet && (
              <Button variant="outline" onClick={reset}>
                New interview
              </Button>
            )}
          </div>
          {error && (
            <p className="mt-3 rounded-md border border-[var(--danger)] p-2 text-xs text-[var(--danger)]">
              {error}
            </p>
          )}
        </CardContent>
      </Card>

      {(status === "live" ||
        status === "finalizing" ||
        segments.length > 0) && (
        <LiveTranscript segments={segments} partial={partial} />
      )}

      {packet && status === "done" && <PacketView packet={packet} />}
    </div>
  );
}
