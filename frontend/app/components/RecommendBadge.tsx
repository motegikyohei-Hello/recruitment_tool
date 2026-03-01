"use client";

import { RECOMMENDATION_CONFIG } from '../types';

interface RecommendBadgeProps {
  recommendation: 'A' | 'B' | 'C' | 'D';
  size?: 'sm' | 'md' | 'lg';
}

export default function RecommendBadge({
  recommendation,
  size = 'md'
}: RecommendBadgeProps) {
  const config = RECOMMENDATION_CONFIG[recommendation];

  const sizeClasses = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  }[size];

  return (
    <div
      className={`inline-flex items-center gap-2 rounded-full font-bold text-white ${sizeClasses}`}
      style={{ backgroundColor: config.color }}
    >
      <span className="text-xl">{recommendation}</span>
      <span className="font-medium">{config.label}</span>
    </div>
  );
}
