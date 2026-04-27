import Link from "next/link";
import { notFound } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PacketView } from "@/components/PacketView";
import type { Packet } from "@/lib/types";

export const dynamic = "force-dynamic";
export const revalidate = 0;

async function loadPacket(id: string): Promise<Packet | null> {
  const base = process.env.VERCEL_URL
    ? `https://${process.env.VERCEL_URL}`
    : "http://localhost:3000";
  const res = await fetch(`${base}/api/packet?id=${encodeURIComponent(id)}`, {
    cache: "no-store",
  });
  if (res.status === 404) return null;
  if (!res.ok) {
    throw new Error(`Packet load failed: ${res.status}`);
  }
  return res.json();
}

export default async function PacketPage({
  params,
}: {
  params: { id: string };
}) {
  const packet = await loadPacket(params.id);
  if (!packet) notFound();

  return (
    <main className="mx-auto min-h-screen max-w-3xl px-5 py-8 sm:py-12">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">
            Audit trail
          </h1>
          <p className="text-sm text-[var(--muted)]">
            Stored triage packet · {packet.packet_id}
          </p>
        </div>
        <Link
          href="/"
          className="text-sm text-[var(--muted)] underline underline-offset-2"
        >
          ← back to triage
        </Link>
      </div>

      <PacketView packet={packet} showAuditLink={false} />

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Snapshot (raw)</CardTitle>
        </CardHeader>
        <CardContent>
          <pre className="overflow-x-auto whitespace-pre-wrap rounded-md bg-[var(--background)] p-3 text-xs">
            {JSON.stringify(packet.snapshot, null, 2)}
          </pre>
        </CardContent>
      </Card>

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>All scoring rules (fired and not fired)</CardTitle>
        </CardHeader>
        <CardContent>
          <pre className="overflow-x-auto whitespace-pre-wrap rounded-md bg-[var(--background)] p-3 text-xs">
            {JSON.stringify(packet.scores, null, 2)}
          </pre>
        </CardContent>
      </Card>
    </main>
  );
}
