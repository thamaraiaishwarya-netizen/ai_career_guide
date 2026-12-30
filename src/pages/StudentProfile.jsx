import { useEffect, useState } from "react";
import { Save, Plus, X, Sparkles, CheckCircle2 } from "lucide-react";
import DashboardLayout from "../components/DashboardLayout";
import LoadingSpinner from "../components/LoadingSpinner";
import api, { getErrorMessage } from "../services/api";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";

const SOFT_SKILL_SUGGESTIONS = [
  "Communication",
  "Problem Solving",
  "Teamwork",
  "Leadership",
  "Analytical Thinking",
  "Time Management",
  "Creativity",
  "Adaptability",
  "Presentation",
  "Research",
];

const INTEREST_SUGGESTIONS = [
  "Programming",
  "Problem Solving",
  "Python",
  "Web Development",
  "Data Science",
  "Data Analysis",
  "Machine Learning",
  "Artificial Intelligence",
  "Cybersecurity",
  "Cloud Computing",
  "UI/UX",
  "Design",
  "Business Analytics",
  "Automation",
  "Databases",
];

export default function StudentProfile() {
  const { setProfile } = useAuth();
  const { showToast } = useToast();

  const [allSkills, setAllSkills] = useState([]);
  const [skillFilter, setSkillFilter] = useState("All");
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    date_of_birth: "",
    education_qualification: "",
    college_name: "",
    department: "",
    graduation_year: "",
    academic_percentage: "",
    bio: "",
    soft_skills: [],
    career_interests: [],
    technical_skills: [],
    profile_completion: 0,
  });

  const [softInput, setSoftInput] = useState("");
  const [interestInput, setInterestInput] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [profRes, skillsRes] = await Promise.all([
          api.get("/student/profile"),
          api.get("/skills"),
        ]);
        const p = profRes.data.profile;
        setForm({
          full_name: p.full_name || "",
          email: p.email || "",
          phone: p.phone || "",
          date_of_birth: p.date_of_birth || "",
          education_qualification: p.education_qualification || "",
          college_name: p.college_name || "",
          department: p.department || "",
          graduation_year: p.graduation_year || "",
          academic_percentage: p.academic_percentage ?? "",
          bio: p.bio || "",
          soft_skills: p.soft_skills || [],
          career_interests: p.career_interests || [],
          technical_skills: (p.technical_skills || []).map((s) => ({
            skill_id: s.skill_id,
            name: s.name,
            category: s.category,
            proficiency_level: s.proficiency_level || "beginner",
          })),
          profile_completion: p.profile_completion || 0,
        });
        setAllSkills(skillsRes.data.skills || []);
        setCategories(["All", ...(skillsRes.data.categories || [])]);
      } catch (err) {
        showToast(getErrorMessage(err), "error");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [showToast]);

  const toggleSkill = (skill) => {
    setForm((prev) => {
      const exists = prev.technical_skills.find((s) => s.skill_id === skill.id);
      if (exists) {
        return {
          ...prev,
          technical_skills: prev.technical_skills.filter((s) => s.skill_id !== skill.id),
        };
      }
      return {
        ...prev,
        technical_skills: [
          ...prev.technical_skills,
          {
            skill_id: skill.id,
            name: skill.name,
            category: skill.category,
            proficiency_level: "intermediate",
          },
        ],
      };
    });
  };

  const setSkillLevel = (skillId, level) => {
    setForm((prev) => ({
      ...prev,
      technical_skills: prev.technical_skills.map((s) =>
        s.skill_id === skillId ? { ...s, proficiency_level: level } : s
      ),
    }));
  };

  const addTag = (field, value, clearFn) => {
    const clean = value.trim();
    if (!clean) return;
    setForm((prev) => ({
      ...prev,
      [field]: prev[field].includes(clean) ? prev[field] : [...prev[field], clean],
    }));
    if (clearFn) clearFn("");
  };

  const removeTag = (field, tag) => {
    setForm((prev) => ({
      ...prev,
      [field]: prev[field].filter((t) => t !== tag),
    }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await api.put("/student/profile", {
        ...form,
        graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
        academic_percentage: form.academic_percentage !== "" ? Number(form.academic_percentage) : null,
      });
      const updated = res.data.profile;
      setForm((prev) => ({ ...prev, profile_completion: updated.profile_completion }));
      setProfile(updated);
      showToast("Student profile saved successfully!", "success");
    } catch (err) {
      showToast(getErrorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Student Profile">
        <LoadingSpinner label="Loading your profile..." />
      </DashboardLayout>
    );
  }

  const visibleSkills =
    skillFilter === "All" ? allSkills : allSkills.filter((s) => s.category === skillFilter);

  return (
    <DashboardLayout
      title="Student Profile"
      subtitle="Keep your academic details, technical skills, and career interests up to date for accurate AI recommendations."
      actions={
        <div className="hidden items-center gap-2 rounded-xl bg-indigo-50 px-3.5 py-2 text-xs font-bold text-[#4F46E5] sm:flex">
          <CheckCircle2 className="h-4 w-4 text-[#10B981]" />
          {form.profile_completion}% Complete
        </div>
      }
    >
      <form onSubmit={handleSave} className="space-y-6">
        {/* Progress bar */}
        <div className="card p-5">
          <div className="flex items-center justify-between text-sm">
            <span className="font-semibold text-slate-800">Profile Completion Strength</span>
            <span className="font-bold text-[#4F46E5]">{form.profile_completion}%</span>
          </div>
          <div className="mt-2.5 h-2.5 overflow-hidden rounded-full bg-slate-100">
            <div
              className="h-full rounded-full bg-gradient-to-r from-[#4F46E5] via-[#7C3AED] to-[#10B981] transition-all duration-500"
              style={{ width: `${form.profile_completion}%` }}
            />
          </div>
        </div>

        {/* Personal & Academic Info */}
        <div className="card p-6">
          <h2 className="font-display text-lg font-bold text-slate-900">
            Personal & Academic Details
          </h2>
          <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <label className="label-text">Full Name</label>
              <input
                type="text"
                required
                className="input-field"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Email (Read-only)</label>
              <input type="email" disabled className="input-field bg-slate-50 text-slate-500" value={form.email} />
            </div>
            <div>
              <label className="label-text">Phone Number</label>
              <input
                type="tel"
                className="input-field"
                placeholder="+91 9876543210"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Date of Birth</label>
              <input
                type="date"
                className="input-field"
                value={form.date_of_birth}
                onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Education Qualification</label>
              <select
                className="input-field"
                value={form.education_qualification}
                onChange={(e) => setForm({ ...form, education_qualification: e.target.value })}
              >
                <option value="">Select qualification</option>
                <option value="Diploma">Diploma</option>
                <option value="BCA">BCA</option>
                <option value="BSc CS">BSc CS</option>
                <option value="BSc IT">BSc IT</option>
                <option value="BTech CS">BTech CS</option>
                <option value="BTech IT">BTech IT</option>
                <option value="BE">BE</option>
                <option value="MCA">MCA</option>
                <option value="MSc Data Science">MSc Data Science</option>
                <option value="MTech">MTech</option>
                <option value="BBA">BBA</option>
                <option value="BCom">BCom</option>
                <option value="MBA">MBA</option>
              </select>
            </div>
            <div>
              <label className="label-text">College Name</label>
              <input
                type="text"
                className="input-field"
                placeholder="Your college or university"
                value={form.college_name}
                onChange={(e) => setForm({ ...form, college_name: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Department</label>
              <input
                type="text"
                className="input-field"
                placeholder="e.g., Computer Science"
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Graduation Year</label>
              <input
                type="number"
                min={2000}
                max={2035}
                className="input-field"
                placeholder="2026"
                value={form.graduation_year}
                onChange={(e) => setForm({ ...form, graduation_year: e.target.value })}
              />
            </div>
            <div>
              <label className="label-text">Academic Percentage (%)</label>
              <input
                type="number"
                min={0}
                max={100}
                step="0.1"
                className="input-field"
                placeholder="e.g., 82.5"
                value={form.academic_percentage}
                onChange={(e) => setForm({ ...form, academic_percentage: e.target.value })}
              />
            </div>
          </div>
          <div className="mt-4">
            <label className="label-text">Short Bio / Career Goal</label>
            <textarea
              rows={2}
              className="input-field resize-none"
              placeholder="Briefly describe your strengths and aspirations..."
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
            />
          </div>
        </div>

        {/* Technical Skills */}
        <div className="card p-6">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h2 className="font-display text-lg font-bold text-slate-900">
                Technical Skills & Proficiency
              </h2>
              <p className="text-xs text-slate-500">
                Select your skills and choose Beginner, Intermediate, or Advanced level.
              </p>
            </div>
            <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-[#4F46E5]">
              {form.technical_skills.length} Selected
            </span>
          </div>

          {/* Selected Skills with Proficiency Picker */}
          {form.technical_skills.length > 0 && (
            <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
              {form.technical_skills.map((sk) => (
                <div
                  key={sk.skill_id}
                  className="flex items-center justify-between gap-2 rounded-xl border border-indigo-200 bg-indigo-50/60 px-3 py-2"
                >
                  <span className="truncate text-sm font-semibold text-indigo-950">{sk.name}</span>
                  <div className="flex items-center gap-1.5">
                    <select
                      className="rounded-lg border border-indigo-200 bg-white px-2 py-1 text-xs font-medium text-slate-700 focus:outline-none"
                      value={sk.proficiency_level}
                      onChange={(e) => setSkillLevel(sk.skill_id, e.target.value)}
                    >
                      <option value="beginner">Beginner</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="advanced">Advanced</option>
                    </select>
                    <button
                      type="button"
                      onClick={() => toggleSkill({ id: sk.skill_id })}
                      className="rounded p-1 text-slate-400 hover:bg-white hover:text-rose-600"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Category Filter Chips */}
          <div className="mt-5 flex flex-wrap gap-2">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setSkillFilter(cat)}
                className={`rounded-full px-3 py-1 text-xs font-semibold transition ${
                  skillFilter === cat
                    ? "bg-[#4F46E5] text-white"
                    : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                }`}
              >
                {cat}
              </button>
            ))}
          </div>

          <div className="mt-4 flex flex-wrap gap-2">
            {visibleSkills.map((sk) => {
              const selected = form.technical_skills.some((s) => s.skill_id === sk.id);
              return (
                <button
                  key={sk.id}
                  type="button"
                  onClick={() => toggleSkill(sk)}
                  className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                    selected
                      ? "border-[#4F46E5] bg-[#4F46E5] text-white"
                      : "border-slate-200 bg-white text-slate-700 hover:border-indigo-300 hover:text-[#4F46E5]"
                  }`}
                >
                  {selected ? <CheckCircle2 className="h-3.5 w-3.5" /> : <Plus className="h-3.5 w-3.5" />}
                  {sk.name}
                </button>
              );
            })}
          </div>
        </div>

        {/* Soft Skills & Career Interests */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="card p-6">
            <h2 className="font-display text-lg font-bold text-slate-900">Soft Skills</h2>
            <div className="mt-3 flex gap-2">
              <input
                type="text"
                className="input-field"
                placeholder="Add soft skill..."
                value={softInput}
                onChange={(e) => setSoftInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addTag("soft_skills", softInput, setSoftInput);
                  }
                }}
              />
              <button
                type="button"
                onClick={() => addTag("soft_skills", softInput, setSoftInput)}
                className="btn-secondary shrink-0"
              >
                Add
              </button>
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              {form.soft_skills.map((tag) => (
                <span
                  key={tag}
                  className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700"
                >
                  {tag}
                  <button type="button" onClick={() => removeTag("soft_skills", tag)}>
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {SOFT_SKILL_SUGGESTIONS.filter((s) => !form.soft_skills.includes(s)).map((sug) => (
                <button
                  key={sug}
                  type="button"
                  onClick={() => addTag("soft_skills", sug)}
                  className="rounded-full border border-slate-200 px-2.5 py-1 text-[11px] font-medium text-slate-500 hover:border-emerald-300 hover:text-emerald-700"
                >
                  + {sug}
                </button>
              ))}
            </div>
          </div>

          <div className="card p-6">
            <h2 className="font-display text-lg font-bold text-slate-900">Career Interests</h2>
            <div className="mt-3 flex gap-2">
              <input
                type="text"
                className="input-field"
                placeholder="Add interest (e.g., AI, Web, Data)..."
                value={interestInput}
                onChange={(e) => setInterestInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addTag("career_interests", interestInput, setInterestInput);
                  }
                }}
              />
              <button
                type="button"
                onClick={() => addTag("career_interests", interestInput, setInterestInput)}
                className="btn-secondary shrink-0"
              >
                Add
              </button>
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              {form.career_interests.map((tag) => (
                <span
                  key={tag}
                  className="inline-flex items-center gap-1.5 rounded-full bg-violet-50 px-3 py-1 text-xs font-semibold text-violet-700"
                >
                  {tag}
                  <button type="button" onClick={() => removeTag("career_interests", tag)}>
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {INTEREST_SUGGESTIONS.filter((s) => !form.career_interests.includes(s)).map((sug) => (
                <button
                  key={sug}
                  type="button"
                  onClick={() => addTag("career_interests", sug)}
                  className="rounded-full border border-slate-200 px-2.5 py-1 text-[11px] font-medium text-slate-500 hover:border-violet-300 hover:text-violet-700"
                >
                  + {sug}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Sticky Save Bar */}
        <div className="flex flex-wrap items-center justify-end gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-soft">
          <span className="mr-auto flex items-center gap-1.5 text-xs text-slate-500">
            <Sparkles className="h-4 w-4 text-[#7C3AED]" />
            Changes immediately improve future ML recommendations and skill gap scores.
          </span>
          <button type="submit" disabled={saving} className="btn-primary !px-6 !py-2.5">
            <Save className="h-4 w-4" />
            {saving ? "Saving..." : "Save Profile"}
          </button>
        </div>
      </form>
    </DashboardLayout>
  );
}
