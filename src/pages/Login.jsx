import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Sparkles, Mail, Lock, LogIn, ShieldCheck, GraduationCap } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { useToast } from "../hooks/useToast";
import { getErrorMessage } from "../services/api";

export default function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const { showToast } = useToast();

  const [roleTab, setRoleTab] = useState("student");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await login(email, password, roleTab);
      showToast(`Welcome back, ${data.user.full_name}!`, "success");
      navigate(data.user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (type) => {
    setError("");
    if (type === "admin") {
      setRoleTab("admin");
      setEmail("admin@careerguide.ai");
      setPassword("Admin@12345");
    } else {
      setRoleTab("student");
      setEmail("aarav.sharma@student.edu");
      setPassword("Student@123");
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F8FAFC] lg:flex-row">
      {/* Left Hero Panel */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-gradient-to-br from-[#0F172A] via-[#1E1B4B] to-[#4F46E5] p-12 text-white lg:flex lg:w-1/2">
        <div className="pointer-events-none absolute -right-16 -top-16 h-72 w-72 rounded-full bg-violet-500/30 blur-3xl" />
        <Link to="/" className="relative flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/15 backdrop-blur-sm">
            <Sparkles className="h-5 w-5 text-emerald-300" />
          </div>
          <span className="font-display text-2xl font-extrabold">CareerAI</span>
        </Link>

        <div className="relative max-w-md">
          <h1 className="font-display text-4xl font-extrabold leading-tight">
            Your AI-Powered Career Navigator Awaits.
          </h1>
          <p className="mt-4 text-sm leading-relaxed text-indigo-100/85">
            Sign in to complete your career assessment, review explainable ML recommendations,
            analyze skill gaps, and track your learning roadmap progress.
          </p>
          <div className="mt-8 space-y-3 rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-md">
            <p className="text-xs font-semibold uppercase tracking-wider text-indigo-200">
              Quick Demo Credentials
            </p>
            <div className="flex flex-col gap-2">
              <button
                type="button"
                onClick={() => fillDemo("student")}
                className="flex items-center justify-between rounded-xl bg-white/10 px-3.5 py-2.5 text-left text-xs transition hover:bg-white/20"
              >
                <span>
                  <strong className="block text-white">Student Demo</strong>
                  aarav.sharma@student.edu / Student@123
                </span>
                <span className="rounded-md bg-emerald-400/20 px-2 py-0.5 font-semibold text-emerald-300">
                  Fill
                </span>
              </button>
              <button
                type="button"
                onClick={() => fillDemo("admin")}
                className="flex items-center justify-between rounded-xl bg-white/10 px-3.5 py-2.5 text-left text-xs transition hover:bg-white/20"
              >
                <span>
                  <strong className="block text-white">Admin Demo</strong>
                  admin@careerguide.ai / Admin@12345
                </span>
                <span className="rounded-md bg-indigo-300/20 px-2 py-0.5 font-semibold text-indigo-200">
                  Fill
                </span>
              </button>
            </div>
          </div>
        </div>

        <p className="relative text-xs text-indigo-200/70">
          JWT Authenticated • Role-Based Access • PBKDF2 Password Hashing
        </p>
      </div>

      {/* Right Form Panel */}
      <div className="flex flex-1 flex-col items-center justify-center px-4 py-12 sm:px-6 lg:px-12">
        <div className="w-full max-w-md">
          <div className="mb-8 text-center lg:hidden">
            <Link to="/" className="inline-flex items-center gap-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#4F46E5] to-[#7C3AED] text-white">
                <Sparkles className="h-5 w-5" />
              </div>
              <span className="font-display text-xl font-extrabold text-slate-900">CareerAI</span>
            </Link>
          </div>

          <div className="card p-7 sm:p-8">
            <h2 className="font-display text-2xl font-extrabold text-slate-900">Sign In</h2>
            <p className="mt-1 text-sm text-slate-500">
              Access your {roleTab === "admin" ? "admin console" : "student career dashboard"}
            </p>

            {/* Role Toggle */}
            <div className="mt-6 grid grid-cols-2 gap-2 rounded-xl bg-slate-100 p-1">
              <button
                type="button"
                onClick={() => {
                  setRoleTab("student");
                  setError("");
                }}
                className={`flex items-center justify-center gap-2 rounded-lg py-2 text-sm font-semibold transition ${
                  roleTab === "student"
                    ? "bg-white text-[#4F46E5] shadow-sm"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <GraduationCap className="h-4 w-4" /> Student
              </button>
              <button
                type="button"
                onClick={() => {
                  setRoleTab("admin");
                  setError("");
                }}
                className={`flex items-center justify-center gap-2 rounded-lg py-2 text-sm font-semibold transition ${
                  roleTab === "admin"
                    ? "bg-white text-[#4F46E5] shadow-sm"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <ShieldCheck className="h-4 w-4" /> Admin
              </button>
            </div>

            {error && (
              <div className="mt-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label className="label-text">Email Address</label>
                <div className="relative">
                  <Mail className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
                  <input
                    type="email"
                    required
                    className="input-field pl-10"
                    placeholder="name@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </div>
              </div>

              <div>
                <label className="label-text">Password</label>
                <div className="relative">
                  <Lock className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
                  <input
                    type="password"
                    required
                    className="input-field pl-10"
                    placeholder="Enter your password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </div>
              </div>

              <button type="submit" disabled={loading} className="btn-primary w-full !py-3">
                <LogIn className="h-4 w-4" />
                {loading ? "Signing in..." : `Sign In as ${roleTab === "admin" ? "Admin" : "Student"}`}
              </button>
            </form>

            {/* Mobile quick-fill */}
            <div className="mt-5 flex justify-center gap-3 text-xs lg:hidden">
              <button type="button" onClick={() => fillDemo("student")} className="font-semibold text-[#4F46E5] underline">
                Fill Student Demo
              </button>
              <span className="text-slate-300">|</span>
              <button type="button" onClick={() => fillDemo("admin")} className="font-semibold text-[#7C3AED] underline">
                Fill Admin Demo
              </button>
            </div>

            <p className="mt-6 text-center text-sm text-slate-600">
              Don&apos;t have an account?{" "}
              <Link to="/register" className="font-semibold text-[#4F46E5] hover:underline">
                Register as Student
              </Link>
            </p>
          </div>

          <p className="mt-6 text-center text-xs text-slate-500">
            <Link to="/" className="hover:text-[#4F46E5]">← Back to Home</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
