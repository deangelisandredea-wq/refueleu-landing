export default function Home() {
  return (
    <main className="min-h-screen bg-black text-white">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="text-sm font-semibold tracking-wide">
          SAF Compliance OS
        </div>
        <nav className="hidden gap-6 text-sm text-white/80 md:flex">
          <a href="#product" className="hover:text-white">Product</a>
          <a href="#how" className="hover:text-white">How it Works</a>
          <a href="#pilot" className="hover:text-white">Pilot</a>
          <a href="#security" className="hover:text-white">Security</a>
          <a href="#faq" className="hover:text-white">FAQ</a>
        </nav>
        <a
          href="#cta"
          className="rounded-xl bg-white px-4 py-2 text-sm font-semibold text-black hover:bg-white/90"
        >
          Book a 15-minute call
        </a>
      </header>

      <section className="mx-auto max-w-6xl px-6 pt-10">
        <div className="rounded-3xl border border-white/10 bg-white/5 p-10 shadow-lg">
          <p className="text-xs font-semibold uppercase tracking-widest text-white/60">
            UK + EU
          </p>
          <h1 className="mt-3 text-3xl font-semibold leading-tight md:text-5xl">
            Audit-ready SAF compliance packs — with proof for every number.
          </h1>
          <p className="mt-4 max-w-3xl text-base leading-relaxed text-white/75 md:text-lg">
            We turn invoices, uplift/delivery records, and sustainability certificates into a
            clean delivery ledger, automated checks, and a one-click audit pack. Every metric is
            traceable back to source documents. If proof is missing, export is blocked.
          </p>

          <div className="mt-7 flex flex-col gap-3 sm:flex-row">
            <a
              href="#cta"
              className="rounded-xl bg-white px-5 py-3 text-center text-sm font-semibold text-black hover:bg-white/90"
            >
              Book a 15-minute call
            </a>
            <a
              href="#sample"
              className="rounded-xl border border-white/15 bg-transparent px-5 py-3 text-center text-sm font-semibold text-white/90 hover:bg-white/5"
            >
              See a sample audit pack (redacted)
            </a>
          </div>

          <p className="mt-5 text-xs text-white/50">
            Evidence packaging, reconciliation, calculations, and risk flags. Not legal certification.
          </p>
        </div>
      </section>

      <section id="product" className="mx-auto max-w-6xl px-6 pt-14">
        <h2 className="text-xl font-semibold">Problem</h2>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          {[
            "Documents sit across email, PDFs, and spreadsheets.",
            "Certificates go missing or do not match deliveries.",
            "Volumes conflict between invoices and uplift records.",
            "Audit preparation becomes a manual, high-risk exercise."
          ].map((t) => (
            <div key={t} className="rounded-2xl border border-white/10 bg-white/5 p-5 text-white/80">
              {t}
            </div>
          ))}
        </div>
      </section>

      <section id="how" className="mx-auto max-w-6xl px-6 pt-14">
        <h2 className="text-xl font-semibold">How it works</h2>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {[
            { title: "Evidence Vault", body: "Upload documents into a single, permissioned workspace." },
            { title: "AI Extraction + Review", body: "Extract key fields with confidence scoring and a review queue." },
            { title: "Reconciliation", body: "Match documents into normalized deliveries with certificate linkage." },
            { title: "Policy Checks (UK + EU)", body: "Run jurisdiction-specific checks for a reporting period." },
            { title: "Audit Pack Export", body: "Generate PDF + evidence index where every number links to sources." },
            { title: "No proof, no export", body: "Exports are blocked until the system can prove every metric." }
          ].map((x) => (
            <div key={x.title} className="rounded-2xl border border-white/10 bg-white/5 p-5">
              <h3 className="text-sm font-semibold text-white">{x.title}</h3>
              <p className="mt-2 text-sm text-white/70">{x.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="pilot" className="mx-auto max-w-6xl px-6 pt-14">
        <h2 className="text-xl font-semibold">Pilot</h2>
        <div className="mt-4 rounded-3xl border border-white/10 bg-white/5 p-8">
          <p className="text-white/80">
            <span className="font-semibold text-white">30-day paid pilot.</span> Scope: 1 entity, up to 3 airports,
            1 reporting period (default: last quarter). Deliverables include delivery ledger, compliance checks,
            exceptions, and one-click audit pack export. First pack delivered within <span className="font-semibold text-white">48 hours</span> after
            documents are received.
          </p>
        </div>
      </section>

      <section id="security" className="mx-auto max-w-6xl px-6 pt-14">
        <h2 className="text-xl font-semibold">Security and governance</h2>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          {[
            "Role-based access (Admin / Analyst / Auditor / Viewer).",
            "Immutable audit logging for approvals, edits, and exports.",
            "Policy versioning stored per compliance run for auditability.",
            "Tenant isolation and configurable retention policies (pilot)."
          ].map((t) => (
            <div key={t} className="rounded-2xl border border-white/10 bg-white/5 p-5 text-white/80">
              {t}
            </div>
          ))}
        </div>
      </section>

      <section id="faq" className="mx-auto max-w-6xl px-6 pb-16 pt-14">
        <h2 className="text-xl font-semibold">FAQ</h2>
        <div className="mt-4 space-y-3">
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <p className="text-sm font-semibold">Do you certify legal compliance?</p>
            <p className="mt-2 text-sm text-white/70">
              No. We provide evidence packaging, reconciliation, calculations, and risk flags.
              Legal certification remains with your internal team or advisers.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <p className="text-sm font-semibold">What documents do you need?</p>
            <p className="mt-2 text-sm text-white/70">
              Invoices, uplift/delivery records, sustainability certificates, and relevant batch or mass-balance statements.
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <p className="text-sm font-semibold">What happens if proof is missing?</p>
            <p className="mt-2 text-sm text-white/70">
              The system creates an exception ticket and blocks export until the missing links are resolved.
            </p>
          </div>
        </div>

        <div id="cta" className="mt-10 rounded-3xl border border-white/10 bg-white/5 p-8">
          <h3 className="text-lg font-semibold">Get an audit-ready SAF compliance pack in 48 hours (pilot).</h3>
          <p className="mt-2 text-sm text-white/70">
            Replace manual spreadsheets with a traceable evidence pack for UK + EU reporting.
          </p>
          <div className="mt-5 flex flex-col gap-3 sm:flex-row">
            <a
              href="mailto:hello@yourdomain.com?subject=SAF%20Compliance%20OS%20Pilot%20Request"
              className="rounded-xl bg-white px-5 py-3 text-center text-sm font-semibold text-black hover:bg-white/90"
            >
              Email to book a call
            </a>
            <a
              href="#"
              className="rounded-xl border border-white/15 bg-transparent px-5 py-3 text-center text-sm font-semibold text-white/90 hover:bg-white/5"
            >
              Add Calendly link later
            </a>
          </div>
          <p className="mt-4 text-xs text-white/50">
            Replace hello@yourdomain.com with your real email and add a booking link when ready.
          </p>
        </div>
      </section>
    </main>
  );
}
