import { TriageInterview } from "@/components/TriageInterview";

export default function Home() {
  return (
    <main className="mx-auto min-h-screen max-w-3xl px-5 py-8 sm:py-12">
      <header className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight">Triage</h1>
        <p className="text-sm text-[var(--muted)]">
          Multi-agent clinical decision support for emergency department
          triage.
        </p>
      </header>
      <TriageInterview />
      <footer className="mt-10 text-xs text-[var(--muted)]">
        Research prototype. Not a regulated medical device.
      </footer>
    </main>
  );
}
