import React, { useId } from 'react';

interface BiteWiseLogoProps {
  size?: 'xs' | 'sm' | 'md' | 'lg';
  className?: string;
}

const SIZE_MAP = {
  xs: 'w-6 h-6 rounded-lg',
  sm: 'w-8 h-8 rounded-xl',
  md: 'w-10 h-10 rounded-2xl',
  lg: 'w-14 h-14 rounded-2xl',
};

export const BiteWiseLogo: React.FC<BiteWiseLogoProps> = ({ size = 'md', className = '' }) => {
  const gradId = useId();

  return (
    <div
      className={`inline-flex items-center justify-center shrink-0 shadow-md shadow-[#FF8A5B]/25 overflow-hidden ${SIZE_MAP[size]} ${className}`}
    >
      <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" className="w-full h-full">
        <defs>
          <linearGradient id={gradId} x1="6" y1="6" x2="58" y2="58" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#FFB084" />
            <stop offset="55%" stopColor="#FF7E4F" />
            <stop offset="100%" stopColor="#DC4C26" />
          </linearGradient>
        </defs>

        {/* Squircle backdrop */}
        <rect width="64" height="64" rx="16" fill={`url(#${gradId})`} />

        {/* Subtle inner rim */}
        <rect x="1.5" y="1.5" width="61" height="61" rx="14.5" stroke="white" strokeOpacity="0.22" strokeWidth="1.5" />

        {/* Fresh leaf sprout */}
        <path
          d="M31.5 19.5C31.5 14.5 36.2 11 41 11.5C41.2 16.3 37.2 20.2 31.5 19.5Z"
          fill="#FFFFFF"
          fillOpacity="0.92"
        />

        {/* Bitten apple/core silhouette (circle with clean upper-right bite cutout) */}
        <path
          d="M32 21.5C23.4 21.5 17 28 17 36.5C17 45 23.4 51.5 32 51.5C39.8 51.5 46 46 46.8 38.6C42.2 38.1 38.6 34.2 38.6 29.4C38.6 26.8 39.7 24.4 41.5 22.8C38.8 21.9 35.5 21.5 32 21.5Z"
          fill="#FFFFFF"
        />

        {/* Inner smile/macro arc accent */}
        <path
          d="M24 37.5C24.8 41.5 28.2 44.2 32.3 44.2"
          stroke="#FF7E4F"
          strokeWidth="2.8"
          strokeLinecap="round"
        />

        {/* AI 4-point smart spark nested in the bite */}
        <path
          d="M47 17L48.6 21.4L53 23L48.6 24.6L47 29L45.4 24.6L41 23L45.4 21.4L47 17Z"
          fill="#FFF7ED"
        />
      </svg>
    </div>
  );
};
