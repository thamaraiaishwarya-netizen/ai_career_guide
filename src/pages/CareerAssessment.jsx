import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ClipboardCheck,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  History,
  CheckCircle2,
  BrainCircuit,
} from "lucide-react";
import DashboardLayout from "../components/DashboardLayout";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

const SECTION_ORDER = [
  { key: "technical_interest", title: "Technical Interests", desc: "Share what excites you most about technology." },
  { key: "programming", title: "Programming Knowledge", desc: "Quick core CS & coding concept check." },
  { key: "logical_reasoning", title: "Logical Reasoning", desc: "Evaluate analytical and pattern-recognition skills." },
  { key: "problem_solving", title: "Problem Solving", desc: "Real-world engineering & debugging scenarios." },
  { key: "communication", title: "Communication Skills", desc: "Collaboration, documentation, and stakeholder clarity." },
  { key: "preferences", title: "Domain & Work Preferences", desc: "Choose your preferred career domains and work style." },
];

export default function CareerAssessment() {
  const navigate = useNavigate();
  const { showToast } = useToast();

  const [tab, setTab] = useState("take");
  const [questions, setQuestions] = useState([]);
  const [domains, setDomains] = useState([]);
  const [workPrefs, setWorkPrefs] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [selectedDomains, setSelectedDomains] = useState([]);
  const [workPref, setWorkPref] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [qRes, hRes] = await Promise.all([
          api.get("/student/assessment-questions"),
          api.get("/student/assessments"),
        ]);
        setQuestions(qRes.data.questions || []);
        setDomains(qRes.data.domains || []);
        setWorkPrefs(qRes.data.work_preferences || []);
        setWorkPref(qRes.data.work_preferences?.[0] || "Coding & Building Systems");
        setHistory(hRes.data.assessments || []);
      } catch (err) {
        showToast(getErrorMessage(err), "error");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [showToast]);

  const currentSection = SECTION_ORDER[step];
  const sectionQuestions = questions.filter((q) => q.category === currentSection.key);

  const toggleDomain = (domain) => {
    setSelectedDomains((prev) =>
      prev.includes(domain) ? prev.filter((d) => d !== domain) : [...prev, domain]
    );
  };

  const canProceed = () => {
    if (currentSection.key === "preferences") {
      return selectedDomains.length > 0 && Boolean(workPref);
    }
    return sectionQuestions.every((q) => Boolean(answers[q.id]));
  };

  const handleSubmit = async () => {
    if (selectedDomains.length === 0) {
      showToast("Please select at least one preferred domain.", "error");
      return;
    }
    setSubmitting(true);
    try {
      const formattedAnswers = Object.entries(answers).map(([question_id, selected_option]) => ({
        question_id,
        selected_option,
      }));
      await api.post("/student/assessment", {
        answers: formattedAnswers,
        preferred_domains: selectedDomains,
        work_preference: workPref,
      });
      showToast("Assessment complete! Your AI recommendations are ready.", "success");
      navigate("/recommendations");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Career Assessment">
        <LoadingSpinner label="Loading assessment questions..." />
      </DashboardLayout>
    );
  }

  const progressPct = Math.round(((step + 1) / SECTION_ORDER.length) * 100);

  return (
    <DashboardLayout
      title="Career Assessment"
      subtitle="A structured 6-step aptitude, interest, and preference evaluation powered by ML."
      actions={
        <div className="flex rounded-xl bg-slate-100 p-1">
          <button
            onClick={() => setTab("take")}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              tab === "take" ? "bg-white text-[#4F46E5] shadow-sm" : "text-slate-600"
            }`}
          >
            <ClipboardCheck className="h-3.5 w-3.5" /> Assessment
          </button>
          <button
            onClick={() => setTab("history")}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              tab === "history" ? "bg-white text-[#4F46E5] shadow-sm" : "text-slate-600"
            }`}
          >
            <History className="h-3.5 w-3.5" /> History ({history.length})
          </button>
        </div>
      }
    >
      {tab === "history" ? (
        <div className="space-y-4">
          {history.length === 0 ? (
            <div className="card p-10 text-center">
              <History className="mx-auto h-10 w-10 text-slate-300" />
              <p className="mt-3 text-sm font-semibold text-slate-700">No assessments completed yet.</p>
              <button onClick={() => setTab("take")} className="btn-primary mt-4">
                Start Your First Assessment
              </button>
            </div>
          ) : (
            history.map((a) => (
              <div key={a.id} className="card p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                      Completed {new Date(a.completed_at).toLocaleString()}
                    </p>
                    <h3 className="mt-1 font-display text-lg font-bold text-slate-900">
                      Overall Score: <span className="text-[#4F46E5]">{a.overall_score}%</span>
                    </h3>
                    <p className="mt-0.5 text-xs text-slate-500">
                      Work Style: {a.work_preference} • Domains: {(a.preferred_domains || []).join(", ")}
                    </p>
                  </div>
                  <div className="grid grid-cols-5 gap-2 text-center">
                    {[
                      ["Tech", a.technical_interest_score],
                      ["Code", a.programming_score],
                      ["Logic", a.logical_reasoning_score],
                      ["Solve", a.problem_solving_score],
                      ["Comm", a.communication_score],
                    ].map(([label, val]) => (
                      <div key={label} className="rounded-xl bg-slate-50 px-3 py-2">
                        <p className="text-[10px] font-semibold uppercase text-slate-400">{label}</p>
                        <p className="text-sm font-bold text-slate-800">{val}%</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      ) : (
        <div className="mx-auto max-w-3xl">
          {/* Progress header */}
          <div className="card mb-6 p-5">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-[#4F46E5]">
                Step {step + 1} of {SECTION_ORDER.length}: {currentSection.title}
              </span>
              <span className="text-slate-500">{progressPct}%</span>
            </div>
            <div className="mt-2.5 h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-gradient-to-r from-[#4F46E5] to-[#7C3AED] transition-all duration-300"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <div className="mt-3 flex gap-1.5">
              {SECTION_ORDER.map((sec, idx) => (
                <button
                  key={sec.key}
                  type="button"
                  onClick={() => idx <= step && setStep(idx)}
                  className={`h-1.5 flex-1 rounded-full transition ${
                    idx < step
                      ? "bg-[#10B981]"
                      : idx === step
                      ? "bg-[#4F46E5]"
                      : "bg-slate-200"
                  }`}
                  title={sec.title}
                />
              ))}
            </div>
          </div>

          {/* Section Card */}
          <div className="card animate-fade-in p-6 sm:p-8">
            <div className="mb-6 flex items-start gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-[#4F46E5]">
                <BrainCircuit className="h-5 w-5" />
              </div>
              <div>
                <h2 className="font-display text-xl font-bold text-slate-900">
                  {currentSection.title}
                </h2>
                <p className="text-sm text-slate-500">{currentSection.desc}</p>
              </div>
            </div>

            {currentSection.key !== "preferences" ? (
              <div className="space-y-6">
                {sectionQuestions.map((q, qi) => (
                  <div key={q.id} className="rounded-2xl border border-slate-100 bg-slate-50/70 p-4 sm:p-5">
                    <p className="text-sm font-semibold text-slate-900">
                      <span className="mr-2 text-[#4F46E5]">Q{qi + 1}.</span>
                      {q.question}
                    </p>
                    <div className="mt-3.5 space-y-2">
                      {q.options.map((opt) => {
                        const selected = answers[q.id] === opt.label;
                        return (
                          <button
                            key={opt.label}
                            type="button"
                            onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: opt.label }))}
                            className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-left text-sm transition ${
                              selected
                                ? "border-[#4F46E5] bg-indigo-50 font-semibold text-indigo-950 shadow-sm"
                                : "border-slate-200 bg-white text-slate-700 hover:border-indigo-200 hover:bg-indigo-50/30"
                            }`}
                          >
                            <span
                              className={`flex h-5 w-5 shrink-0 items-center justify-center rounded-full border ${
                                selected
                                  ? "border-[#4F46E5] bg-[#4F46E5] text-white"
                                  : "border-slate-300 bg-white"
                              }`}
                            >
                              {selected && <CheckCircle2 className="h-3.5 w-3.5" />}
                            </span>
                            <span>{opt.label}</span>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="space-y-6">
                <div>
                  <label className="label-text">Select Preferred Domains (choose 1 or more)</label>
                  <div className="mt-2 grid grid-cols-1 gap-2.5 sm:grid-cols-3">
                    {domains.map((dom) => {
                      const active = selectedDomains.includes(dom);
                      return (
                        <button
                          key={dom}
                          type="button"
                          onClick={() => toggleDomain(dom)}
                          className={`rounded-xl border px-3.5 py-3 text-left text-xs font-semibold transition ${
                            active
                              ? "border-[#4F46E5] bg-gradient-to-r from-[#4F46E5] to-[#7C3AED] text-white shadow-soft"
                              : "border-slate-200 bg-white text-slate-700 hover:border-indigo-300"
                          }`}
                        >
                          {dom}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div>
                  <label className="label-text">Preferred Work Style</label>
                  <div className="mt-2 space-y-2">
                    {workPrefs.map((wp) => {
                      const active = workPref === wp;
                      return (
                        <button
                          key={wp}
                          type="button"
                          onClick={() => setWorkPref(wp)}
                          className={`flex w-full items-center gap-3 rounded-xl border px-4 py-3 text-sm font-medium transition ${
                            active
                              ? "border-[#10B981] bg-emerald-50 font-semibold text-emerald-950"
                              : "border-slate-200 bg-white text-slate-700 hover:border-emerald-200"
                          }`}
                        >
                          <CheckCircle2
                            className={`h-4 w-4 shrink-0 ${active ? "text-[#10B981]" : "text-slate-300"}`}
                          />
                          {wp}
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>
            )}

            {/* Navigation Buttons */}
            <div className="mt-8 flex items-center justify-between border-t border-slate-100 pt-5">
              <button
                type="button"
                disabled={step === 0}
                onClick={() => setStep((s) => Math.max(0, s - 1))}
                className="btn-secondary"
              >
                <ChevronLeft className="h-4 w-4" /> Previous
              </button>

              {step < SECTION_ORDER.length - 1 ? (
                <button
                  type="button"
                  disabled={!canProceed()}
                  onClick={() => setStep((s) => s + 1)}
                  className="btn-primary"
                >
                  Next Step <ChevronRight className="h-4 w-4" />
                </button>
              ) : (
                <button
                  type="button"
                  disabled={!canProceed() || submitting}
                  onClick={handleSubmit}
                  className="btn-primary !px-6"
                >
                  <Sparkles className="h-4 w-4" />
                  {submitting ? "Running AI Models..." : "Submit & Get AI Matches"}
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
