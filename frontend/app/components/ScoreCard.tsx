"use client";

import { ScoreResponse, EvaluationItem, STATUS_CONFIG } from '../types';
import ScoreBar from './ScoreBar';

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
  const getScoreColor = (percentage: number) => {
    if (percentage >= 80) return 'text-green-600';
    if (percentage >= 50) return 'text-yellow-600';
    return 'text-red-600';
  };

  const totalPercentage = Math.round((score.total / 100) * 100);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-6">スコア詳細</h3>

      {/* 総合スコア */}
      <div className="text-center mb-8">
        <div className="inline-flex items-baseline gap-1">
          <span className={`text-6xl font-bold ${getScoreColor(totalPercentage)}`}>
            {score.total}
          </span>
          <span className="text-2xl text-gray-400">/ 100</span>
        </div>
        <div className="mt-4 max-w-xs mx-auto">
          <ScoreBar score={score.total} maxScore={100} size="lg" />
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
