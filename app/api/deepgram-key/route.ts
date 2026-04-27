import { NextResponse } from "next/server";

export const runtime = "nodejs";

export async function GET() {
  const projectKey = process.env.DEEPGRAM_API_KEY;
  if (!projectKey) {
    return NextResponse.json(
      { error: "DEEPGRAM_API_KEY is not set" },
      { status: 500 },
    );
  }

  // Mint a short-lived ephemeral token via Deepgram's project API. Falls back
  // to returning the project key only when explicitly allowed via
  // DEEPGRAM_ALLOW_PROJECT_KEY=1 (development convenience). Production must
  // use ephemeral tokens.
  try {
    const projectsRes = await fetch("https://api.deepgram.com/v1/projects", {
      headers: { Authorization: `Token ${projectKey}` },
      cache: "no-store",
    });
    if (!projectsRes.ok) throw new Error(`projects ${projectsRes.status}`);
    const projects = await projectsRes.json();
    const projectId = projects?.projects?.[0]?.project_id;
    if (!projectId) throw new Error("no projects available");

    const tokenRes = await fetch(
      `https://api.deepgram.com/v1/projects/${projectId}/keys`,
      {
        method: "POST",
        headers: {
          Authorization: `Token ${projectKey}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          comment: "Triage ephemeral key",
          scopes: ["usage:write"],
          time_to_live_in_seconds: 60,
        }),
      },
    );
    if (!tokenRes.ok) throw new Error(`token ${tokenRes.status}`);
    const tokenJson = await tokenRes.json();
    if (!tokenJson?.key) throw new Error("token response missing key");
    return NextResponse.json({ key: tokenJson.key });
  } catch (err: unknown) {
    if (process.env.DEEPGRAM_ALLOW_PROJECT_KEY === "1") {
      return NextResponse.json({ key: projectKey });
    }
    const message = err instanceof Error ? err.message : String(err);
    return NextResponse.json(
      { error: `Failed to mint ephemeral Deepgram key: ${message}` },
      { status: 500 },
    );
  }
}
