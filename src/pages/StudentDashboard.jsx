import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  UserCircle,
  ClipboardCheck,
  Sparkles,
  Target,
  Map,
  ArrowRight,
  Award,
  CheckCircle2,
  Clock,
  Activity,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar,
} from "recharts";
import DashboardLayout from "../components/DashboardLayout";
import StatCard from "../components/StatCard";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useAuth } from "../hooks/useAuth";

const BAR_COLORS = ["#4F46E5", "#6366F1", "#7C3AED", "#8B5CF6", "#10B981"];

export default function StudentDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get("/student/dashboard");
        setData(res.data);
      } catch (err) {
        setError(getErrorMessage(err));
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return (
      <DashboardLayout title="Student Dashboard" subtitle="Loading your career analytics...">
        <LoadingSpinner label="Preparing your personalized dashboard..." />
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Student Dashboard">
        <div className="card border-rose-200 bg-rose-50 p-6 text-rose-700">{error}</div>
      </DashboardLayout>
    );
  }

  const topRecs = data?.top_recommendations || [];
  const latest = data?.latest_assessment;
  const roadmap = data?.roadmap_summary || {};
  const skillSum = data?.skill_summary || { beginner: 0, intermediate: 0, advanced: 0 };

  const careerChartData = topRecs.map((r) => ({
    name: r.career_name.length > 16 ? r.career_name.slice(0, 15) + "…" : r.career_name,
    fullName: r.career_name,
    score: r.match_score,
  }));

  const aptitudeData = latest
    ? [
        { skill: "Tech Interest", score: latest.technical_interest_score },
        { skill: "Programming", score: latest.programming_score },
        { skill: "Logic", score: latest.logical_reasoning_score },
        { skill: "Problem Solving", score: latest.problem_solving_score },
        { skill: "Communication", score: latest.communication_score },
      ]
    : [];

  return (
    <DashboardLayout
      title={`Welcome back, ${user?.full_name?.split(" ")[0] || "Student"}!`}
      subtitle="Track your profile readiness, ML career matches, and learning progress."
      actions={
        <Link to="/assessment" className="btn-primary !py-2 !px-4">
          <ClipboardCheck className="h-4 w-4" /> Take Assessment
        </Link>
      }
    >
      {/* Welcome Banner */}
      <div className="relative mb-6 overflow-hidden rounded-2xl bg-gradient-to-r from-[#4F46E5] via-[#6366F1] to-[#7C3AED] p-6 text-white shadow-glow">
        <div className="pointer-events-none absolute -right-10 -top-10 h-44 w-44 rounded-full bg-white/10 blur-2xl" />
        <div className="relative flex flex-col justify-between gap-4 md:flex-row md:items-center">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-indigo-100">
              AI Career Intelligence Hub
            </p>
            <h2 className="mt-1 font-display text-2xl font-extrabold">
              {topRecs.length > 0
                ? `Top Career Match: ${topRecs[0].career_name} (${topRecs[0].match_score}%)`
                : "Complete Your Assessment to Unlock AI Matches"}
            </h2>
            <p className="mt-1 max-w-2xl text-sm text-indigo-100/90">
              {data?.profile_completion < 80
                ? "Your profile can be strengthened — add skills and academic marks to boost recommendation accuracy."
                : "Your profile is well configured. Explore skill gaps and stay consistent on your learning roadmap."}
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link
              to="/recommendations"
              className="inline-flex items-center gap-1.5 rounded-xl bg-white px-4 py-2.5 text-sm font-bold text-[#4F46E5] shadow-sm transition hover:bg-indigo-50"
            >
              View AI Matches <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/roadmap"
              className="inline-flex items-center gap-1.5 rounded-xl border border-white/30 bg-white/10 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-white/20"
            >
              Open Roadmap
            </Link>
          </div>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Profile Completion"
          value={`${data?.profile_completion || 0}%`}
          subtitle={data?.profile?.education_qualification || "Add education info"}
          icon={UserCircle}
          color="indigo"
        />
        <StatCard
          title="Assessment Score"
          value={latest ? `${latest.overall_score}%` : "—"}
          subtitle={`${data?.assessment_count || 0} completed`}
          icon={Award}
          color="violet"
        />
        <StatCard
          title="Skill Readiness"
          value={`${data?.skill_readiness || 0}%`}
          subtitle={roadmap.career_name ? `For ${roadmap.career_name}` : "Select a target career"}
          icon={Target}
          color="emerald"
        />
        <StatCard
          title="Roadmap Progress"
          value={`${roadmap.percentage || 0}%`}
          subtitle={`${roadmap.completed || 0} of ${roadmap.total || 0} resources done`}
          icon={Map}
          color="sky"
        />
      </div>

      {/* Charts Row */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="card p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="font-display text-lg font-bold text-slate-900">
                Top Recommended Careers
              </h3>
              <p className="text-xs text-slate-500">Explainable hybrid ML match percentage</p>
            </div>
            <Link to="/recommendations" className="text-xs font-semibold text-[#4F46E5] hover:underline">
              Full Report →
            </Link>
          </div>
          {careerChartData.length > 0 ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={careerChartData} margin={{ top: 8, right: 12, left: -12, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis
                    dataKey="name"
                    tick={{ fontSize: 11, fill: "#475569" }}
                    angle={-15}
                    textAnchor="end"
                    interval={0}
                  />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: "#64748B" }} />
                  <Tooltip
                    formatter={(val) => [`${val}%`, "Match Score"]}
                    labelFormatter={(_, payload) => payload?.[0]?.payload?.fullName || ""}
                    contentStyle={{
                      borderRadius: "12px",
                      border: "1px solid #E2E8F0",
                      boxShadow: "0 8px 20px rgba(15,23,42,0.08)",
                    }}
                  />
                  <Bar dataKey="score" radius={[8, 8, 0, 0]} maxBarSize={52}>
                    {careerChartData.map((_, i) => (
                      <Cell key={i} fill={BAR_COLORS[i % BAR_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex h-64 flex-col items-center justify-center rounded-xl bg-slate-50 text-center">
              <Sparkles className="h-8 w-8 text-indigo-400" />
              <p className="mt-2 text-sm font-semibold text-slate-700">No recommendations yet</p>
              <Link to="/assessment" className="btn-primary mt-4 !py-2 !px-4">
                Start Career Assessment
              </Link>
            </div>
          )}
        </div>

        <div className="card p-6 lg:col-span-5">
          <div className="mb-4">
            <h3 className="font-display text-lg font-bold text-slate-900">
              Latest Assessment Profile
            </h3>
            <p className="text-xs text-slate-500">Aptitude & interest dimensions (0–100)</p>
          </div>
          {aptitudeData.length > 0 ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={aptitudeData}>
                  <PolarGrid stroke="#CBD5E1" />
                  <PolarAngleAxis dataKey="skill" tick={{ fontSize: 11, fill: "#334155" }} />
                  <Radar
                    name="Score"
                    dataKey="score"
                    stroke="#4F46E5"
                    fill="#6366F1"
                    fillOpacity={0.35}
                    strokeWidth={2}
                  />
                  <Tooltip />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="flex h-64 flex-col items-center justify-center rounded-xl bg-slate-50 text-center">
              <ClipboardCheck className="h-8 w-8 text-violet-400" />
              <p className="mt-2 text-sm font-semibold text-slate-700">Take your first assessment</p>
              <p className="mt-1 max-w-xs text-xs text-slate-500">
                Evaluate programming, logic, problem-solving, and communication.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Row: Skills Summary, Roadmap Snapshot, Recent Activity */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Skill Development Progress */}
        <div className="card p-6">
          <div className="flex items-center justify-between">
            <h3 className="font-display text-base font-bold text-slate-900">Skill Levels</h3>
            <Link to="/profile" className="text-xs font-semibold text-[#4F46E5] hover:underline">
              Manage
            </Link>
          </div>
          <div className="mt-4 space-y-4">
            {[
              { label: "Advanced Skills", count: skillSum.advanced, color: "bg-[#10B981]", max: 12 },
              { label: "Intermediate Skills", count: skillSum.intermediate, color: "bg-[#4F46E5]", max: 12 },
              { label: "Beginner Skills", count: skillSum.beginner, color: "bg-[#7C3AED]", max: 12 },
            ].map((row) => (
              <div key={row.label}>
                <div className="flex justify-between text-xs font-medium text-slate-600">
                  <span>{row.label}</span>
                  <span className="font-bold text-slate-900">{row.count}</span>
                </div>
                <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className={`h-full rounded-full ${row.color}`}
                    style={{ width: `${Math.min(100, (row.count / row.max) * 100)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
          <Link to="/skill-gaps" className="btn-secondary mt-5 w-full !py-2">
            Analyze Skill Gaps
          </Link>
        </div>

        {/* Learning Roadmap Snapshot */}
        <div className="card p-6">
          <div className="flex items-center justify-between">
            <h3 className="font-display text-base font-bold text-slate-900">Learning Roadmap</h3>
            <Link to="/roadmap" className="text-xs font-semibold text-[#4F46E5] hover:underline">
              Continue
            </Link>
          </div>
          {roadmap.career_name ? (
            <div className="mt-4">
              <p className="text-sm font-semibold text-slate-800">{roadmap.career_name}</p>
              <p className="mt-0.5 text-xs text-slate-500">
                {roadmap.completed} completed • {roadmap.in_progress} in progress • {roadmap.total} total
              </p>
              <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-[#4F46E5] to-[#10B981] transition-all duration-500"
                  style={{ width: `${roadmap.percentage || 0}%` }}
                />
              </div>
              <div className="mt-3 flex items-center justify-between text-xs font-semibold">
                <span className="text-[#10B981]">{roadmap.percentage || 0}% Complete</span>
                <span className="text-slate-500">{Math.max(0, roadmap.total - roadmap.completed)} remaining</span>
              </div>
            </div>
          ) : (
            <p className="mt-4 text-sm text-slate-500">
              Recommendations will unlock your personalized career learning plan.
            </p>
          )}
          <div className="mt-5 grid grid-cols-2 gap-2">
            <Link to="/roadmap" className="btn-primary !py-2 !text-xs">
              Open Plan
            </Link>
            <Link to="/recommendations" className="btn-secondary !py-2 !text-xs">
              Top Matches
            </Link>
          </div>
        </div>

        {/* Recent Activities */}
        <div className="card p-6">
          <h3 className="font-display text-base font-bold text-slate-900">Recent Activities</h3>
          <div className="mt-4 space-y-3">
            {(data?.recent_activities || []).length > 0 ? (
              data.recent_activities.map((act, idx) => (
                <div key={idx} className="flex items-start gap-3 rounded-xl bg-slate-50 p-2.5">
                  <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-white text-[#4F46E5] shadow-sm">
                    {act.type === "learning" ? (
                      <CheckCircle2 className="h-4 w-4 text-[#10B981]" />
                    ) : act.type === "assessment" ? (
                      <Activity className="h-4 w-4 text-[#7C3AED]" />
                    ) : (
                      <Clock className="h-4 w-4 text-[#4F46E5]" />
                    )}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-xs font-medium text-slate-800">{act.title}</p>
                    {act.timestamp && (
                      <p className="text-[11px] text-slate-400">
                        {new Date(act.timestamp).toLocaleDateString()}
                      </p>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-500">Your recent actions will appear here.</p>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
