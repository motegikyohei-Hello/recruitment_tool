"use client";

import { useState } from 'react';
import {
  MessageSquare,
  Save,
  Sparkles,
  Loader2,
  ArrowRight,
  ThumbsUp,
  ThumbsDown,
  ClipboardCheck,
} from 'lucide-react';
import {
  ReevaluationResult,
  RECOMMENDATION_CONFIG,
  CONCERN_STATUS_CONFIG,
} from '../types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// レベル判定ラベルの色設定
const LEVEL_CONFIG: Record<string, string> = {
  '即戦力': 'bg-green-600',
  '早期戦力化が可能': 'bg-blue-600',
  '育成前提で検討可': 'bg-yellow-600',
  '見送り推奨': 'bg-red-600',
};

interface InterviewFeedbackProps {
  historyId: string;
  documentScore: number;
  documentPriority: 'A' | 'B' | 'C' | 'D';
  initialComment?: string | null;
  initialReevaluation?: ReevaluationResult | null;
  initialReevaluatedAt?: string | null;
}

export default function InterviewFeedback({
  historyId,
  documentScore,
  documentPriority,
  initialComment,
  initialReevaluation,
  initialReevaluatedAt,
}: InterviewFeedbackProps) {
  const [comment, setComment] = useState(initialComment || '');
  const [isSavingComment, setIsSavingComment] = useState(false);
  const [commentSaved, setCommentSaved] = useState(false);
  const [isReevaluating, setIsReevaluating] = useState(false);
  const [reevaluation, setReevaluation] = useState<ReevaluationResult | null>(
    initialReevaluation || null
  );
  const [reevaluatedAt, setReevaluatedAt] = useState<string | null>(
    initialReevaluatedAt || null
  );
  const [error, setError] = useState<string | null>(null);

  // コメントのみ保存（再評価はしない）
  const handleSaveComment = async () => {
    if (!comment.trim()) return;
    setIsSavingComment(true);
    setError(null);
    setCommentSaved(false);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/history/${historyId}/interview-comment`,
        {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ comment: comment.trim() }),
        }
      );
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || 'コメントの保存に失敗しました');
      }
      setCommentSaved(true);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : 'コメントの保存に失敗しました');
    } finally {
      setIsSavingComment(false);
    }
  };

  // コメントを踏まえてAI再評価を実行
  const handleReevaluate = async () => {
    if (!comment.trim()) return;
    setIsReevaluating(true);
    setError(null);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/history/${historyId}/reevaluate`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ comment: comment.trim() }),
        }
      );
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || '再評価に失敗しました');
      }
      const data = await res.json();
      setReevaluation(data.reevaluation);
      setReevaluatedAt(data.reevaluated_at);
      setCommentSaved(true);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : '再評価に失敗しました');
    } finally {
      setIsReevaluating(false);
    }
  };

  const scoreDiff = reevaluation
    ? reevaluation.updated_total_score - documentScore
    : 0;
  const updatedConfig = reevaluation
    ? RECOMMENDATION_CONFIG[reevaluation.updated_recommendation_priority]
    : null;
  const documentConfig = RECOMMENDATION_CONFIG[documentPriority];

  const formatDateTime = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleString('ja-JP', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-6">
      {/* ヘッダー */}
      <div className="flex items-center gap-3">
        <div className="p-2 bg-indigo-50 rounded-lg">
          <MessageSquare className="w-5 h-5 text-indigo-600" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">カジュアル面談後の評価</h3>
          <p className="text-sm text-gray-500">
            面談で感じたことを記録すると、AIが書類評価と合わせて候補者のレベルを判定します
          </p>
        </div>
      </div>

      {/* エラー表示 */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm">
          {error}
        </div>
      )}

      {/* コメント入力 */}
      <div className="space-y-3">
        <label htmlFor="interviewComment" className="block text-sm font-medium text-gray-700">
          面談コメント
        </label>
        <textarea
          id="interviewComment"
          value={comment}
          onChange={(e) => {
            setComment(e.target.value);
            setCommentSaved(false);
          }}
          rows={5}
          placeholder={
            '例: コミュニケーションは非常にスムーズ。PM経験について具体的なエピソードを聞けた（20名規模・2年間）。' +
            'ただしクラウド関連の知見は経歴書の印象より浅そうで、資格は持っているが実務は限定的とのこと。'
          }
          className="w-full p-3 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent text-sm"
          disabled={isReevaluating}
        />
        <div className="flex items-center gap-3">
          <button
            onClick={handleSaveComment}
            disabled={!comment.trim() || isSavingComment || isReevaluating}
            className="px-4 py-2 bg-white border border-gray-300 text-gray-700 text-sm font-medium rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            {isSavingComment ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Save className="w-4 h-4" />
            )}
            コメントのみ保存
          </button>
          <button
            onClick={handleReevaluate}
            disabled={!comment.trim() || isReevaluating || isSavingComment}
            className="px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            {isReevaluating ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                再評価中...（30秒ほどかかります）
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                面談内容を反映して再評価
              </>
            )}
          </button>
          {commentSaved && !isReevaluating && (
            <span className="text-sm text-green-600">&#10003; 保存済み</span>
          )}
        </div>
      </div>

      {/* 再評価結果 */}
      {reevaluation && (
        <div className="space-y-5 pt-2 border-t border-gray-100">
          <div className="flex items-center justify-between pt-4">
            <h4 className="text-base font-semibold text-gray-800">面談後の評価結果</h4>
            {reevaluatedAt && (
              <span className="text-xs text-gray-400">
                再評価日時: {formatDateTime(reevaluatedAt)}
              </span>
            )}
          </div>

          {/* スコア比較（書類評価は上書きせず並べて表示） */}
          <div className="flex items-stretch gap-3">
            <div className="flex-1 bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-xs text-gray-500 mb-1">書類評価</p>
              <p className="text-2xl font-bold text-gray-700">{documentScore}点</p>
              <span
                className={`inline-flex mt-1 px-2 py-0.5 rounded text-xs font-semibold text-white ${documentConfig?.bgColor || 'bg-gray-500'}`}
              >
                {documentPriority}（{documentConfig?.label}）
              </span>
            </div>
            <div className="flex items-center">
              <ArrowRight className="w-6 h-6 text-gray-400" />
            </div>
            <div className="flex-1 bg-indigo-50 rounded-lg p-4 text-center border border-indigo-100">
              <p className="text-xs text-indigo-500 mb-1">面談後評価</p>
              <p className="text-2xl font-bold text-indigo-700">
                {reevaluation.updated_total_score}点
                {scoreDiff !== 0 && (
                  <span
                    className={`ml-2 text-sm font-semibold ${scoreDiff > 0 ? 'text-green-600' : 'text-red-600'}`}
                  >
                    {scoreDiff > 0 ? `+${scoreDiff}` : scoreDiff}
                  </span>
                )}
              </p>
              <span
                className={`inline-flex mt-1 px-2 py-0.5 rounded text-xs font-semibold text-white ${updatedConfig?.bgColor || 'bg-gray-500'}`}
              >
                {reevaluation.updated_recommendation_priority}（{updatedConfig?.label}）
              </span>
            </div>
          </div>

          {/* レベル判定 */}
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="flex items-center gap-3 mb-2">
              <span
                className={`px-3 py-1 rounded-full text-sm font-bold text-white ${LEVEL_CONFIG[reevaluation.level_label] || 'bg-gray-600'}`}
              >
                {reevaluation.level_label}
              </span>
              <span className="text-xs text-gray-500">候補者レベル判定</span>
            </div>
            <p className="text-sm text-gray-700">{reevaluation.level_reason}</p>
            {reevaluation.score_change_reason && (
              <p className="text-xs text-gray-500 mt-2">
                スコア変動の理由: {reevaluation.score_change_reason}
              </p>
            )}
          </div>

          {/* 総合判定 */}
          <div className="bg-indigo-50 border border-indigo-100 rounded-lg p-4">
            <p className="text-sm font-semibold text-indigo-800 mb-1">総合判定</p>
            <p className="text-sm text-indigo-900 leading-relaxed">{reevaluation.summary}</p>
          </div>

          {/* 面談で分かったこと */}
          {(reevaluation.positive_findings.length > 0 ||
            reevaluation.negative_findings.length > 0) && (
            <div className="grid md:grid-cols-2 gap-4">
              {reevaluation.positive_findings.length > 0 && (
                <div className="bg-green-50 border border-green-100 rounded-lg p-4">
                  <p className="text-sm font-semibold text-green-800 mb-2 flex items-center gap-1.5">
                    <ThumbsUp className="w-4 h-4" />
                    面談で分かったプラス材料
                  </p>
                  <ul className="space-y-1.5">
                    {reevaluation.positive_findings.map((finding, i) => (
                      <li key={i} className="text-sm text-green-900 flex gap-2">
                        <span className="flex-shrink-0">・</span>
                        {finding}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {reevaluation.negative_findings.length > 0 && (
                <div className="bg-red-50 border border-red-100 rounded-lg p-4">
                  <p className="text-sm font-semibold text-red-800 mb-2 flex items-center gap-1.5">
                    <ThumbsDown className="w-4 h-4" />
                    面談で分かったマイナス材料
                  </p>
                  <ul className="space-y-1.5">
                    {reevaluation.negative_findings.map((finding, i) => (
                      <li key={i} className="text-sm text-red-900 flex gap-2">
                        <span className="flex-shrink-0">・</span>
                        {finding}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {/* 懸念点の確認状況 */}
          {reevaluation.concern_updates.length > 0 && (
            <div>
              <p className="text-sm font-semibold text-gray-700 mb-2 flex items-center gap-1.5">
                <ClipboardCheck className="w-4 h-4" />
                書類時点の懸念点の確認状況
              </p>
              <div className="space-y-2">
                {reevaluation.concern_updates.map((update, i) => {
                  const statusConfig =
                    CONCERN_STATUS_CONFIG[update.status] || CONCERN_STATUS_CONFIG.unconfirmed;
                  return (
                    <div
                      key={i}
                      className={`border rounded-lg p-3 ${statusConfig.bgColor}`}
                    >
                      <div className="flex items-center gap-2 mb-1">
                        <span>{statusConfig.icon}</span>
                        <span className={`text-xs font-semibold ${statusConfig.color}`}>
                          {statusConfig.label}
                        </span>
                        <span className="text-sm font-medium text-gray-800">
                          {update.concern}
                        </span>
                      </div>
                      {update.note && (
                        <p className="text-sm text-gray-600 ml-6">{update.note}</p>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
