"use client";

interface ScoreBarProps {
  score: number;
  maxScore: number;
  showPercentage?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export default function ScoreBar({
  score,
  maxScore,
  showPercentage = true,
  size = 'md'
}: ScoreBarProps) {
  const percentage = maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;

  // スコアに応じた色を決定
  const getBarColor = () => {
    if (percentage >= 80) return 'bg-green-500';
    if (percentage >= 50) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const heightClass = {
    sm: 'h-2',
    md: 'h-3',
    lg: 'h-4',
  }[size];

  return (
    <div className="flex items-center gap-3 w-full">
      <div className={`flex-1 bg-gray-200 rounded-full ${heightClass} overflow-hidden`}>
        <div
          className={`${getBarColor()} ${heightClass} rounded-full transition-all duration-500 ease-out`}
          style={{ width: `${percentage}%` }}
        />
      </div>
      {showPercentage && (
        <span className="text-sm font-medium text-gray-600 min-w-[45px] text-right">
          {percentage}%
        </span>
      )}
    </div>
  );
}
