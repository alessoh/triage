import type { Packet } from "./types";

export async function finalizeInterview(transcript: string): Promise<Packet> {
  const res = await fetch("/api/finalize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ transcript }),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Finalize failed: ${res.status} ${text}`);
  }
  return res.json();
}

export async function fetchPacket(id: string): Promise<Packet> {
  const res = await fetch(`/api/packet?id=${encodeURIComponent(id)}`);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Packet fetch failed: ${res.status} ${text}`);
  }
  return res.json();
}
