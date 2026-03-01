"use client";

import {
  Radar,
  RadarChart as RechartsRadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
} from 'recharts';
import { ScoreResponse, RECOMMENDATION_CONFIG } from '../types';

interface RadarChartProps {
  score: ScoreResponse;
  recommendation: 'A' | 'B' | 'C' | 'D';
}

export default function RadarChart({ score, recommendation }: RadarChartProps) {
  const config = RECOMMENDATION_CONFIG[recommendation];

  // 各軸のデータを計算
  const data = [
    {
      subject: 'MUST充足率',
      value: Math.round((score.must.score / score.must.max) * 100),
      fullMark: 100,
    },
    {
      subject: 'WANT充足率',
      value: Math.round((score.want.score / score.want.max) * 100),
      fullMark: 100,
    },
    {
      subject: 'ポテンシャル',
      value: Math.round((score.potential.score / score.potential.max) * 100),
      fullMark: 100,
    },
    {
      subject: '総合スコア',
      value: score.total,
      fullMark: 100,
    },
    {
      subject: '推薦度',
      value: recommendation === 'A' ? 100 : recommendation === 'B' ? 70 : recommendation === 'C' ? 40 : 10,
      fullMark: 100,
    },
  ];

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">総合評価チャート</h3>
      <div className="w-full h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <RechartsRadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
            <PolarGrid />
            <PolarAngleAxis
              dataKey="subject"
              tick={{ fill: '#4B5563', fontSize: 12 }}
            />
            <PolarRadiusAxis
              angle={90}
              domain={[0, 100]}
              tick={{ fill: '#9CA3AF', fontSize: 10 }}
              tickCount={5}
            />
            <Radar
              name="評価"
              dataKey="value"
              stroke={config.color}
              fill={config.color}
              fillOpacity={0.3}
              strokeWidth={2}
            />
          </RechartsRadarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
