import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  Map,
  ExternalLink,
  CheckCircle2,
  Clock,
  BookOpen,
  Code2,
  Layers,
} from "lucide-react";
import DashboardLayout from "../components/DashboardLayout";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

const STAGE_META = [
  { key: "beginner", label: "Stage 1: Beginner Foundations", color: "from-emerald-500 to-teal-500", badge: "bg-emerald-50 text-emerald-700" },
  { key: "intermediate", label: "Stage 2: Intermediate Projects & Tools", color: "from-[#4F46E5] to-indigo-500", badge: "bg-indigo-50 text-[#4F46E5]" },
  { key: "advanced", label: "Stage 3: Advanced Mastery & Production", color: "from-[#7C3AED] to-purple-600", badge: "bg-violet-50 text-[#7C3AED]" },
];

export default function LearningRoadmap() {
  const [searchParams, setSearchParams] = useSearchParams();
  const { showToast } = useToast();

  const [data, setData] = useState(null);
  const [selectedCareerId, setSelectedCareerId] = useState(searchParams.get("career_id") || "");
  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState(null);

  const loadRoadmap = async (careerId) => {
    setLoading(true);
    try {
      const res = await api.get("/roadmap", {
        params: careerId ? { career_id: careerId } : {},
      });
      setData(res.data);
      if (!careerId && res.data?.career?.id) {
        setSelectedCareerId(String(res.data.career.id));
      }
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRoadmap(searchParams.get("career_id") || "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleCareerChange = (id) => {
    setSelectedCareerId(id);
    setSearchParams(id ? { career_id: id } : {});
    loadRoadmap(id);
  };

  const updateStatus = async (resourceId, status) => {
    setUpdatingId(resourceId);
    try {
      await api.put("/roadmap/progress", { resource_id: resourceId, status });
      // Update local state optimistically after confirm
      setData((prev) => {
        if (!prev) return prev;
        const newStages = {};
        let completed = 0;
        let inProg = 0;
        let total = 0;
        for (const [key, list] of Object.entries(prev.stages)) {
          newStages[key] = list.map((item) => {
            const updated = item.id === resourceId ? { ...item, status } : item;
            total += 1;
            if (updated.status === "completed") completed += 1;
            if (updated.status === "in_progress") inProg += 1;
            return updated;
          });
        }
        return {
          ...prev,
          stages: newStages,
          stats: {
            ...prev.stats,
            completed,
            in_progress: inProg,
            not_started: Math.max(0, total - completed - inProg),
            completion_percentage: total > 0 ? Math.round((completed / total) * 100) : 0,
          },
        };
      });
      showToast(
        status === "completed" ? "Marked topic as completed!" : "Progress updated!",
        "success"
      );
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setUpdatingId(null);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Learning Roadmap">
        <LoadingSpinner label="Building your personalized learning roadmap..." />
      </DashboardLayout>
    );
  }

  const career = data?.career;
  const stats = data?.stats || {};

  return (
    <DashboardLayout
      title="Learning Roadmap"
      subtitle="Structured Beginner → Intermediate → Advanced plan with curated free resources."
      actions={
        <select
          className="input-field !w-56 !py-2"
          value={selectedCareerId}
          onChange={(e) => handleCareerChange(e.target.value)}
        >
          {(data?.available_careers || []).map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      }
    >
      {career && (
        <>
          {/* Hero Summary */}
          <div className="card mb-6 overflow-hidden">
            <div className="bg-gradient-to-r from-[#0F172A] via-[#1E1B4B] to-[#312E81] p-6 text-white">
              <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
                <div>
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-indigo-100">
                    <Map className="h-3.5 w-3.5 text-emerald-300" /> {career.domain}
                  </span>
                  <h2 className="mt-2 font-display text-2xl font-extrabold">{career.name} Roadmap</h2>
                  <p className="mt-1 max-w-2xl text-sm text-indigo-100/80">{career.description}</p>
                </div>
                <div className="shrink-0 rounded-2xl border border-white/15 bg-white/10 px-6 py-4 text-center backdrop-blur-md">
                  <p className="font-display text-4xl font-extrabold text-emerald-300">
                    {stats.completion_percentage || 0}%
                  </p>
                  <p className="text-xs text-indigo-100">
                    {stats.completed || 0} / {stats.total_resources || 0} Topics Done
                  </p>
                </div>
              </div>

              <div className="mt-5 h-2.5 overflow-hidden rounded-full bg-white/15">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-emerald-400 to-teal-300 transition-all duration-500"
                  style={{ width: `${stats.completion_percentage || 0}%` }}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 p-5 sm:grid-cols-3">
              <div className="flex items-start gap-3">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-[#4F46E5]">
                  <Code2 className="h-4 w-4" />
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">
                    Recommended Languages
                  </p>
                  <div className="mt-1 flex flex-wrap gap-1.5">
                    {(career.recommended_languages || []).map((l) => (
                      <span key={l} className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-700">
                        {l}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-violet-50 text-[#7C3AED]">
                  <Layers className="h-4 w-4" />
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">
                    Frameworks & Tools
                  </p>
                  <div className="mt-1 flex flex-wrap gap-1.5">
                    {(career.recommended_frameworks || []).map((fw) => (
                      <span key={fw} className="rounded-md bg-violet-50 px-2 py-0.5 text-xs font-semibold text-[#7C3AED]">
                        {fw}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-[#10B981]">
                  <Clock className="h-4 w-4" />
                </div>
                <div>
                  <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">
                    Estimated Study Effort
                  </p>
                  <p className="mt-1 text-sm font-bold text-slate-900">
                    ~{stats.total_hours || 0} hours of free curated content
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Stages */}
          <div className="space-y-6">
            {STAGE_META.map((stage) => {
              const items = data.stages?.[stage.key] || [];
              if (items.length === 0) return null;
              return (
                <div key={stage.key} className="card overflow-hidden">
                  <div className={`bg-gradient-to-r ${stage.color} px-6 py-3.5 text-white`}>
                    <h3 className="font-display text-base font-bold">{stage.label}</h3>
                  </div>
                  <div className="divide-y divide-slate-100">
                    {items.map((res) => (
                      <div
                        key={res.id}
                        className="flex flex-col justify-between gap-4 p-5 transition hover:bg-slate-50/70 sm:flex-row sm:items-center"
                      >
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${stage.badge}`}>
                              {res.resource_type}
                            </span>
                            <span className="text-xs font-medium text-slate-500">
                              {res.provider}
                            </span>
                            <span className="inline-flex items-center gap-1 text-xs text-slate-400">
                              <Clock className="h-3 w-3" /> {res.duration_hours} hrs
                            </span>
                            {res.skill_name && (
                              <span className="rounded bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">
                                {res.skill_name}
                              </span>
                            )}
                          </div>
                          <h4 className="mt-1.5 flex items-center gap-2 font-display text-base font-bold text-slate-900">
                            {res.status === "completed" ? (
                              <CheckCircle2 className="h-4 w-4 shrink-0 text-[#10B981]" />
                            ) : (
                              <BookOpen className="h-4 w-4 shrink-0 text-[#4F46E5]" />
                            )}
                            {res.title}
                          </h4>
                          <p className="mt-1 text-sm text-slate-600">{res.description}</p>
                        </div>

                        <div className="flex shrink-0 flex-wrap items-center gap-2">
                          <select
                            disabled={updatingId === res.id}
                            value={res.status}
                            onChange={(e) => updateStatus(res.id, e.target.value)}
                            className={`rounded-xl border px-3 py-2 text-xs font-bold transition focus:outline-none ${
                              res.status === "completed"
                                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                                : res.status === "in_progress"
                                ? "border-amber-200 bg-amber-50 text-amber-700"
                                : "border-slate-200 bg-white text-slate-600"
                            }`}
                          >
                            <option value="not_started">Not Started</option>
                            <option value="in_progress">In Progress</option>
                            <option value="completed">Completed</option>
                          </select>
                          <a
                            href={res.url}
                            target="_blank"
                            rel="noreferrer"
                            className="btn-secondary !py-2 !px-3 !text-xs"
                          >
                            Open <ExternalLink className="h-3.5 w-3.5" />
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}
    </DashboardLayout>
  );
}
