import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Target, CheckCircle2, AlertTriangle, XCircle, Map, ArrowRight } from "lucide-react";
import {
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  Legend,
  Tooltip,
} from "recharts";
import DashboardLayout from "../components/DashboardLayout";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

const LEVEL_BADGE = {
  missing: "bg-rose-50 text-rose-700 border-rose-200",
  beginner: "bg-amber-50 text-amber-700 border-amber-200",
  intermediate: "bg-indigo-50 text-indigo-700 border-indigo-200",
  advanced: "bg-emerald-50 text-emerald-700 border-emerald-200",
};

export default function SkillGapAnalysis() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { showToast } = useToast();
  const [analysis, setAnalysis] = useState(null);
  const [careers, setCareers] = useState([]);
  const [selectedCareerId, setSelectedCareerId] = useState(searchParams.get("career_id") || "");
  const [loading, setLoading] = useState(true);

  const runAnalysis = async (careerId) => {
    setLoading(true);
    try {
      const payload = careerId ? { career_id: Number(careerId) } : {};
      const res = await api.post("/skills/analyze", payload);
      setAnalysis(res.data.analysis);
      setCareers(res.data.available_careers || []);
      if (!careerId && res.data.analysis?.career_id) {
        setSelectedCareerId(String(res.data.analysis.career_id));
      }
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runAnalysis(searchParams.get("career_id") || "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleCareerChange = (id) => {
    setSelectedCareerId(id);
    setSearchParams(id ? { career_id: id } : {});
    runAnalysis(id);
  };

  if (loading) {
    return (
      <DashboardLayout title="Skill Gap Analysis">
        <LoadingSpinner label="Comparing your skills against role requirements..." />
      </DashboardLayout>
    );
  }

  const radarData = (analysis?.skills_comparison || []).slice(0, 8).map((s) => ({
    skill: s.name.length > 13 ? s.name.slice(0, 12) + "…" : s.name,
    Required: s.required_score,
    Yours: s.student_score,
  }));

  return (
    <DashboardLayout
      title="Skill Gap Analysis"
      subtitle="Compare your current technical skills against target career requirements."
      actions={
        <select
          className="input-field !w-56 !py-2"
          value={selectedCareerId}
          onChange={(e) => handleCareerChange(e.target.value)}
        >
          {careers.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      }
    >
      {analysis && (
        <>
          {/* Summary KPI Card */}
          <div className="mb-6 grid grid-cols-1 gap-4 lg:grid-cols-12">
            <div className="card p-6 lg:col-span-5">
              <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#4F46E5]">
                <Target className="h-4 w-4" /> Skill Readiness Score
              </div>
              <h2 className="mt-2 font-display text-2xl font-extrabold text-slate-900">
                {analysis.career_name}
              </h2>
              <p className="text-xs text-slate-500">{analysis.domain}</p>

              <div className="mt-5 flex items-end gap-3">
                <span className="font-display text-5xl font-extrabold text-[#4F46E5]">
                  {analysis.completion_percentage}%
                </span>
                <span className="pb-1.5 text-sm font-medium text-slate-500">role ready</span>
              </div>
              <div className="mt-3 h-3 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-[#4F46E5] via-[#7C3AED] to-[#10B981] transition-all duration-500"
                  style={{ width: `${analysis.completion_percentage}%` }}
                />
              </div>

              <div className="mt-5 grid grid-cols-3 gap-2 text-center">
                <div className="rounded-xl bg-emerald-50 p-3">
                  <p className="font-display text-xl font-extrabold text-[#10B981]">
                    {analysis.matched_count}
                  </p>
                  <p className="text-[11px] font-semibold text-emerald-700">Matched</p>
                </div>
                <div className="rounded-xl bg-amber-50 p-3">
                  <p className="font-display text-xl font-extrabold text-amber-600">
                    {analysis.improve_count}
                  </p>
                  <p className="text-[11px] font-semibold text-amber-700">Improve</p>
                </div>
                <div className="rounded-xl bg-rose-50 p-3">
                  <p className="font-display text-xl font-extrabold text-rose-600">
                    {analysis.missing_count}
                  </p>
                  <p className="text-[11px] font-semibold text-rose-700">Missing</p>
                </div>
              </div>

              <div className="mt-5 flex flex-wrap gap-2">
                <Link to={`/roadmap?career_id=${analysis.career_id}`} className="btn-primary !py-2 !text-xs">
                  <Map className="h-3.5 w-3.5" /> Close Gaps via Roadmap
                </Link>
                <Link to="/profile" className="btn-secondary !py-2 !text-xs">
                  Update My Skills
                </Link>
              </div>
            </div>

            <div className="card p-6 lg:col-span-7">
              <h3 className="font-display text-lg font-bold text-slate-900">
                Proficiency Comparison Radar
              </h3>
              <p className="text-xs text-slate-500">Scale: 0 = Missing, 1 = Beginner, 2 = Intermediate, 3 = Advanced</p>
              <div className="mt-2 h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={radarData}>
                    <PolarGrid stroke="#CBD5E1" />
                    <PolarAngleAxis dataKey="skill" tick={{ fontSize: 11, fill: "#334155" }} />
                    <PolarRadiusAxis domain={[0, 3]} tickCount={4} tick={{ fontSize: 10 }} />
                    <Radar name="Required Level" dataKey="Required" stroke="#7C3AED" fill="#7C3AED" fillOpacity={0.2} strokeWidth={2} />
                    <Radar name="Your Level" dataKey="Yours" stroke="#10B981" fill="#10B981" fillOpacity={0.35} strokeWidth={2} />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Skills Comparison Table */}
          <div className="card overflow-hidden">
            <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
              <h3 className="font-display text-lg font-bold text-slate-900">
                Detailed Skill Gap Matrix
              </h3>
              <span className="text-xs text-slate-500">
                {analysis.total_required} required skills analyzed
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  <tr>
                    <th className="px-6 py-3">Skill</th>
                    <th className="px-6 py-3">Category</th>
                    <th className="px-6 py-3">Your Level</th>
                    <th className="px-6 py-3">Required Level</th>
                    <th className="px-6 py-3">Progress</th>
                    <th className="px-6 py-3">Priority</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {analysis.skills_comparison.map((sk) => (
                    <tr key={sk.skill_id} className="hover:bg-slate-50/70">
                      <td className="px-6 py-3.5 font-semibold text-slate-900">
                        {sk.name}
                        {sk.is_core && (
                          <span className="ml-2 rounded bg-indigo-50 px-1.5 py-0.5 text-[10px] font-bold text-[#4F46E5]">
                            CORE
                          </span>
                        )}
                      </td>
                      <td className="px-6 py-3.5 text-slate-500">{sk.category}</td>
                      <td className="px-6 py-3.5">
                        <span className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize ${LEVEL_BADGE[sk.student_level]}`}>
                          {sk.student_level}
                        </span>
                      </td>
                      <td className="px-6 py-3.5">
                        <span className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize ${LEVEL_BADGE[sk.required_level]}`}>
                          {sk.required_level}
                        </span>
                      </td>
                      <td className="px-6 py-3.5">
                        <div className="flex items-center gap-2">
                          <div className="h-2 w-24 overflow-hidden rounded-full bg-slate-100">
                            <div
                              className={`h-full rounded-full ${
                                sk.status === "matched"
                                  ? "bg-[#10B981]"
                                  : sk.status === "needs_improvement"
                                  ? "bg-amber-500"
                                  : "bg-rose-400"
                              }`}
                              style={{ width: `${sk.completion_percent}%` }}
                            />
                          </div>
                          <span className="text-xs font-semibold text-slate-600">{sk.completion_percent}%</span>
                        </div>
                      </td>
                      <td className="px-6 py-3.5">
                        {sk.status === "matched" ? (
                          <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#10B981]">
                            <CheckCircle2 className="h-4 w-4" /> On Track
                          </span>
                        ) : sk.status === "needs_improvement" ? (
                          <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-600">
                            <AlertTriangle className="h-4 w-4" /> {sk.priority}
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-xs font-semibold text-rose-600">
                            <XCircle className="h-4 w-4" /> {sk.priority}
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Priority Recommendations */}
          {analysis.recommended_to_improve.length > 0 && (
            <div className="mt-6 card p-6">
              <div className="flex items-center justify-between">
                <h3 className="font-display text-lg font-bold text-slate-900">
                  Recommended Skills to Focus Next
                </h3>
                <Link
                  to={`/roadmap?career_id=${analysis.career_id}`}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-[#4F46E5] hover:underline"
                >
                  Open Learning Plan <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
              <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {analysis.recommended_to_improve.slice(0, 6).map((item) => (
                  <div key={item.skill_id} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-slate-900">{item.name}</p>
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          item.priority === "High"
                            ? "bg-rose-100 text-rose-700"
                            : "bg-amber-100 text-amber-700"
                        }`}
                      >
                        {item.priority}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-600 capitalize">
                      Upgrade from <strong>{item.student_level}</strong> → <strong>{item.required_level}</strong>
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </DashboardLayout>
  );
}
