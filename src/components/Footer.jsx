import { Link } from "react-router-dom";
import { Sparkles, Github, Mail, ShieldCheck, BrainCircuit } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-4">
          <div className="md:col-span-2">
            <Link to="/" className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#4F46E5] to-[#7C3AED] text-white">
                <Sparkles className="h-5 w-5" />
              </div>
              <span className="font-display text-lg font-extrabold text-[#0F172A]">
                Career<span className="text-[#4F46E5]">AI</span>
              </span>
            </Link>
            <p className="mt-3 max-w-md text-sm leading-relaxed text-slate-500">
              An intelligent full-stack career guidance platform combining Random Forest,
              Decision Tree, and Cosine Similarity ML models to deliver explainable career
              recommendations, skill gap diagnostics, and personalized learning roadmaps.
            </p>
            <div className="mt-4 flex flex-wrap gap-3 text-xs font-medium text-slate-500">
              <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 px-3 py-1 text-indigo-700">
                <BrainCircuit className="h-3.5 w-3.5" /> Explainable ML
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-emerald-700">
                <ShieldCheck className="h-3.5 w-3.5" /> JWT Secured
              </span>
            </div>
          </div>

          <div>
            <h4 className="text-sm font-bold text-slate-900">Platform</h4>
            <ul className="mt-3 space-y-2 text-sm text-slate-500">
              <li><Link to="/" className="hover:text-[#4F46E5]">Home</Link></li>
              <li><Link to="/about" className="hover:text-[#4F46E5]">About & ML Engine</Link></li>
              <li><Link to="/register" className="hover:text-[#4F46E5]">Student Sign Up</Link></li>
              <li><Link to="/login" className="hover:text-[#4F46E5]">Login Portal</Link></li>
              <li><Link to="/contact" className="hover:text-[#4F46E5]">Contact Support</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-bold text-slate-900">Core Modules</h4>
            <ul className="mt-3 space-y-2 text-sm text-slate-500">
              <li><Link to="/assessment" className="hover:text-[#4F46E5]">Career Assessment</Link></li>
              <li><Link to="/recommendations" className="hover:text-[#4F46E5]">AI Recommendations</Link></li>
              <li><Link to="/skill-gaps" className="hover:text-[#4F46E5]">Skill Gap Analysis</Link></li>
              <li><Link to="/roadmap" className="hover:text-[#4F46E5]">Learning Roadmap</Link></li>
              <li><Link to="/admin" className="hover:text-[#4F46E5]">Admin Analytics</Link></li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-center justify-between gap-4 border-t border-slate-100 pt-6 text-xs text-slate-500 sm:flex-row">
          <p>© {new Date().getFullYear()} CareerAI — AI-Based Career Guidance System. Academic & Portfolio Project.</p>
          <div className="flex items-center gap-4">
            <span className="inline-flex items-center gap-1"><Mail className="h-3.5 w-3.5" /> support@careerguide.ai</span>
            <span className="inline-flex items-center gap-1"><Github className="h-3.5 w-3.5" /> React + Flask + MySQL + ML</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
