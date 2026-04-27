import type { DiarizedSegment } from "./types";

export async function fetchEphemeralKey(): Promise<string> {
  const res = await fetch("/api/deepgram-key");
  if (!res.ok) throw new Error(`Failed to fetch Deepgram token (${res.status})`);
  const data = await res.json();
  if (!data.key) throw new Error("Deepgram token response missing 'key'");
  return data.key as string;
}

export interface LiveSession {
  stop: () => Promise<void>;
  isLive: () => boolean;
}

export interface LiveSessionHandlers {
  onSegment: (segment: DiarizedSegment) => void;
  onError: (err: Error) => void;
  onClose?: () => void;
}

export async function startLiveTranscription(
  apiKey: string,
  handlers: LiveSessionHandlers,
): Promise<LiveSession> {
  const { createClient, LiveTranscriptionEvents } = await import(
    "@deepgram/sdk"
  );
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const deepgram = createClient(apiKey);
  const connection = deepgram.listen.live({
    model: "nova-2-medical",
    smart_format: true,
    diarize: true,
    language: "en-US",
    interim_results: true,
    punctuate: true,
  });

  let recorder: MediaRecorder | null = null;
  let alive = true;

  const stop = async () => {
    alive = false;
    try {
      if (recorder && recorder.state !== "inactive") {
        recorder.stop();
      }
    } catch {
      /* ignore */
    }
    try {
      connection.requestClose();
    } catch {
      /* ignore */
    }
    stream.getTracks().forEach((t) => t.stop());
  };

  connection.on(LiveTranscriptionEvents.Open, () => {
    recorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
    recorder.addEventListener("dataavailable", (event) => {
      if (event.data.size > 0 && alive) {
        connection.send(event.data);
      }
    });
    recorder.start(250);
  });

  type DeepgramTranscript = {
    is_final?: boolean;
    channel?: {
      alternatives?: Array<{
        transcript?: string;
        words?: Array<{ speaker?: number }>;
      }>;
    };
  };

  connection.on(LiveTranscriptionEvents.Transcript, (data: unknown) => {
    const d = data as DeepgramTranscript;
    const alt = d?.channel?.alternatives?.[0];
    if (!alt) return;
    const isFinal = Boolean(d?.is_final);
    const words = alt.words || [];
    if (words.length > 0) {
      const speakerLabel = `Speaker ${String.fromCharCode(
        65 + (words[0]?.speaker ?? 0),
      )}`;
      const text = alt.transcript ?? "";
      if (text && text.trim()) {
        handlers.onSegment({ speaker: speakerLabel, text, is_final: isFinal });
      }
    } else if (alt.transcript) {
      handlers.onSegment({
        speaker: "Speaker A",
        text: alt.transcript,
        is_final: isFinal,
      });
    }
  });

  connection.on(LiveTranscriptionEvents.Error, (err: unknown) => {
    const message =
      err instanceof Error ? err.message : String((err as { message?: string })?.message ?? err);
    handlers.onError(new Error(`Deepgram error: ${message}`));
  });

  connection.on(LiveTranscriptionEvents.Close, () => {
    handlers.onClose?.();
  });

  return {
    stop,
    isLive: () => alive,
  };
}
