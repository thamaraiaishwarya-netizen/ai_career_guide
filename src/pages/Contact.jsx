import { useState } from "react";
import { Mail, MapPin, Phone, Send, CheckCircle2 } from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import api, { getErrorMessage } from "../services/api";
import { useToast } from "../hooks/useToast";

export default function Contact() {
  const { showToast } = useToast();
  const [form, setForm] = useState({ name: "", email: "", subject: "", message: "" });
  const [submitting, setSubmitting] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.post("/contact", form);
      setSent(true);
      setForm({ name: "", email: "", subject: "", message: "" });
      showToast("Your message has been sent successfully!", "success");
    } catch (err) {
      const msg = getErrorMessage(err);
      setError(msg);
      showToast(msg, "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F8FAFC]">
      <Navbar />

      <div className="mx-auto w-full max-w-6xl flex-1 px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <span className="text-xs font-bold uppercase tracking-widest text-[#4F46E5]">
            Get in Touch
          </span>
          <h1 className="mt-2 font-display text-3xl font-extrabold text-slate-900 sm:text-4xl">
            Contact the CareerAI Team
          </h1>
          <p className="mt-3 text-slate-600">
            Have questions about career assessments, institutional demos, or the ML engine?
            Drop us a message and our team will get back to you.
          </p>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="space-y-4 lg:col-span-4">
            {[
              { icon: Mail, title: "Email Support", value: "support@careerguide.ai" },
              { icon: Phone, title: "Phone", value: "+91 (800) 555-0194" },
              { icon: MapPin, title: "Academic Lab", value: "Computer Science Dept, Innovation Block" },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.title} className="card flex items-start gap-4 p-5">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-[#4F46E5]">
                    <Icon className="h-5 w-5" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">{item.title}</h3>
                    <p className="mt-0.5 text-sm text-slate-600">{item.value}</p>
                  </div>
                </div>
              );
            })}
          </div>

          <div className="card p-6 sm:p-8 lg:col-span-8">
            {sent ? (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <div className="flex h-14 w-14 items-center justify-center rounded-full bg-emerald-50 text-[#10B981]">
                  <CheckCircle2 className="h-8 w-8" />
                </div>
                <h2 className="mt-4 font-display text-2xl font-bold text-slate-900">
                  Message Received!
                </h2>
                <p className="mt-2 max-w-md text-sm text-slate-600">
                  Thank you for contacting CareerAI. Your inquiry has been stored and our team
                  will review it shortly.
                </p>
                <button onClick={() => setSent(false)} className="btn-secondary mt-6">
                  Send Another Message
                </button>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-5">
                {error && (
                  <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
                    {error}
                  </div>
                )}
                <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
                  <div>
                    <label className="label-text">Your Name</label>
                    <input
                      type="text"
                      required
                      className="input-field"
                      placeholder="e.g., Ananya Patel"
                      value={form.name}
                      onChange={(e) => setForm({ ...form, name: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="label-text">Email Address</label>
                    <input
                      type="email"
                      required
                      className="input-field"
                      placeholder="you@university.edu"
                      value={form.email}
                      onChange={(e) => setForm({ ...form, email: e.target.value })}
                    />
                  </div>
                </div>
                <div>
                  <label className="label-text">Subject</label>
                  <input
                    type="text"
                    required
                    className="input-field"
                    placeholder="How can we help?"
                    value={form.subject}
                    onChange={(e) => setForm({ ...form, subject: e.target.value })}
                  />
                </div>
                <div>
                  <label className="label-text">Message</label>
                  <textarea
                    required
                    rows={5}
                    className="input-field resize-none"
                    placeholder="Write your question or feedback..."
                    value={form.message}
                    onChange={(e) => setForm({ ...form, message: e.target.value })}
                  />
                </div>
                <button type="submit" disabled={submitting} className="btn-primary w-full sm:w-auto">
                  <Send className="h-4 w-4" />
                  {submitting ? "Sending..." : "Send Message"}
                </button>
              </form>
            )}
          </div>
        </div>
      </div>

      <Footer />
    </div>
  );
}
