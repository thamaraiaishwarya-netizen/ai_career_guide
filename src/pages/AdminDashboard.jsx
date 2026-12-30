import { useEffect, useState } from "react";
import {
  Users,
  ClipboardCheck,
  Briefcase,
  Database,
  RefreshCw,
  Plus,
  Trash2,
  Edit3,
  BarChart3,
  Wrench,
  BookOpen,
  X,
  CheckCircle2,
  Search,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";
import DashboardLayout from "../components/DashboardLayout";
import StatCard from "../components/StatCard";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

const PIE_COLORS = ["#4F46E5", "#7C3AED", "#10B981", "#0EA5E9", "#F59E0B", "#EC4899"];

const TABS = [
  { id: "overview", label: "Analytics", icon: BarChart3 },
  { id: "students", label: "Students", icon: Users },
  { id: "careers", label: "Careers", icon: Briefcase },
  { id: "skills", label: "Skills", icon: Wrench },
  { id: "resources", label: "Resources", icon: BookOpen },
  { id: "dataset", label: "ML Dataset", icon: Database },
];

const EMPTY_CAREER = {
  id: null,
  name: "",
  domain: "Software Development",
  description: "",
  avg_salary_lpa: "6 - 14 LPA",
  avg_salary_usd: "$75k - $125k",
  growth_rate: "18% YoY",
  demand_level: "High",
  min_academic_percentage: 60,
};

export default function AdminDashboard() {
  const { showToast } = useToast();
  const [tab, setTab] = useState("overview");
  const [loading, setLoading] = useState(true);

  const [dashboard, setDashboard] = useState(null);
  const [students, setStudents] = useState([]);
  const [studentSearch, setStudentSearch] = useState("");
  const [careers, setCareers] = useState([]);
  const [skills, setSkills] = useState([]);
  const [resources, setResources] = useState([]);
  const [datasetInfo, setDatasetInfo] = useState(null);

  const [careerModal, setCareerModal] = useState(null);
  const [newSkill, setNewSkill] = useState({ name: "", category: "Programming", description: "" });
  const [newResource, setNewResource] = useState({
    career_id: "",
    title: "",
    stage: "beginner",
    resource_type: "Course",
    provider: "Free Resource",
    url: "",
    duration_hours: 8,
    description: "",
  });
  const [retraining, setRetraining] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [dRes, sRes, cRes, skRes, rRes, dsRes] = await Promise.all([
        api.get("/admin/dashboard"),
        api.get("/admin/students"),
        api.get("/admin/careers"),
        api.get("/skills"),
        api.get("/admin/resources"),
        api.get("/admin/dataset"),
      ]);
      setDashboard(dRes.data);
      setStudents(sRes.data.students || []);
      setCareers(cRes.data.careers || []);
      setSkills(skRes.data.skills || []);
      setResources(rRes.data.resources || []);
      setDatasetInfo(dsRes.data);
      if (!newResource.career_id && cRes.data.careers?.length > 0) {
        setNewResource((prev) => ({ ...prev, career_id: String(cRes.data.careers[0].id) }));
      }
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleStudentStatus = async (student) => {
    try {
      await api.put(`/admin/students/${student.id}`, { is_active: !student.is_active });
      setStudents((prev) =>
        prev.map((s) => (s.id === student.id ? { ...s, is_active: !s.is_active } : s))
      );
      showToast(`Student ${student.is_active ? "deactivated" : "activated"}.`, "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const deleteStudent = async (id) => {
    if (!window.confirm("Delete this student account and all associated records?")) return;
    try {
      await api.delete(`/admin/students/${id}`);
      setStudents((prev) => prev.filter((s) => s.id !== id));
      showToast("Student deleted.", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const saveCareer = async (e) => {
    e.preventDefault();
    try {
      if (careerModal.id) {
        await api.put(`/admin/careers/${careerModal.id}`, careerModal);
        showToast("Career category updated!", "success");
      } else {
        await api.post("/admin/careers", careerModal);
        showToast("Career category created!", "success");
      }
      setCareerModal(null);
      const cRes = await api.get("/admin/careers");
      setCareers(cRes.data.careers || []);
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const deleteCareer = async (id) => {
    if (!window.confirm("Delete this career category?")) return;
    try {
      await api.delete(`/admin/careers/${id}`);
      const remaining = careers.filter((c) => c.id !== id);
      setCareers(remaining);
      if (String(newResource.career_id) === String(id)) {
        setNewResource((prev) => ({
          ...prev,
          career_id: remaining.length > 0 ? String(remaining[0].id) : "",
        }));
      }
      showToast("Career deleted.", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const addSkill = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post("/admin/skills", newSkill);
      setSkills((prev) => [...prev, res.data.skill]);
      setNewSkill({ name: "", category: "Programming", description: "" });
      showToast("Skill added!", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const deleteSkill = async (id) => {
    if (!window.confirm("Delete this skill?")) return;
    try {
      await api.delete(`/admin/skills/${id}`);
      setSkills((prev) => prev.filter((s) => s.id !== id));
      showToast("Skill removed.", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const addResource = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post("/admin/resources", {
        ...newResource,
        career_id: Number(newResource.career_id),
        duration_hours: Number(newResource.duration_hours) || 6,
      });
      setResources((prev) => [res.data.resource, ...prev]);
      setNewResource((prev) => ({ ...prev, title: "", url: "", description: "" }));
      showToast("Learning resource added!", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const deleteResource = async (id) => {
    try {
      await api.delete(`/admin/resources/${id}`);
      setResources((prev) => prev.filter((r) => r.id !== id));
      showToast("Resource deleted.", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    }
  };

  const handleRetrain = async () => {
    setRetraining(true);
    try {
      const res = await api.post("/admin/dataset/retrain");
      showToast(
        `Models retrained! RF Accuracy: ${res.data.metrics.random_forest.accuracy}%`,
        "success"
      );
      const dsRes = await api.get("/admin/dataset");
      setDatasetInfo(dsRes.data);
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setRetraining(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Admin Dashboard">
        <LoadingSpinner label="Loading platform analytics..." />
      </DashboardLayout>
    );
  }

  const stats = dashboard?.stats || {};
  const avgScoreChart = dashboard?.avg_scores
    ? [
        { name: "Tech Interest", score: dashboard.avg_scores.technical_interest },
        { name: "Programming", score: dashboard.avg_scores.programming },
        { name: "Logic", score: dashboard.avg_scores.logical_reasoning },
        { name: "Problem Solving", score: dashboard.avg_scores.problem_solving },
        { name: "Communication", score: dashboard.avg_scores.communication },
      ]
    : [];

  const filteredStudents = students.filter(
    (s) =>
      s.full_name.toLowerCase().includes(studentSearch.toLowerCase()) ||
      s.email.toLowerCase().includes(studentSearch.toLowerCase())
  );

  return (
    <DashboardLayout
      title="Admin Dashboard"
      subtitle="Manage students, careers, technical skills, learning resources, and ML model datasets."
      actions={
        <button onClick={loadAll} className="btn-secondary !py-2 !px-3.5 !text-xs">
          <RefreshCw className="h-3.5 w-3.5" /> Refresh
        </button>
      }
    >
      {/* Tabs */}
      <div className="mb-6 flex flex-wrap gap-2 rounded-2xl border border-slate-200 bg-white p-1.5 shadow-sm">
        {TABS.map((t) => {
          const Icon = t.icon;
          const active = tab === t.id;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition ${
                active
                  ? "bg-gradient-to-r from-[#4F46E5] to-[#7C3AED] text-white shadow-soft"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              <Icon className="h-4 w-4" /> {t.label}
            </button>
          );
        })}
      </div>

      {/* Analytics Overview */}
      {tab === "overview" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard title="Registered Students" value={stats.total_students || 0} subtitle={`${stats.active_students || 0} active accounts`} icon={Users} color="indigo" />
            <StatCard title="Assessments Completed" value={stats.total_assessments || 0} subtitle={`Avg Score: ${stats.avg_assessment_score || 0}%`} icon={ClipboardCheck} color="violet" />
            <StatCard title="Career Tracks" value={stats.total_careers || 0} subtitle={`${stats.total_skills || 0} mapped skills`} icon={Briefcase} color="emerald" />
            <StatCard title="ML RF Accuracy" value={`${datasetInfo?.model_metrics?.random_forest?.accuracy || 0}%`} subtitle={`${datasetInfo?.rows || 0} training rows`} icon={Database} color="sky" />
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="card p-6">
              <h3 className="font-display text-lg font-bold text-slate-900">Average Student Aptitude Scores</h3>
              <p className="mb-4 text-xs text-slate-500">Aggregated across completed assessments</p>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={avgScoreChart}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="score" fill="#4F46E5" radius={[8, 8, 0, 0]} maxBarSize={48} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card p-6">
              <h3 className="font-display text-lg font-bold text-slate-900">Popular Recommended Careers</h3>
              <p className="mb-4 text-xs text-slate-500">Top #1 AI-recommended roles across students</p>
              {(dashboard?.popular_careers || []).length > 0 ? (
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={dashboard.popular_careers}
                        dataKey="count"
                        nameKey="career"
                        cx="50%"
                        cy="50%"
                        outerRadius={95}
                        label
                      >
                        {dashboard.popular_careers.map((_, i) => (
                          <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend wrapperStyle={{ fontSize: "12px" }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="flex h-64 items-center justify-center text-sm text-slate-500">
                  No recommendations generated yet.
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Students Tab */}
      {tab === "students" && (
        <div className="card overflow-hidden">
          <div className="flex flex-col justify-between gap-3 border-b border-slate-100 p-5 sm:flex-row sm:items-center">
            <h3 className="font-display text-lg font-bold text-slate-900">Student Accounts ({students.length})</h3>
            <div className="relative w-full sm:w-64">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="text"
                placeholder="Search students..."
                className="input-field !py-2 pl-9"
                value={studentSearch}
                onChange={(e) => setStudentSearch(e.target.value)}
              />
            </div>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3">Student</th>
                  <th className="px-5 py-3">Education</th>
                  <th className="px-5 py-3">Marks</th>
                  <th className="px-5 py-3">Top AI Match</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredStudents.map((st) => (
                  <tr key={st.id} className="hover:bg-slate-50/70">
                    <td className="px-5 py-3.5">
                      <p className="font-semibold text-slate-900">{st.full_name}</p>
                      <p className="text-xs text-slate-500">{st.email}</p>
                    </td>
                    <td className="px-5 py-3.5 text-slate-700">{st.education_qualification || "—"}</td>
                    <td className="px-5 py-3.5 font-semibold text-slate-700">
                      {st.academic_percentage != null ? `${st.academic_percentage}%` : "—"}
                    </td>
                    <td className="px-5 py-3.5">
                      {st.top_recommendation ? (
                        <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-[#4F46E5]">
                          {st.top_recommendation.career_name} ({st.top_recommendation.match_score}%)
                        </span>
                      ) : (
                        <span className="text-xs text-slate-400">Pending</span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">
                      <button
                        onClick={() => toggleStudentStatus(st)}
                        className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
                          st.is_active ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"
                        }`}
                      >
                        {st.is_active ? "Active" : "Disabled"}
                      </button>
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <button
                        onClick={() => deleteStudent(st.id)}
                        className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                        title="Delete student"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Careers CRUD Tab */}
      {tab === "careers" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-display text-lg font-bold text-slate-900">Career Categories ({careers.length})</h3>
            <button onClick={() => setCareerModal({ ...EMPTY_CAREER })} className="btn-primary !py-2 !px-4 !text-xs">
              <Plus className="h-4 w-4" /> Add Career
            </button>
          </div>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {careers.map((c) => (
              <div key={c.id} className="card flex flex-col justify-between p-5">
                <div>
                  <div className="flex items-center justify-between">
                    <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-[#4F46E5]">
                      {c.domain}
                    </span>
                    <span className="text-[11px] font-bold text-[#10B981]">{c.demand_level}</span>
                  </div>
                  <h4 className="mt-2 font-display text-lg font-bold text-slate-900">{c.name}</h4>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-600">{c.description}</p>
                  <p className="mt-2 text-xs font-medium text-slate-500">
                    {c.avg_salary_lpa} • Growth: {c.growth_rate}
                  </p>
                </div>
                <div className="mt-4 flex items-center justify-end gap-2 border-t border-slate-100 pt-3">
                  <button
                    onClick={() => setCareerModal({ ...c })}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-[#4F46E5] hover:bg-indigo-50"
                  >
                    <Edit3 className="h-3.5 w-3.5" /> Edit
                  </button>
                  <button
                    onClick={() => deleteCareer(c.id)}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-rose-600 hover:bg-rose-50"
                  >
                    <Trash2 className="h-3.5 w-3.5" /> Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Skills CRUD Tab */}
      {tab === "skills" && (
        <div className="space-y-6">
          <form onSubmit={addSkill} className="card grid grid-cols-1 gap-3 p-5 sm:grid-cols-4">
            <input
              type="text"
              required
              placeholder="Skill name (e.g., GraphQL)"
              className="input-field"
              value={newSkill.name}
              onChange={(e) => setNewSkill({ ...newSkill, name: e.target.value })}
            />
            <select
              className="input-field"
              value={newSkill.category}
              onChange={(e) => setNewSkill({ ...newSkill, category: e.target.value })}
            >
              {["Programming", "Web", "Backend", "Database", "Data & AI", "Analytics", "Security", "Cloud & DevOps", "Testing", "Design", "Business", "Tools"].map((cat) => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
            <input
              type="text"
              placeholder="Short description"
              className="input-field"
              value={newSkill.description}
              onChange={(e) => setNewSkill({ ...newSkill, description: e.target.value })}
            />
            <button type="submit" className="btn-primary">
              <Plus className="h-4 w-4" /> Add Skill
            </button>
          </form>

          <div className="card flex flex-wrap gap-2.5 p-6">
            {skills.map((sk) => (
              <div
                key={sk.id}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs"
              >
                <span className="font-bold text-slate-800">{sk.name}</span>
                <span className="text-slate-400">({sk.category})</span>
                <button
                  onClick={() => deleteSkill(sk.id)}
                  className="text-slate-400 hover:text-rose-600"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Resources CRUD Tab */}
      {tab === "resources" && (
        <div className="space-y-6">
          <form onSubmit={addResource} className="card grid grid-cols-1 gap-3 p-5 sm:grid-cols-2 lg:grid-cols-4">
            <select
              className="input-field"
              value={newResource.career_id}
              onChange={(e) => setNewResource({ ...newResource, career_id: e.target.value })}
            >
              {careers.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
            <input
              type="text"
              required
              placeholder="Resource title"
              className="input-field"
              value={newResource.title}
              onChange={(e) => setNewResource({ ...newResource, title: e.target.value })}
            />
            <input
              type="url"
              required
              placeholder="https://..."
              className="input-field"
              value={newResource.url}
              onChange={(e) => setNewResource({ ...newResource, url: e.target.value })}
            />
            <select
              className="input-field"
              value={newResource.stage}
              onChange={(e) => setNewResource({ ...newResource, stage: e.target.value })}
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
            <input
              type="text"
              placeholder="Provider (e.g., freeCodeCamp)"
              className="input-field"
              value={newResource.provider}
              onChange={(e) => setNewResource({ ...newResource, provider: e.target.value })}
            />
            <input
              type="number"
              min={1}
              placeholder="Hours"
              className="input-field"
              value={newResource.duration_hours}
              onChange={(e) => setNewResource({ ...newResource, duration_hours: e.target.value })}
            />
            <input
              type="text"
              placeholder="Short description"
              className="input-field"
              value={newResource.description}
              onChange={(e) => setNewResource({ ...newResource, description: e.target.value })}
            />
            <button type="submit" className="btn-primary">
              <Plus className="h-4 w-4" /> Add Resource
            </button>
          </form>

          <div className="card overflow-hidden">
            <div className="max-h-96 overflow-y-auto">
              <table className="w-full text-left text-sm">
                <thead className="sticky top-0 bg-slate-50 text-xs font-semibold uppercase text-slate-500">
                  <tr>
                    <th className="px-5 py-3">Title</th>
                    <th className="px-5 py-3">Career</th>
                    <th className="px-5 py-3">Stage</th>
                    <th className="px-5 py-3">Provider</th>
                    <th className="px-5 py-3 text-right">Delete</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {resources.map((r) => (
                    <tr key={r.id}>
                      <td className="px-5 py-3 font-medium text-slate-900">{r.title}</td>
                      <td className="px-5 py-3 text-xs text-slate-600">{r.career_name}</td>
                      <td className="px-5 py-3 text-xs capitalize text-[#4F46E5]">{r.stage}</td>
                      <td className="px-5 py-3 text-xs text-slate-500">{r.provider}</td>
                      <td className="px-5 py-3 text-right">
                        <button onClick={() => deleteResource(r.id)} className="text-slate-400 hover:text-rose-600">
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ML Dataset & Retraining Tab */}
      {tab === "dataset" && datasetInfo && (
        <div className="space-y-6">
          <div className="card flex flex-col justify-between gap-4 p-6 sm:flex-row sm:items-center">
            <div>
              <h3 className="font-display text-lg font-bold text-slate-900">
                ML Training Dataset & Model Pipeline
              </h3>
              <p className="text-sm text-slate-500">
                {datasetInfo.rows} labeled student rows • {datasetInfo.columns?.length || 0} features •{" "}
                Last trained: {datasetInfo.model_metrics?.trained_at ? new Date(datasetInfo.model_metrics.trained_at).toLocaleString() : "—"}
              </p>
            </div>
            <button onClick={handleRetrain} disabled={retraining} className="btn-primary">
              <RefreshCw className={`h-4 w-4 ${retraining ? "animate-spin" : ""}`} />
              {retraining ? "Retraining Models..." : "Retrain ML Models"}
            </button>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <StatCard title="Random Forest Accuracy" value={`${datasetInfo.model_metrics?.random_forest?.accuracy || 0}%`} subtitle={`CV Mean: ${datasetInfo.model_metrics?.random_forest?.cv_mean_accuracy || 0}%`} icon={CheckCircle2} color="emerald" />
            <StatCard title="RF Top-3 Hit Rate" value={`${datasetInfo.model_metrics?.random_forest?.top3_accuracy || 0}%`} subtitle="True career in Top 3" icon={BarChart3} color="indigo" />
            <StatCard title="Decision Tree Accuracy" value={`${datasetInfo.model_metrics?.decision_tree?.accuracy || 0}%`} subtitle="Baseline comparison" icon={Database} color="violet" />
          </div>

          <div className="card overflow-hidden">
            <div className="border-b border-slate-100 px-6 py-4">
              <h4 className="font-display text-base font-bold text-slate-900">
                Dataset Preview (first 25 records)
              </h4>
            </div>
            <div className="max-h-96 overflow-auto">
              <table className="w-full text-left text-xs">
                <thead className="sticky top-0 bg-slate-50 font-semibold text-slate-600">
                  <tr>
                    <th className="px-4 py-2.5">Career Label</th>
                    <th className="px-4 py-2.5">Academic %</th>
                    <th className="px-4 py-2.5">Tech Int.</th>
                    <th className="px-4 py-2.5">Programming</th>
                    <th className="px-4 py-2.5">Logic</th>
                    <th className="px-4 py-2.5">Python Skill</th>
                    <th className="px-4 py-2.5">Web Skill</th>
                    <th className="px-4 py-2.5">AI/ML Skill</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(datasetInfo.preview || []).map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="px-4 py-2 font-bold text-[#4F46E5]">{row.career}</td>
                      <td className="px-4 py-2">{row.academic_percentage}</td>
                      <td className="px-4 py-2">{row.technical_interest_score}</td>
                      <td className="px-4 py-2">{row.programming_score}</td>
                      <td className="px-4 py-2">{row.logical_reasoning_score}</td>
                      <td className="px-4 py-2">{row.skill_python}</td>
                      <td className="px-4 py-2">{row.skill_web}</td>
                      <td className="px-4 py-2">{row.skill_ai_ml}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Career Create/Edit Modal */}
      {careerModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm">
          <form onSubmit={saveCareer} className="card w-full max-w-lg space-y-4 p-6">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-slate-900">
                {careerModal.id ? "Edit Career Category" : "Add Career Category"}
              </h3>
              <button type="button" onClick={() => setCareerModal(null)} className="text-slate-400 hover:text-slate-700">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div>
              <label className="label-text">Career Name</label>
              <input
                type="text"
                required
                className="input-field"
                value={careerModal.name}
                onChange={(e) => setCareerModal({ ...careerModal, name: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label-text">Domain</label>
                <select
                  className="input-field"
                  value={careerModal.domain}
                  onChange={(e) => setCareerModal({ ...careerModal, domain: e.target.value })}
                >
                  {[
                    "Software Development",
                    "Data Science",
                    "Artificial Intelligence",
                    "Machine Learning",
                    "Web Development",
                    "Cybersecurity",
                    "Cloud Computing",
                    "UI/UX Design",
                    "Business Analytics",
                  ].map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label-text">Demand Level</label>
                <select
                  className="input-field"
                  value={careerModal.demand_level}
                  onChange={(e) => setCareerModal({ ...careerModal, demand_level: e.target.value })}
                >
                  <option value="High">High</option>
                  <option value="Very High">Very High</option>
                  <option value="Explosive">Explosive</option>
                  <option value="Moderate">Moderate</option>
                </select>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label-text">Salary (LPA)</label>
                <input
                  type="text"
                  className="input-field"
                  value={careerModal.avg_salary_lpa}
                  onChange={(e) => setCareerModal({ ...careerModal, avg_salary_lpa: e.target.value })}
                />
              </div>
              <div>
                <label className="label-text">Growth Rate</label>
                <input
                  type="text"
                  className="input-field"
                  value={careerModal.growth_rate}
                  onChange={(e) => setCareerModal({ ...careerModal, growth_rate: e.target.value })}
                />
              </div>
            </div>
            <div>
              <label className="label-text">Description</label>
              <textarea
                rows={3}
                required
                className="input-field resize-none"
                value={careerModal.description}
                onChange={(e) => setCareerModal({ ...careerModal, description: e.target.value })}
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={() => setCareerModal(null)} className="btn-secondary">
                Cancel
              </button>
              <button type="submit" className="btn-primary">
                {careerModal.id ? "Save Changes" : "Create Career"}
              </button>
            </div>
          </form>
        </div>
      )}
    </DashboardLayout>
  );
}
