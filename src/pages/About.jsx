import { Link } from "react-router-dom";
import {
  BrainCircuit,
  Database,
  Layers,
  ShieldCheck,
  Sparkles,
  GitBranch,
  Sigma,
  Award,
  ArrowRight,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

export default function About() {
  const models = [
    {
      icon: Layers,
      title: "Random Forest Classifier",
      weight: "40% Weight",
      desc: "An ensemble of 220 decision trees trained on 1,750+ labeled student profiles across 14 careers, delivering calibrated multi-class probability scores and ~94% accuracy.",
    },
    {
      icon: Sigma,
      title: "Content-Based & Cosine Similarity",
      weight: "35% Weight",
      desc: "Encodes every student's proficiency-weighted technical skills, career interests, and preferred domains as vectors and measures true cosine similarity against each role.",
    },
    {
      icon: Award,
      title: "Academic & Education Fit",
      weight: "15% Weight",
      desc: "Evaluates academic percentage benchmarks and qualification alignment (BCA, BTech, BSc, MCA, BBA, etc.) to keep recommendations grounded and achievable.",
    },
    {
      icon: GitBranch,
      title: "Decision Tree Classifier",
      weight: "10% Weight",
      desc: "An interpretable baseline classifier providing independent cross-model agreement signals and explainable decision validation alongside the ensemble.",
    },
  ];

  return (
    <div className="flex min-h-screen flex-col bg-[#F8FAFC]">
      <Navbar />

      <section className="bg-gradient-to-br from-[#0F172A] via-[#1E1B4B] to-[#312E81] py-20 text-white">
        <div className="mx-auto max-w-5xl px-4 text-center sm:px-6 lg:px-8">
          <div className="inline-flex items-center gap-2 rounded-full border border-indigo-400/30 bg-white/10 px-4 py-1.5 text-xs font-semibold text-indigo-100">
            <Sparkles className="h-3.5 w-3.5 text-emerald-400" /> About the Platform
          </div>
          <h1 className="mt-5 font-display text-4xl font-extrabold sm:text-5xl">
            Explainable Machine Learning for Smarter Career Decisions
          </h1>
          <p className="mx-auto mt-5 max-w-3xl text-base leading-relaxed text-indigo-100/85 sm:text-lg">
            CareerAI is a full-stack academic and portfolio web application built with React,
            Tailwind CSS, Python Flask, MySQL, and Scikit-learn. Instead of generic static quizzes,
            it runs real trained ML models to recommend suitable tech careers and explain every match.
          </p>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <span className="text-xs font-bold uppercase tracking-widest text-[#4F46E5]">
            Hybrid Recommendation Pipeline
          </span>
          <h2 className="mt-2 font-display text-3xl font-extrabold text-slate-900">
            How Our AI Scoring Works
          </h2>
        </div>

        <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-2">
          {models.map((m) => {
            const Icon = m.icon;
            return (
              <div key={m.title} className="card p-6">
                <div className="flex items-center justify-between">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-[#4F46E5]">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-bold text-[#7C3AED]">
                    {m.weight}
                  </span>
                </div>
                <h3 className="mt-4 font-display text-xl font-bold text-slate-900">{m.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{m.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      <section className="border-t border-slate-200 bg-white py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <h2 className="text-center font-display text-3xl font-extrabold text-slate-900">
            Full-Stack Technology Architecture
          </h2>
          <div className="mt-10 grid grid-cols-1 gap-6 md:grid-cols-3">
            {[
              {
                icon: BrainCircuit,
                title: "Machine Learning Layer",
                items: ["Python 3.13 + Scikit-learn", "Pandas & NumPy Pipelines", "Joblib Model Persistence", "Live Admin Retraining"],
              },
              {
                icon: Database,
                title: "Backend & Database",
                items: ["Flask REST API Blueprints", "SQLAlchemy ORM + MySQL 8.0", "11 Normalized Core Tables", "Automated Seeding & Validation"],
              },
              {
                icon: ShieldCheck,
                title: "Frontend & Security",
                items: ["React.js + Tailwind CSS", "Recharts Interactive Analytics", "PBKDF2 Password Hashing", "JWT Role-Based Access Control"],
              },
            ].map((col) => {
              const Icon = col.icon;
              return (
                <div key={col.title} className="rounded-2xl border border-slate-200 bg-[#F8FAFC] p-6">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-[#4F46E5] to-[#7C3AED] text-white">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="mt-4 font-display text-lg font-bold text-slate-900">{col.title}</h3>
                  <ul className="mt-3 space-y-2 text-sm text-slate-600">
                    {col.items.map((item) => (
                      <li key={item} className="flex items-center gap-2">
                        <span className="h-1.5 w-1.5 rounded-full bg-[#10B981]" />
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>
              );
            })}
          </div>

          <div className="mt-12 text-center">
            <Link to="/register" className="btn-primary !px-7 !py-3">
              Try the AI Engine Now <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
