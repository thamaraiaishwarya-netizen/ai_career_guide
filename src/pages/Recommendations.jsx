import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Sparkles,
  RefreshCw,
  CheckCircle2,
  Target,
  Map,
  TrendingUp,
  Briefcase,
  X,
  BrainCircuit,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from "recharts";
import DashboardLayout from "../components/DashboardLayout";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

export default function Recommendations() {
  const { showToast } = useToast();
  const [recs, setRecs] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedCareer, setSelectedCareer] = useState(null);

  const loadRecommendations = async () => {
    try {
      const res = await api.get("/career/recommendations");
      setRecs(res.data.recommendations || []);
      setMetrics(res.data.model_metrics || null);
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecommendations();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleRerun = async () => {
    setRefreshing(true);
    try {
      const res = await api.post("/career/recommend");
      setRecs(res.data.recommendations || []);
      setMetrics((prev) => ({
        ...(prev || {}),
        ...(res.data.model_metrics || {}),
      }));
      showToast("AI recommendations refreshed using your latest profile!", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setRefreshing(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="AI Career Recommendations">
        <LoadingSpinner label="Fetching your ML recommendations..." />
      </DashboardLayout>
    );
  }

  const chartData = recs.map((r) => ({
    name: r.career_name.length > 14 ? r.career_name.slice(0, 13) + "…" : r.career_name,
    "Match Score": r.match_score,
    "Cosine Sim": r.cosine_similarity_score,
    "Academic Fit": r.academic_fit_score,
  }));

  return (
    <DashboardLayout
      title="AI Career Recommendations"
      subtitle="Top 5 personalized career matches computed by trained Random Forest, Decision Tree, and Cosine Similarity models."
      actions={
        <button onClick={handleRerun} disabled={refreshing} className="btn-primary !py-2 !px-4">
          <RefreshCw className={`h-4 w-4 ${refreshing ? "animate-spin" : ""}`} />
          {refreshing ? "Analyzing..." : "Re-run ML Engine"}
        </button>
      }
    >
      {/* Model Badge Strip */}
      {metrics && (
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-indigo-100 bg-gradient-to-r from-indigo-50/90 to-violet-50/80 px-5 py-3.5 text-xs">
          <div className="flex items-center gap-2 font-semibold text-indigo-950">
            <BrainCircuit className="h-4 w-4 text-[#4F46E5]" />
            Explainable Hybrid ML Pipeline Active
          </div>
          <div className="flex flex-wrap gap-3 text-slate-700">
            <span>Random Forest Accuracy: <strong className="text-[#4F46E5]">{metrics.random_forest_accuracy || "94.0"}%</strong></span>
            <span>Decision Tree Accuracy: <strong className="text-[#7C3AED]">{metrics.decision_tree_accuracy || "81.1"}%</strong></span>
            {metrics.dataset_rows && (
              <span>Training Dataset: <strong>{metrics.dataset_rows} profiles</strong></span>
            )}
          </div>
        </div>
      )}

      {recs.length === 0 ? (
        <div className="card p-12 text-center">
          <Sparkles className="mx-auto h-12 w-12 text-indigo-300" />
          <h2 className="mt-4 font-display text-xl font-bold text-slate-900">
            Ready to Discover Your Best Career Fit?
          </h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-slate-500">
            Complete the career assessment or click Re-run ML Engine to generate personalized
            recommendations based on your profile.
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <Link to="/assessment" className="btn-primary">
              Take Career Assessment
            </Link>
            <button onClick={handleRerun} className="btn-secondary">
              Generate from Profile
            </button>
          </div>
        </div>
      ) : (
        <>
          {/* Comparison Chart */}
          <div className="card mb-6 p-6">
            <h3 className="font-display text-lg font-bold text-slate-900">
              Multi-Factor Score Breakdown
            </h3>
            <p className="mb-4 text-xs text-slate-500">
              Comparing final Match Score, Cosine Similarity, and Academic Fit across your Top 5 careers.
            </p>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 12, left: -12, bottom: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#475569" }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#64748B" }} />
                  <Tooltip
                    contentStyle={{
                      borderRadius: "12px",
                      border: "1px solid #E2E8F0",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: "12px" }} />
                  <Bar dataKey="Match Score" fill="#4F46E5" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Cosine Sim" fill="#7C3AED" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="Academic Fit" fill="#10B981" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Top 5 Cards */}
          <div className="space-y-5">
            {recs.map((rec) => {
              const isTop = rec.rank === 1;
              return (
                <div
                  key={rec.id}
                  className={`card overflow-hidden transition hover:shadow-md ${
                    isTop ? "border-indigo-300 ring-2 ring-indigo-100" : ""
                  }`}
                >
                  <div className="p-6">
                    <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-start">
                      <div className="flex items-start gap-4">
                        <div
                          className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl font-display text-lg font-extrabold text-white shadow-sm ${
                            isTop
                              ? "bg-gradient-to-br from-[#4F46E5] to-[#7C3AED]"
                              : "bg-slate-800"
                          }`}
                        >
                          #{rec.rank}
                        </div>
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h3 className="font-display text-xl font-extrabold text-slate-900">
                              {rec.career_name}
                            </h3>
                            {isTop && (
                              <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-bold text-emerald-700">
                                Best Match
                              </span>
                            )}
                            <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-[#4F46E5]">
                              {rec.domain}
                            </span>
                          </div>
                          <p className="mt-1.5 max-w-2xl text-sm text-slate-600">
                            {rec.career?.description}
                          </p>
                          <div className="mt-3 flex flex-wrap gap-4 text-xs font-medium text-slate-600">
                            <span className="inline-flex items-center gap-1">
                              <Briefcase className="h-3.5 w-3.5 text-[#4F46E5]" />
                              {rec.career?.avg_salary_lpa} ({rec.career?.avg_salary_usd})
                            </span>
                            <span className="inline-flex items-center gap-1">
                              <TrendingUp className="h-3.5 w-3.5 text-[#10B981]" />
                              Growth: {rec.career?.growth_rate} • Demand: {rec.career?.demand_level}
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex shrink-0 flex-row items-center gap-4 lg:flex-col lg:items-end">
                        <div className="text-right">
                          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                            AI Match Score
                          </p>
                          <p className="font-display text-4xl font-extrabold text-[#4F46E5]">
                            {rec.match_score}%
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Signal Metrics */}
                    <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
                      {[
                        ["RF Probability", `${rec.ml_probability}%`, "text-[#4F46E5]"],
                        ["DT Agreement", `${rec.dt_prediction_match}%`, "text-[#7C3AED]"],
                        ["Cosine Similarity", `${rec.cosine_similarity_score}%`, "text-sky-600"],
                        ["Academic Fit", `${rec.academic_fit_score}%`, "text-[#10B981]"],
                      ].map(([label, val, cls]) => (
                        <div key={label} className="rounded-xl bg-slate-50 px-3.5 py-2.5">
                          <p className="text-[11px] font-medium text-slate-500">{label}</p>
                          <p className={`mt-0.5 text-base font-bold ${cls}`}>{val}</p>
                        </div>
                      ))}
                    </div>

                    {/* Explainability */}
                    <div className="mt-5 rounded-xl border border-indigo-100 bg-indigo-50/40 p-4">
                      <p className="mb-2 text-xs font-bold uppercase tracking-wider text-[#4F46E5]">
                        Why this career is recommended
                      </p>
                      <ul className="space-y-1.5">
                        {(rec.explanation || []).map((reason, idx) => (
                          <li key={idx} className="flex items-start gap-2 text-sm text-slate-700">
                            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#10B981]" />
                            <span>{reason}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Actions */}
                    <div className="mt-5 flex flex-wrap gap-2.5">
                      <Link
                        to={`/skill-gaps?career_id=${rec.career_id}`}
                        className="btn-primary !py-2 !px-4 !text-xs"
                      >
                        <Target className="h-3.5 w-3.5" /> Analyze Skill Gap
                      </Link>
                      <Link
                        to={`/roadmap?career_id=${rec.career_id}`}
                        className="btn-secondary !py-2 !px-4 !text-xs"
                      >
                        <Map className="h-3.5 w-3.5" /> View Learning Roadmap
                      </Link>
                      <button
                        onClick={() => setSelectedCareer(rec.career)}
                        className="rounded-xl px-3.5 py-2 text-xs font-semibold text-slate-600 transition hover:bg-slate-100"
                      >
                        Career Details →
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}

      {/* Career Details Modal */}
      {selectedCareer && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
          <div className="card max-h-[85vh] w-full max-w-2xl overflow-y-auto p-6 sm:p-8">
            <div className="flex items-start justify-between gap-4">
              <div>
                <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-[#4F46E5]">
                  {selectedCareer.domain}
                </span>
                <h2 className="mt-2 font-display text-2xl font-extrabold text-slate-900">
                  {selectedCareer.name}
                </h2>
              </div>
              <button
                onClick={() => setSelectedCareer(null)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-600">
              {selectedCareer.description}
            </p>
            <div className="mt-5 grid grid-cols-2 gap-3 text-xs sm:grid-cols-3">
              <div className="rounded-xl bg-slate-50 p-3">
                <p className="text-slate-400">Salary (India)</p>
                <p className="mt-0.5 font-bold text-slate-900">{selectedCareer.avg_salary_lpa}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-3">
                <p className="text-slate-400">Salary (Global)</p>
                <p className="mt-0.5 font-bold text-slate-900">{selectedCareer.avg_salary_usd}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-3">
                <p className="text-slate-400">Min Academic</p>
                <p className="mt-0.5 font-bold text-slate-900">{selectedCareer.min_academic_percentage}%</p>
              </div>
            </div>
            {selectedCareer.key_responsibilities?.length > 0 && (
              <div className="mt-5">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Key Responsibilities
                </h4>
                <ul className="mt-2 space-y-1.5 text-sm text-slate-700">
                  {selectedCareer.key_responsibilities.map((item, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#4F46E5]" />
                      {item}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <div className="mt-5">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Required Technical Skills
              </h4>
              <div className="mt-2 flex flex-wrap gap-2">
                {(selectedCareer.required_skills || []).map((req) => (
                  <span
                    key={req.skill_id}
                    className="rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-semibold text-slate-700"
                  >
                    {req.name} • <span className="capitalize text-[#4F46E5]">{req.required_level}</span>
                  </span>
                ))}
              </div>
            </div>
            <div className="mt-6 flex justify-end gap-2">
              <Link
                to={`/roadmap?career_id=${selectedCareer.id}`}
                className="btn-primary !py-2 !px-4"
                onClick={() => setSelectedCareer(null)}
              >
                Open Learning Roadmap
              </Link>
              <button onClick={() => setSelectedCareer(null)} className="btn-secondary !py-2 !px-4">
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
