import React, { useEffect, useState } from 'react';
import { ExternalLink, Sparkles } from 'lucide-react';
import { API_BASE_URL } from '../../lib/api';

interface AdBannerData {
  sponsorName: string;
  description: string;
  targetUrl: string;
  badgeText: string;
}

export const SponsoredBanner: React.FC = () => {
  const [banner, setBanner] = useState<AdBannerData>({
    sponsorName: 'NutriPure',
    description: 'Clean plant-based protein for active lifestyles.',
    targetUrl: 'https://example.com',
    badgeText: 'Sponsored',
  });

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/ads/banner`)
      .then((res) => res.json())
      .then((json) => {
        if (json.success && json.data) {
          setBanner({
            sponsorName: json.data.sponsorName || 'NutriPure',
            description: json.data.description || 'Clean plant-based protein for active lifestyles.',
            targetUrl: json.data.targetUrl || 'https://example.com',
            badgeText: json.data.badgeText || 'Sponsored',
          });
        }
      })
      .catch(() => {
        // Keep default banner when offline
      });
  }, []);

  return (
    <div className="w-full bg-white dark:bg-slate-800 border border-slate-200/80 dark:border-slate-700/80 rounded-xl p-3 shadow-xs flex items-center justify-between gap-3 text-xs">
      <div className="flex items-center gap-2.5 min-w-0">
        <span className="shrink-0 inline-flex items-center gap-1 bg-amber-500/10 text-amber-600 dark:text-amber-400 px-2 py-0.5 rounded-md font-semibold text-[10px] uppercase tracking-wider">
          <Sparkles className="w-3 h-3" />
          {banner.badgeText}
        </span>
        <p className="text-slate-600 dark:text-slate-300 font-medium truncate">
          <strong className="text-slate-900 dark:text-white font-semibold">{banner.sponsorName}:</strong>{' '}
          {banner.description}
        </p>
      </div>
      <a
        href={banner.targetUrl}
        target="_blank"
        rel="noopener noreferrer"
        className="shrink-0 text-[#FFBE91] hover:text-[#E09B6E] font-semibold flex items-center gap-1 transition-colors"
      >
        <span>Learn More</span>
        <ExternalLink className="w-3.5 h-3.5" />
      </a>
    </div>
  );
};
