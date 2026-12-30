import { Sparkles } from "lucide-react";

export default function LoadingSpinner({ fullScreen = false, label = "Loading..." }) {
  if (fullScreen) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center bg-[#F8FAFC]">
        <div className="relative flex h-14 w-14 items-center justify-center">
          <div className="absolute inset-0 animate-spin rounded-full border-4 border-indigo-100 border-t-[#4F46E5]" />
          <Sparkles className="h-6 w-6 text-[#7C3AED]" />
        </div>
        <p className="mt-4 text-sm font-medium text-slate-600">{label}</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center py-16">
      <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-100 border-t-[#4F46E5]" />
      <p className="mt-3 text-sm font-medium text-slate-500">{label}</p>
    </div>
  );
}
