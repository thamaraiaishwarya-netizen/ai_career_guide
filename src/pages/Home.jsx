import { Link } from "react-router-dom";
import {
  Sparkles,
  BrainCircuit,
  Target,
  Map,
  ShieldCheck,
  ArrowRight,
  Code2,
  BarChart3,
  Cpu,
  Globe,
  Cloud,
  Palette,
  Briefcase,
  CheckCircle2,
  TrendingUp,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

const DOMAINS = [
  { name: "Software Development", icon: Code2, color: "text-indigo-600 bg-indigo-50" },
  { name: "Data Science", icon: BarChart3, color: "text-violet-600 bg-violet-50" },
  { name: "Artificial Intelligence", icon: BrainCircuit, color: "text-fuchsia-600 bg-fuchsia-50" },
  { name: "Machine Learning", icon: Cpu, color: "text-purple-600 bg-purple-50" },
  { name: "Web Development", icon: Globe, color: "text-sky-600 bg-sky-50" },
  { name: "Cybersecurity", icon: ShieldCheck, color: "text-emerald-600 bg-emerald-50" },
  { name: "Cloud Computing", icon: Cloud, color: "text-blue-600 bg-blue-50" },
  { name: "UI/UX Design", icon: Palette, color: "text-pink-600 bg-pink-50" },
  { name: "Business Analytics", icon: Briefcase, color: "text-amber-600 bg-amber-50" },
];

const STEPS = [
  {
    num: "01",
    title: "Build Your Student Profile",
    desc: "Add your education, academic marks, technical skills with proficiency levels, soft skills, and career interests.",
  },
  {
    num: "02",
    title: "Complete AI Career Assessment",
    desc: "Answer structured questions spanning programming, logical reasoning, problem-solving, communication, and domain preferences.",
  },
  {
    num: "03",
    title: "Get Explainable ML Matches",
    desc: "Our Random Forest, Decision Tree, and Cosine Similarity engine ranks your Top 5 careers with transparent matching scores.",
  },
  {
    num: "04",
    title: "Close Gaps & Follow Roadmap",
    desc: "Analyze missing skills and progress step-by-step from Beginner to Advanced with curated free learning resources.",
  },
];

const FEATURES = [
  {
    icon: BrainCircuit,
    title: "Hybrid Explainable ML Engine",
    desc: "Combines Random Forest probability, Decision Tree classification, and Cosine Similarity over your exact skill and interest vectors.",
  },
  {
    icon: Target,
    title: "Precision Skill Gap Diagnostics",
    desc: "Compares Beginner, Intermediate, and Advanced proficiency against real role requirements to spotlight high-priority gaps.",
  },
  {
    icon: Map,
    title: "Personalized Learning Roadmaps",
    desc: "Structured Beginner → Intermediate → Advanced learning plans with free resources, duration estimates, and progress tracking.",
  },
  {
    icon: TrendingUp,
    title: "Interactive Analytics Dashboards",
    desc: "Beautiful Recharts visualizations for both students tracking readiness and admins monitoring cohorts and retraining datasets.",
  },
];

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col bg-[#F8FAFC]">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-[#0F172A] via-[#1E1B4B] to-[#312E81] text-white">
        <div className="pointer-events-none absolute -top-24 right-0 h-96 w-96 rounded-full bg-[#7C3AED]/30 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 left-0 h-80 w-80 rounded-full bg-[#4F46E5]/30 blur-3xl" />

        <div className="relative mx-auto grid max-w-7xl grid-cols-1 items-center gap-12 px-4 py-20 sm:px-6 lg:grid-cols-12 lg:px-8 lg:py-24">
          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-400/30 bg-white/10 px-4 py-1.5 text-xs font-semibold text-indigo-100 backdrop-blur-sm">
              <Sparkles className="h-3.5 w-3.5 text-emerald-400" />
              Powered by Random Forest, Decision Tree & Cosine Similarity
            </div>
            <h1 className="mt-6 font-display text-4xl font-extrabold leading-tight tracking-tight sm:text-5xl lg:text-6xl">
              Discover Your Ideal Career Path with{" "}
              <span className="bg-gradient-to-r from-indigo-300 via-violet-300 to-emerald-300 bg-clip-text text-transparent">
                Explainable AI
              </span>
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-indigo-100/85 sm:text-lg">
              Analyze your academic percentage, technical skills, aptitude scores, and
              interests using trained Machine Learning models — then turn recommendations
              into action with skill gap analysis and step-by-step learning roadmaps.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-[#4F46E5] to-[#7C3AED] px-6 py-3.5 text-sm font-bold text-white shadow-glow transition hover:brightness-110"
              >
                Start Career Assessment <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/about"
                className="inline-flex items-center gap-2 rounded-xl border border-white/25 bg-white/10 px-6 py-3.5 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/20"
              >
                Explore How AI Works
              </Link>
            </div>

            <div className="mt-10 grid grid-cols-3 gap-6 border-t border-white/15 pt-8 sm:max-w-lg">
              <div>
                <p className="font-display text-2xl font-extrabold text-white">94%</p>
                <p className="text-xs text-indigo-200">RF Model Accuracy</p>
              </div>
              <div>
                <p className="font-display text-2xl font-extrabold text-emerald-400">14+</p>
                <p className="text-xs text-indigo-200">Tech Career Tracks</p>
              </div>
              <div>
                <p className="font-display text-2xl font-extrabold text-white">50+</p>
                <p className="text-xs text-indigo-200">Mapped Tech Skills</p>
              </div>
            </div>
          </div>

          {/* Interactive-style Preview Card */}
          <div className="lg:col-span-5">
            <div className="rounded-3xl border border-white/15 bg-white/10 p-6 shadow-2xl backdrop-blur-xl">
              <div className="flex items-center justify-between border-b border-white/15 pb-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-indigo-200">
                    Illustrative ML Output
                  </p>
                  <p className="mt-0.5 font-display text-lg font-bold text-white">
                    Student Career Match Report
                  </p>
                </div>
                <span className="rounded-full bg-emerald-500/20 px-3 py-1 text-xs font-semibold text-emerald-300">
                  Live Engine
                </span>
              </div>

              <div className="mt-4 flex flex-wrap gap-1.5 text-[11px]">
                {["BCA", "Python", "HTML", "SQL", "Problem Solving"].map((tag) => (
                  <span key={tag} className="rounded-full bg-white/15 px-2.5 py-1 text-indigo-100">
                    {tag}
                  </span>
                ))}
              </div>

              <div className="mt-5 space-y-3.5">
                {[
                  { name: "Python Developer", score: 92, color: "from-emerald-400 to-teal-400" },
                  { name: "Data Analyst", score: 85, color: "from-indigo-400 to-violet-400" },
                  { name: "Web Developer", score: 80, color: "from-sky-400 to-indigo-400" },
                  { name: "Software Tester", score: 74, color: "from-violet-400 to-purple-400" },
                ].map((item) => (
                  <div key={item.name} className="rounded-xl bg-white/10 p-3">
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-semibold text-white">{item.name}</span>
                      <span className="font-bold text-emerald-300">{item.score}%</span>
                    </div>
                    <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/15">
                      <div
                        className={`h-full rounded-full bg-gradient-to-r ${item.color}`}
                        style={{ width: `${item.score}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <p className="mt-4 flex items-center gap-1.5 text-[11px] text-indigo-200/80">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Illustrative preview — sign in to compute scores from trained ML models.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Core Features */}
      <section className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <span className="text-xs font-bold uppercase tracking-widest text-[#4F46E5]">
            Platform Capabilities
          </span>
          <h2 className="mt-2 font-display text-3xl font-extrabold text-slate-900 sm:text-4xl">
            End-to-End AI Career Intelligence
          </h2>
          <p className="mt-3 text-slate-600">
            Everything students need to move from uncertainty to a clear, skill-backed career roadmap.
          </p>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((feat) => {
            const Icon = feat.icon;
            return (
              <div
                key={feat.title}
                className="card p-6 transition-all duration-200 hover:-translate-y-1 hover:border-indigo-200 hover:shadow-md"
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-[#4F46E5]/10 to-[#7C3AED]/15 text-[#4F46E5]">
                  <Icon className="h-6 w-6" />
                </div>
                <h3 className="mt-4 font-display text-lg font-bold text-slate-900">
                  {feat.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">
                  {feat.desc}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* How It Works */}
      <section className="border-y border-slate-200/70 bg-white py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <span className="text-xs font-bold uppercase tracking-widest text-[#7C3AED]">
              Simple 4-Step Journey
            </span>
            <h2 className="mt-2 font-display text-3xl font-extrabold text-slate-900 sm:text-4xl">
              How CareerAI Guides Your Future
            </h2>
          </div>

          <div className="mt-12 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
            {STEPS.map((step) => (
              <div key={step.num} className="relative rounded-2xl border border-slate-200 bg-[#F8FAFC] p-6">
                <span className="font-display text-3xl font-extrabold text-[#4F46E5]/20">
                  {step.num}
                </span>
                <h3 className="mt-2 font-display text-lg font-bold text-slate-900">
                  {step.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">
                  {step.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Career Domains */}
      <section className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <span className="text-xs font-bold uppercase tracking-widest text-[#10B981]">
            9 High-Growth Domains
          </span>
          <h2 className="mt-2 font-display text-3xl font-extrabold text-slate-900 sm:text-4xl">
            Explore Modern Technology Career Tracks
          </h2>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {DOMAINS.map((dom) => {
            const Icon = dom.icon;
            return (
              <div
                key={dom.name}
                className="card flex items-center gap-4 p-5 transition hover:border-indigo-200 hover:shadow-md"
              >
                <div className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${dom.color}`}>
                  <Icon className="h-6 w-6" />
                </div>
                <div>
                  <h3 className="font-display text-base font-bold text-slate-900">
                    {dom.name}
                  </h3>
                  <p className="text-xs text-slate-500">ML-mapped roles & learning paths</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto mb-20 w-full max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-[#4F46E5] to-[#7C3AED] px-6 py-14 text-center text-white shadow-glow sm:px-12">
          <h2 className="font-display text-3xl font-extrabold sm:text-4xl">
            Ready to Unlock Your Personalized Career Blueprint?
          </h2>
          <p className="mx-auto mt-3 max-w-xl text-indigo-100">
            Create your free student account, take the 5-minute assessment, and receive
            explainable AI career recommendations immediately.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-4">
            <Link
              to="/register"
              className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3.5 text-sm font-bold text-[#4F46E5] shadow-md transition hover:bg-indigo-50"
            >
              Create Free Account <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 rounded-xl border border-white/40 bg-white/10 px-6 py-3.5 text-sm font-semibold text-white transition hover:bg-white/20"
            >
              Sign In to Dashboard
            </Link>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
