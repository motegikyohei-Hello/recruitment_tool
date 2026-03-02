"use client";

import { useState } from 'react';
import { Download, RefreshCw, User, Briefcase, Loader2, ChevronDown, ChevronUp, FileText } from 'lucide-react';
import { AnalysisResponse } from '../types';
import ScoreCard from './ScoreCard';
import ScoreBar from './ScoreBar';
import RadarChart from './RadarChart';
import QuestionList from './QuestionList';
import InterviewerNotes from './InterviewerNotes';
import RecommendBadge from './RecommendBadge';

interface AnalysisResultProps {
  result: AnalysisResponse;
  onReset: () => void;
  onDownloadPdf: () => Promise<void>;
  resumeText?: string;
}

export default function AnalysisResult({
  result,
  onReset,
  onDownloadPdf,
  resumeText,
}: AnalysisResultProps) {
  const [isDownloading, setIsDownloading] = useState(false);
  const [isProfileExpanded, setIsProfileExpanded] = useState(false);

  const handleDownload = async () => {
    setIsDownloading(true);
    try {
      await onDownloadPdf();
    } finally {
      setIsDownloading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 50) return 'text-yellow-600';
    return 'text-red-600';
  };

  // 原文テキストの行数を制限（折りたたみ時）
  const MAX_COLLAPSED_LINES = 10;
  const getCollapsedText = (text: string) => {
    const lines = text.split('\n');
    if (lines.length <= MAX_COLLAPSED_LINES) {
      return { text, needsExpand: false };
    }
    return {
      text: lines.slice(0, MAX_COLLAPSED_LINES).join('\n'),
      needsExpand: true,
    };
  };

  const profileData = resumeText ? getCollapsedText(resumeText) : null;

  return (
    <div className="space-y-8 mt-8">
      {/* セクション1：サマリーカード */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* 適合度スコア */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 text-center">
          <h4 className="text-sm font-medium text-gray-500 mb-2">適合度スコア</h4>
          <div className="flex items-baseline justify-center gap-1 mb-3">
            <span className={`text-5xl font-bold ${getScoreColor(result.score.total)}`}>
              {result.score.total}
            </span>
            <span className="text-xl text-gray-400">点</span>
          </div>
          <ScoreBar score={result.score.total} maxScore={100} size="md" />
        </div>

        {/* 候補者・求人情報 + 推薦バッジ統合カード */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 md:col-span-2">
          <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
            {/* 候補者・求人情報 */}
            <div className="space-y-3 flex-1 min-w-0">
              <div className="flex items-start gap-3">
                <User className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" />
                <div className="min-w-0 flex-1">
                  <p className="text-xs text-gray-500">候補者</p>
                  <p className="font-semibold text-gray-800 break-words">{result.candidate_name}</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <Briefcase className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" />
                <div className="min-w-0 flex-1">
                  <p className="text-xs text-gray-500">対象求人</p>
                  <p className="font-semibold text-gray-800 break-words">{result.job_title}</p>
                </div>
              </div>
              <div className="text-xs text-gray-400 mt-2">
                生成日時: {new Date(result.generated_at).toLocaleString('ja-JP')}
              </div>
            </div>

            {/* 推薦バッジ */}
            <div className="flex-shrink-0 self-start sm:self-center">
              <div className="flex flex-col items-center">
                <p className="text-xs text-gray-500 mb-2">推薦優先度</p>
                <RecommendBadge recommendation={result.recommendation} size="lg" showDescription={true} />
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* セクション2 & 3：スコア詳細とレーダーチャート */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ScoreCard score={result.score} />
        <RadarChart score={result.score} recommendation={result.recommendation} />
      </div>

      {/* セクション4 & 5：面談質問 */}
      <QuestionList
        casualQuestions={result.casual_questions}
        formalQuestions={result.formal_questions}
      />

      {/* セクション6：面接官メモ */}
      <InterviewerNotes notes={result.interviewer_notes} />

      {/* セクション7：候補者プロフィール原文 */}
      {resumeText && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <div className="flex items-center gap-2 mb-4">
            <FileText className="w-5 h-5 text-gray-600" />
            <h3 className="text-lg font-semibold text-gray-800">参考. 候補者プロフィール原文</h3>
          </div>
          <div className="bg-gray-50 rounded-lg border border-gray-200 p-4">
            <div
              className={`text-sm text-gray-700 whitespace-pre-wrap break-words leading-relaxed ${
                !isProfileExpanded && profileData?.needsExpand ? 'line-clamp-[10]' : ''
              }`}
              style={{
                display: !isProfileExpanded && profileData?.needsExpand ? '-webkit-box' : 'block',
                WebkitLineClamp: !isProfileExpanded && profileData?.needsExpand ? MAX_COLLAPSED_LINES : 'unset',
                WebkitBoxOrient: 'vertical',
                overflow: !isProfileExpanded && profileData?.needsExpand ? 'hidden' : 'visible',
              }}
            >
              {resumeText}
            </div>
            {profileData?.needsExpand && (
              <button
                onClick={() => setIsProfileExpanded(!isProfileExpanded)}
                className="mt-3 flex items-center gap-1 text-sm text-blue-600 hover:text-blue-800 transition-colors"
              >
                {isProfileExpanded ? (
                  <>
                    <ChevronUp className="w-4 h-4" />
                    折りたたむ
                  </>
                ) : (
                  <>
                    <ChevronDown className="w-4 h-4" />
                    全文を表示
                  </>
                )}
              </button>
            )}
          </div>
        </div>
      )}

      {/* フッターアクション */}
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-6 border-t border-gray-200">
        <button
          onClick={handleDownload}
          disabled={isDownloading}
          className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isDownloading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              ダウンロード中...
            </>
          ) : (
            <>
              <Download className="w-5 h-5" />
              PDFダウンロード
            </>
          )}
        </button>
        <button
          onClick={onReset}
          className="flex items-center gap-2 px-6 py-3 bg-gray-100 text-gray-700 rounded-lg font-medium hover:bg-gray-200 transition-colors"
        >
          <RefreshCw className="w-5 h-5" />
          新しい分析を開始
        </button>
      </div>
    </div>
  );
}
