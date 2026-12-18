import React from 'react';
import { ThemeToggle } from '../ui/ThemeToggle';
import { BiteWiseLogo } from '../ui/BiteWiseLogo';

interface AuthBackgroundProps {
  children: React.ReactNode;
}

export const AuthBackground: React.FC<AuthBackgroundProps> = ({ children }) => {
  return (
    <div className="relative min-h-dvh w-full overflow-hidden flex flex-col bg-gradient-to-br from-[#FFF8F2] via-[#FAF7F2] to-[#EEF8FF] dark:from-[#090F1E] dark:via-[#0F172A] dark:to-[#0B192C] text-slate-900 dark:text-slate-100">
      {/* Subtle architectural dot grid */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-45 dark:opacity-25"
        style={{
          backgroundImage:
            'radial-gradient(circle at 1px 1px, rgba(148, 163, 184, 0.35) 1px, transparent 0)',
          backgroundSize: '28px 28px',
        }}
      />

      {/* Top-left warm peach ambient glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-32 -left-28 w-[34rem] h-[34rem] rounded-full bg-gradient-to-br from-[#FF9466]/35 via-[#FFB791]/25 to-transparent blur-3xl animate-float-slow dark:from-[#FF9466]/20 dark:via-[#E0663B]/10"
      />

      {/* Bottom-right sky cyan AI glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -bottom-36 -right-24 w-[36rem] h-[36rem] rounded-full bg-gradient-to-tl from-[#38BDF8]/30 via-[#81D4FA]/20 to-transparent blur-3xl animate-float-slower dark:from-[#38BDF8]/20 dark:via-[#0284C7]/10"
      />

      {/* Center-right fresh emerald & BiteCoin gold accent */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute top-1/3 right-[8%] w-72 h-72 rounded-full bg-gradient-to-br from-emerald-400/20 via-amber-300/15 to-transparent blur-3xl animate-float-slow dark:from-emerald-500/12 dark:via-amber-400/10"
      />

      {/* Subtle macro ring geometric accents */}
      <svg
        aria-hidden="true"
        className="pointer-events-none absolute -left-24 bottom-12 w-80 h-80 text-[#FF9466]/15 dark:text-[#FF9466]/10"
        viewBox="0 0 200 200"
        fill="none"
      >
        <circle cx="100" cy="100" r="82" stroke="currentColor" strokeWidth="1.5" strokeDasharray="8 8" />
        <circle cx="100" cy="100" r="56" stroke="currentColor" strokeWidth="1.5" />
      </svg>

      <svg
        aria-hidden="true"
        className="pointer-events-none absolute -right-20 top-14 w-72 h-72 text-[#38BDF8]/20 dark:text-[#38BDF8]/10"
        viewBox="0 0 200 200"
        fill="none"
      >
        <circle cx="100" cy="100" r="78" stroke="currentColor" strokeWidth="1.5" strokeDasharray="6 10" />
        <circle cx="100" cy="100" r="48" stroke="currentColor" strokeWidth="1.5" />
      </svg>

      {/* Top header with BiteWise logo on top-left and theme toggle on top-right */}
      <header className="relative z-20 flex items-center justify-between max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-5">
        <div className="flex items-center gap-2.5">
          <BiteWiseLogo size="md" />
          <span className="font-black text-xl tracking-tight text-slate-900 dark:text-white">
            Bite<span className="text-[#FF7E4F]">Wise</span>
          </span>
        </div>
        <ThemeToggle />
      </header>

      {/* Main auth content */}
      <main className="relative z-10 flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pb-10 pt-2 flex flex-col items-center justify-center">
        {children}
      </main>
    </div>
  );
};
