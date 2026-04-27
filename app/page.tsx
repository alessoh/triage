import { TriageInterview } from "@/components/TriageInterview";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function Home() {
  return (
    <main className="mx-auto min-h-screen max-w-3xl px-5 py-8 sm:py-12">
      <header className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Triage</h1>
        <p className="mt-2 text-sm text-[var(--muted)]">
          A research copilot that listens to your triage interview, builds a
          structured summary for the receiving doctor, and flags warning
          signs that should not be missed.
        </p>
        <p className="mt-2 text-sm text-[var(--muted)]">
          Triage does not make medical decisions. Your nurse and doctor do.
          This tool is decision support, not decision automation.
        </p>
      </header>

      <Card className="mb-4">
        <CardHeader>
          <CardTitle>Before you start — what to share</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <p>
            The more specific you are, the more useful the summary. Tap{" "}
            <strong>Start interview</strong>, speak naturally, and try to
            cover as many of the points below as you can:
          </p>
          <ul className="ml-5 list-disc space-y-1.5">
            <li>
              <strong>What is wrong</strong>, in your own words — the main
              reason you came in today.
            </li>
            <li>
              <strong>When it started</strong>, as exactly as you remember.
              Time of onset matters most for sudden weakness, slurred speech,
              vision changes, or chest pain — it can change which treatments
              are still an option.
            </li>
            <li>
              <strong>How bad it is</strong> — pain on a 0 to 10 scale, and
              whether the symptom has been getting worse, better, or staying
              the same.
            </li>
            <li>
              <strong>Vital signs you know</strong> — recent temperature,
              blood pressure, heart rate, oxygen level. Say the actual numbers
              if you have them.
            </li>
            <li>
              <strong>Past medical history</strong> — diabetes, high blood
              pressure, heart disease, prior stroke or TIA, recent surgery
              (within the last month), cancer, pregnancy.
            </li>
            <li>
              <strong>Medications</strong> — especially blood thinners
              (warfarin, apixaban, rivaroxaban), insulin, heart medications,
              steroids, chemotherapy.
            </li>
            <li>
              <strong>Allergies</strong>, especially to medications.
            </li>
            <li>
              <strong>Anything that worries you</strong>. Gut feeling counts.
              &ldquo;This feels different from anything I&rsquo;ve had
              before&rdquo; is useful clinical information.
            </li>
          </ul>
          <p className="text-xs text-[var(--muted)]">
            When you have covered the important points, tap{" "}
            <strong>End interview</strong>. The summary appears in 5 to 8
            seconds.
          </p>
        </CardContent>
      </Card>

      <TriageInterview />

      <Card className="mt-4">
        <CardHeader>
          <CardTitle>Understanding the results</CardTitle>
        </CardHeader>
        <CardContent className="space-y-5 text-sm">
          <section>
            <h3 className="font-semibold">ESI level (1 to 5)</h3>
            <p className="mt-1 text-[var(--muted)]">
              The Emergency Severity Index is the priority number used in
              U.S. emergency departments. A lower number means the team
              should see you sooner.
            </p>
            <ul className="ml-5 mt-2 list-disc space-y-0.5 text-[var(--muted)]">
              <li>
                <strong className="text-[var(--foreground)]">ESI 1</strong> —
                Immediate threat to life. Seen right now.
              </li>
              <li>
                <strong className="text-[var(--foreground)]">ESI 2</strong> —
                High-risk situation. Should be seen within minutes.
              </li>
              <li>
                <strong className="text-[var(--foreground)]">ESI 3</strong> —
                Stable, but likely needs labs or imaging.
              </li>
              <li>
                <strong className="text-[var(--foreground)]">ESI 4</strong> —
                Stable, needs one simple resource (for example, an x-ray for
                a sprain).
              </li>
              <li>
                <strong className="text-[var(--foreground)]">ESI 5</strong> —
                Minor problem, no resources needed.
              </li>
            </ul>
          </section>

          <section>
            <h3 className="font-semibold">Differentials</h3>
            <p className="mt-1 text-[var(--muted)]">
              A short list of serious conditions worth ruling out, given what
              you described. These are <em>possibilities for the doctor to
              consider</em>, not a diagnosis. The doctor decides which apply
              after their own exam and any tests.
            </p>
          </section>

          <section>
            <h3 className="font-semibold">Fired scores</h3>
            <p className="mt-1 text-[var(--muted)]">
              Triage runs your information through standard bedside scoring
              tools used in real emergency rooms. A &ldquo;fired&rdquo; score
              means your pattern matches a recognized warning sign — it does{" "}
              <strong>not</strong> mean you have that condition. It tells the
              doctor: &ldquo;rule this out quickly.&rdquo;
            </p>
            <ul className="ml-5 mt-2 list-disc space-y-0.5 text-[var(--muted)]">
              <li>
                <strong className="text-[var(--foreground)]">qSOFA</strong> —
                warning sign for severe infection (sepsis).
              </li>
              <li>
                <strong className="text-[var(--foreground)]">NEWS2</strong> —
                overall severity of illness from vital signs.
              </li>
              <li>
                <strong className="text-[var(--foreground)]">BE-FAST</strong>{" "}
                — warning sign for stroke (Balance, Eyes, Face, Arms, Speech,
                Time).
              </li>
              <li>
                <strong className="text-[var(--foreground)]">HEART</strong> —
                warning sign for heart attack in patients with chest pain.
              </li>
              <li>
                <strong className="text-[var(--foreground)]">Wells</strong> —
                warning sign for a blood clot in the lung.
              </li>
            </ul>
            <p className="mt-2 text-[var(--muted)]">
              When a score fires, the summary shows the doctor the exact
              numbers and answers that triggered it, so they can act on the
              underlying data — not on the score alone.
            </p>
          </section>

          <section>
            <h3 className="font-semibold">If you feel worse</h3>
            <p className="mt-1 text-[var(--muted)]">
              Tell the staff immediately if anything new starts: chest
              pressure that will not go away, trouble breathing, sudden
              weakness or numbness, slurred speech, the worst headache of
              your life, or pain that is rapidly getting worse. Do not wait
              for this tool, and do not wait to be called.
            </p>
          </section>
        </CardContent>
      </Card>

      <footer className="mt-10 text-xs text-[var(--muted)]">
        Research prototype. Not a regulated medical device. The nurse and
        doctor make all clinical decisions.
      </footer>
    </main>
  );
}
