"use client";

import { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';

const PROGRESS_STEPS = [
  { message: "求人票を分析しています...", duration: 0 },
  { message: "候補者の経歴を解析しています...", duration: 4000 },
  { message: "MUST/WANT要件を照合しています...", duration: 8000 },
  { message: "適合度スコアを算出しています...", duration: 13000 },
  { message: "面談質問を生成しています...", duration: 18000 },
  { message: "レポートを仕上げています...", duration: 25000 },
  { message: "もう少しで完了します...", duration: 35000 },
];

export default function LoadingState() {
  const [currentStep, setCurrentStep] = useState(0);

  useEffect(() => {
    const timers: ReturnType<typeof setTimeout>[] = [];

    PROGRESS_STEPS.forEach((step, index) => {
      if (index === 0) return; // 最初のステップは即時表示
      const timer = setTimeout(() => {
        setCurrentStep(index);
      }, step.duration);
      timers.push(timer);
    });

    return () => {
      timers.forEach((timer) => clearTimeout(timer));
    };
  }, []);

  const progressPercent = ((currentStep + 1) / PROGRESS_STEPS.length) * 100;

  return (
    <div className="flex flex-col items-center justify-center py-12 space-y-6">
      <div className="relative">
        <Loader2 className="w-16 h-16 text-blue-600 animate-spin" />
      </div>

      <div className="text-center space-y-2">
        <p className="text-lg text-gray-600">
          {PROGRESS_STEPS[currentStep].message}
        </p>
        <p className="text-sm text-gray-400">
          {currentStep + 1} / {PROGRESS_STEPS.length}
        </p>
      </div>

      <div className="w-full max-w-md px-4">
        <div className="w-full bg-gray-200 rounded-full h-1">
          <div
            className="bg-blue-500 h-1 rounded-full transition-all duration-1000"
            style={{ width: `${progressPercent}%` }}
          />
        </div>
      </div>
    </div>
  );
}
