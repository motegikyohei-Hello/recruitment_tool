"use client";

import { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';

const PROGRESS_STEPS = [
  { icon: '📄', text: '書類を読み取り中...' },
  { icon: '🔍', text: '要件を照合中...' },
  { icon: '📊', text: 'スコアを算出中...' },
  { icon: '✍️', text: 'レポートを生成中...' },
];

export default function LoadingState() {
  const [currentStep, setCurrentStep] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStep((prev) => {
        if (prev < PROGRESS_STEPS.length - 1) {
          return prev + 1;
        }
        return prev;
      });
    }, 5000); // 5秒ごとに次のステップへ

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col items-center justify-center py-12 space-y-6">
      <div className="relative">
        <Loader2 className="w-16 h-16 text-blue-600 animate-spin" />
      </div>

      <div className="text-center space-y-2">
        <p className="text-lg font-medium text-gray-800">
          AIが分析中です...
        </p>
        <p className="text-sm text-gray-500">
          （15〜30秒ほどかかります）
        </p>
      </div>

      <div className="w-full max-w-md space-y-3 px-4">
        {PROGRESS_STEPS.map((step, index) => (
          <div
            key={index}
            className={`flex items-center gap-3 p-3 rounded-lg transition-all duration-300 ${
              index < currentStep
                ? 'bg-green-50 text-green-700'
                : index === currentStep
                ? 'bg-blue-50 text-blue-700 animate-pulse-progress'
                : 'bg-gray-50 text-gray-400'
            }`}
          >
            <span className="text-xl">{step.icon}</span>
            <span className="font-medium">{step.text}</span>
            {index < currentStep && (
              <span className="ml-auto text-green-500">✓</span>
            )}
            {index === currentStep && (
              <Loader2 className="ml-auto w-4 h-4 animate-spin" />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
