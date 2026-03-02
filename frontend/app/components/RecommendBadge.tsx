"use client";

import { RECOMMENDATION_CONFIG } from '../types';

const RECOMMENDATION_DESCRIPTIONS: Record<string, string> = {
  A: '書類選考通過を強く推薦します',
  B: '条件面の擦り合わせ次第で推薦可能です',
  C: '面接で懸念点の確認が必要です',
  D: '要件とのミスマッチが大きいです',
};

interface RecommendBadgeProps {
  recommendation: 'A' | 'B' | 'C' | 'D';
  size?: 'sm' | 'md' | 'lg';
  showDescription?: boolean;
}

export default function RecommendBadge({
  recommendation,
  size = 'md',
  showDescription = false,
}: RecommendBadgeProps) {
  const config = RECOMMENDATION_CONFIG[recommendation];

  const sizeClasses = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  }[size];

  return (
    <div className="inline-flex flex-col items-center">
      {/* バッジ */}
      <div
        className={`inline-flex items-center gap-2 rounded-full font-bold text-white ${sizeClasses}`}
        style={{ backgroundColor: config.color }}
      >
        <span className="text-xl">{recommendation}</span>
        <span className="font-medium">{config.label}</span>
      </div>

      {/* 説明テキスト */}
      {showDescription && (
        <p className="text-xs text-gray-500 mt-1">
          {RECOMMENDATION_DESCRIPTIONS[recommendation]}
        </p>
      )}
    </div>
  );
}
