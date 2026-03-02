"use client";

import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { ScoreResponse, EvaluationItem, STATUS_CONFIG } from '../types';
import ScoreBar from './ScoreBar';

const SCORE_GUIDE = [
  { min: 85, label: '非常に高い適合度', color: '#16a34a' },
  { min: 70, label: '十分な適合度', color: '#2563eb' },
  { min: 50, label: '条件付きで検討可能', color: '#ca8a04' },
  { min: 0, label: 'ミスマッチの可能性あり', color: '#dc2626' },
];

function getScoreInterpretation(score: number) {
  return SCORE_GUIDE.find(g => score >= g.min) || SCORE_GUIDE[SCORE_GUIDE.length - 1];
}

interface ScoreCardProps {
  score: ScoreResponse;
}

function EvaluationList({ items, title }: { items: EvaluationItem[]; title: string }) {
  if (items.length === 0) return null;

  return (
    <div className="mt-4">
      <h4 className="text-sm font-semibold text-gray-700 mb-2">{title}</h4>
      <div className="space-y-2">
        {items.map((item, index) => {
          const config = STATUS_CONFIG[item.status];
          return (
            <div
              key={index}
              className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg"
            >
              <span className="text-lg">{config.icon}</span>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-gray-800 text-sm">
                  {item.requirement}
                </p>
                <p className="text-xs text-gray-500 mt-1">{item.reason}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function ScoreCard({ score }: ScoreCardProps) {
  const [showGuide, setShowGuide] = useState(false);

  const getScoreColor = (percentage: number) => {
    if (percentage >= 85) return '#16a34a';
    if (percentage >= 70) return '#2563eb';
    if (percentage >= 50) return '#ca8a04';
    return '#dc2626';
  };

  const interpretation = getScoreInterpretation(score.total);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-6">スコア詳細</h3>

      {/* 総合スコア */}
      <div className="text-center mb-8">
        <div className="inline-flex items-baseline gap-1">
          <span className="text-6xl font-bold" style={{ color: interpretation.color }}>
            {score.total}
          </span>
          <span className="text-2xl text-gray-400">/ 100</span>
        </div>

        {/* 解釈テキスト */}
        <p className="text-sm font-medium mt-2" style={{ color: interpretation.color }}>
          {interpretation.label}
        </p>

        <div className="mt-4 max-w-xs mx-auto">
          <ScoreBar score={score.total} maxScore={100} size="lg" />
        </div>

        {/* 凡例アコーディオン */}
        <div className="mt-4">
          <button
            onClick={() => setShowGuide(!showGuide)}
            className="inline-flex items-center gap-1 text-xs text-gray-500 hover:text-gray-700 transition-colors"
          >
            スコアの見方
            {showGuide ? (
              <ChevronUp className="w-3 h-3" />
            ) : (
              <ChevronDown className="w-3 h-3" />
            )}
          </button>
          {showGuide && (
            <div className="mt-2 inline-block text-left bg-gray-50 rounded-lg p-3">
              {SCORE_GUIDE.map((guide, index) => (
                <div key={index} className="flex items-center gap-2 text-xs text-gray-500">
                  <div
                    className="w-2 h-2 rounded-full flex-shrink-0"
                    style={{ backgroundColor: guide.color }}
                  />
                  <span className="w-10">
                    {guide.min === 0 ? '〜49' : `${guide.min}〜`}
                  </span>
                  <span>{guide.label}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* スコア内訳 */}
      <div className="space-y-6">
        {/* MUST要件 */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium text-gray-700">MUST要件</span>
            <span className="text-sm text-gray-500">
              {score.must.score} / {score.must.max}点
            </span>
          </div>
          <ScoreBar score={score.must.score} maxScore={score.must.max} />
          <EvaluationList items={score.must.details} title="評価詳細" />
        </div>

        {/* WANT要件 */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium text-gray-700">WANT要件</span>
            <span className="text-sm text-gray-500">
              {score.want.score} / {score.want.max}点
            </span>
          </div>
          <ScoreBar score={score.want.score} maxScore={score.want.max} />
          <EvaluationList items={score.want.details} title="評価詳細" />
        </div>

        {/* ポテンシャル */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium text-gray-700">ポテンシャル</span>
            <span className="text-sm text-gray-500">
              {score.potential.score} / {score.potential.max}点
            </span>
          </div>
          <ScoreBar score={score.potential.score} maxScore={score.potential.max} />
        </div>
      </div>
    </div>
  );
}
