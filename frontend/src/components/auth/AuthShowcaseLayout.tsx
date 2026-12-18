import React from 'react';
import {
  Sparkles,
  Utensils,
  Award,
  Share2,
} from 'lucide-react';

interface AuthShowcaseLayoutProps {
  children: React.ReactNode;
}

const FEATURES = [
  {
    icon: Sparkles,
    iconStyle: 'bg-[#38BDF8]/15 text-[#0284C7] dark:text-[#38BDF8]',
    title: 'Cloud Smart AI & Photo Vision',
    description:
      'Describe meals in plain English or upload a food photo to get instant calorie, protein, carb, and fat breakdowns.',
  },
  {
    icon: Utensils,
    iconStyle: 'bg-[#FF9466]/15 text-[#E0663B] dark:text-[#FF9466]',
    title: 'Precision 100g / 100ml Food Diary',
    description:
      'Log breakfast, lunch, dinner, and snacks with solid/liquid unit detection and custom daily macro targets.',
  },
  {
    icon: Award,
    iconStyle: 'bg-amber-500/15 text-amber-600 dark:text-amber-400',
    title: 'BiteCoins & Rewards Store',
    description:
      'Earn BiteCoins for signing up, logging meals, and streaks—redeem for AI meal plans, OLED themes, and partner coupons.',
  },
  {
    icon: Share2,
    iconStyle: 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400',
    title: 'Refer & Earn Program',
    description:
      'Share your personal referral link so both you and your friend earn bonus BiteCoins backed by an audited ledger.',
  },
];

export const AuthShowcaseLayout: React.FC<AuthShowcaseLayoutProps> = ({ children }) => {
  return (
    <div className="w-full grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center py-2">
      {/* Left Side: Complete Product Information */}
      <section className="lg:col-span-7 order-2 lg:order-1 flex flex-col gap-6">
        <div className="flex flex-col gap-3">
          <h1 className="text-3xl sm:text-4xl xl:text-5xl font-black tracking-tight text-slate-900 dark:text-white leading-[1.12]">
            Track Smarter.{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#E0663B] via-[#FF9466] to-[#0284C7] dark:from-[#FF9466] dark:to-[#38BDF8]">
              Eat Better.
            </span>{' '}
            Earn BiteCoins.
          </h1>

          <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 max-w-2xl leading-relaxed">
            BiteWise combines Cloud Agentic AI, multi-source food nutrition databases, and gamified BiteCoins rewards
            to make daily meal logging effortless, accurate, and rewarding.
          </p>
        </div>

        {/* Core Product Feature Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
          {FEATURES.map((feature) => {
            const Icon = feature.icon;
            return (
              <div
                key={feature.title}
                className="p-4 rounded-2xl bg-white/75 dark:bg-slate-900/65 backdrop-blur-md border border-slate-200/80 dark:border-slate-700/70 shadow-xs flex flex-col gap-2"
              >
                <div className="flex items-center gap-2.5">
                  <div className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${feature.iconStyle}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  <h2 className="text-sm font-extrabold text-slate-900 dark:text-white leading-snug">
                    {feature.title}
                  </h2>
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  {feature.description}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Right Side: Sign In / Create Account Card */}
      <section className="lg:col-span-5 order-1 lg:order-2 flex justify-center lg:justify-end">
        <div className="w-full max-w-md flex flex-col items-center">{children}</div>
      </section>
    </div>
  );
};
