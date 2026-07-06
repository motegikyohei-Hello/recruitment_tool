"use client";

import { useState, useRef, useCallback, useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { Save, X } from 'lucide-react';
import { AnalysisResponse, HistoryDetailResponse, ReevaluationResult } from './types';
import UploadForm from './components/UploadForm';
import LoadingState from './components/LoadingState';
import AnalysisResult from './components/AnalysisResult';
import InterviewFeedback from './components/InterviewFeedback';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const TIMEOUT_MS = 300000; // 5分タイムアウト（2段階でClaude APIを呼び出すため）

// エラーメッセージの分類
type ErrorType = 'connection' | 'file' | 'analysis' | 'timeout' | 'unknown';

function classifyError(error: unknown, isTimeout: boolean): { type: ErrorType; message: string } {
  if (isTimeout) {
    return {
      type: 'timeout',
      message: '分析に時間がかかっています。再試行してください。'
    };
  }

  const errorMessage = error instanceof Error ? error.message : String(error);

  if (errorMessage.includes('Failed to fetch') || errorMessage.includes('NetworkError')) {
    return {
      type: 'connection',
      message: 'サーバーとの通信に失敗しました。しばらく待ってから再試行してください。'
    };
  }

  if (errorMessage.includes('APIキー')) {
    return {
      type: 'analysis',
      message: 'APIキーの設定に問題があります。管理者に確認してください。'
    };
  }

  if (errorMessage.includes('レート制限') || errorMessage.includes('混雑')) {
    return {
      type: 'timeout',
      message: 'サーバーが混雑しています。1分ほど待ってから再試行してください。'
    };
  }

  if (errorMessage.includes('接続')) {
    return {
      type: 'connection',
      message: 'AI分析サービスに接続できません。しばらく待ってから再試行してください。'
    };
  }

  if (errorMessage.includes('ファイル') || errorMessage.includes('PDF') || errorMessage.includes('読み込み')) {
    return {
      type: 'file',
      message: 'ファイルの読み取りに失敗しました。別の形式（テキスト入力）をお試しください。'
    };
  }

  if (errorMessage.includes('分析') || errorMessage.includes('500')) {
    return {
      type: 'analysis',
      message: '分析処理中にエラーが発生しました。再試行してください。'
    };
  }

  return {
    type: 'unknown',
    message: errorMessage || '予期せぬエラーが発生しました。'
  };
}

// 求人票保存モーダル
interface SaveJobModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (title: string, company: string) => void;
  isSaving: boolean;
  defaultTitle?: string;
}

function SaveJobModal({ isOpen, onClose, onSave, isSaving, defaultTitle }: SaveJobModalProps) {
  const [title, setTitle] = useState(defaultTitle || '');
  const [company, setCompany] = useState('');

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (title.trim()) {
      onSave(title.trim(), company.trim());
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl p-6 max-w-md w-full mx-4 shadow-xl">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-gray-800">求人票を保存</h3>
          <button
            type="button"
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="space-y-4">
            <div>
              <label htmlFor="jobTitle" className="block text-sm font-medium text-gray-700 mb-1">
                求人票タイトル <span className="text-red-500">*</span>
              </label>
              <input
                id="jobTitle"
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="例: シニアDXコンサルタント"
                className="w-full p-3 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label htmlFor="company" className="block text-sm font-medium text-gray-700 mb-1">
                会社名（任意）
              </label>
              <input
                id="company"
                type="text"
                value={company}
                onChange={(e) => setCompany(e.target.value)}
                placeholder="例: A社"
                className="w-full p-3 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
              disabled={isSaving}
            >
              キャンセル
            </button>
            <button
              type="submit"
              disabled={!title.trim() || isSaving}
              className="px-4 py-2 bg-blue-600 text-white hover:bg-blue-700 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {isSaving ? (
                <>保存中...</>
              ) : (
                <>
                  <Save className="w-4 h-4" />
                  保存
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function HomeContent() {
  const searchParams = useSearchParams();
  const historyId = searchParams.get('historyId');

  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<{ type: ErrorType; message: string } | null>(null);

  // PDF生成時に使用するデータを保持
  const lastSubmittedData = useRef<{ resume: File | string; jd: File | string } | null>(null);

  // 求人票保存モーダル
  const [showSaveModal, setShowSaveModal] = useState(false);
  const [isSavingJob, setIsSavingJob] = useState(false);
  const [jobSaved, setJobSaved] = useState(false);

  // 履歴書テキスト（原文表示用）
  const [resumeText, setResumeText] = useState<string>('');

  // 履歴表示フラグ
  const [isFromHistory, setIsFromHistory] = useState(false);

  // 面談コメント・再評価用: 表示中の分析結果に対応する履歴レコードID
  const [historyRecordId, setHistoryRecordId] = useState<string | null>(null);
  const [interviewInit, setInterviewInit] = useState<{
    comment: string | null;
    reevaluation: ReevaluationResult | null;
    reevaluatedAt: string | null;
  }>({ comment: null, reevaluation: null, reevaluatedAt: null });

  // historyId がある場合、マウント時に履歴データを取得して表示
  useEffect(() => {
    if (!historyId) return;

    const fetchHistory = async () => {
      try {
        setIsLoading(true);
        setError(null);
        const res = await fetch(`${API_BASE_URL}/api/history/${historyId}`);
        if (!res.ok) throw new Error('履歴の取得に失敗しました');
        const detail: HistoryDetailResponse = await res.json();

        // result_json は AnalysisResponse 形式で保存されている
        setResult(detail.result_json);
        setResumeText(detail.resume_text || '');
        setIsFromHistory(true);
        setHistoryRecordId(detail.id);
        setInterviewInit({
          comment: detail.interview_comment,
          reevaluation: detail.reevaluation_json,
          reevaluatedAt: detail.reevaluated_at,
        });
      } catch (err) {
        console.error(err);
        setError({ type: 'unknown', message: '履歴データの読み込みに失敗しました' });
      } finally {
        setIsLoading(false);
      }
    };
    fetchHistory();
  }, [historyId]);

  const handleSubmit = useCallback(async (resumeData: File | string, jdData: File | string) => {
    setIsLoading(true);
    setError(null);
    setJobSaved(false);
    setResumeText('');
    setHistoryRecordId(null);
    setInterviewInit({ comment: null, reevaluation: null, reevaluatedAt: null });
    lastSubmittedData.current = { resume: resumeData, jd: jdData };

    // 履歴書テキストを取得（原文表示用）
    let extractedResumeText = '';
    if (resumeData instanceof File) {
      // ファイルの場合はテキストとして読み込む（PDFは別途処理が必要）
      try {
        extractedResumeText = await resumeData.text();
      } catch {
        extractedResumeText = '';
      }
    } else {
      extractedResumeText = resumeData;
    }

    // タイムアウト用のAbortController
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), TIMEOUT_MS);

    try {
      const formData = new FormData();

      // 履歴書データの追加
      if (resumeData instanceof File) {
        formData.append('resume_file', resumeData);
      } else {
        formData.append('resume_text', resumeData);
      }

      // 求人票データの追加
      if (jdData instanceof File) {
        formData.append('jd_file', jdData);
      } else {
        formData.append('jd_text', jdData);
      }

      const response = await fetch(`${API_BASE_URL}/api/analyze`, {
        method: 'POST',
        body: formData,
        signal: controller.signal,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `分析に失敗しました（${response.status}）`);
      }

      const data: AnalysisResponse = await response.json();
      setResult(data);
      setResumeText(extractedResumeText);
      setIsFromHistory(false);

      // 分析結果を履歴に自動保存
      try {
        const saveRes = await fetch(`${API_BASE_URL}/api/history`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            candidate_name: data.candidate_name,
            job_title: data.job_title,
            total_score: data.score.total,
            recommendation_priority: data.recommendation,
            result_json: data,
            resume_text: data.resume_text || extractedResumeText || null,
          }),
        });
        // 保存された履歴IDを保持（面談コメント・再評価をこのレコードに紐付ける）
        if (saveRes.ok) {
          const saved = await saveRes.json();
          setHistoryRecordId(saved.id);
          setInterviewInit({ comment: null, reevaluation: null, reevaluatedAt: null });
        }
      } catch (saveErr) {
        console.error('履歴保存エラー:', saveErr);
        // 保存失敗しても分析自体は成功しているのでエラー表示しない
      }
    } catch (err) {
      console.error('Analysis error:', err);
      const isTimeout = err instanceof Error && err.name === 'AbortError';
      setError(classifyError(err, isTimeout));
    } finally {
      clearTimeout(timeoutId);
      setIsLoading(false);
    }
  }, []);

  // リトライ処理
  const handleRetry = useCallback(() => {
    if (lastSubmittedData.current) {
      handleSubmit(lastSubmittedData.current.resume, lastSubmittedData.current.jd);
    }
  }, [handleSubmit]);

  const handleReset = () => {
    setResult(null);
    setError(null);
    setJobSaved(false);
    setResumeText('');
    setIsFromHistory(false);
    setHistoryRecordId(null);
    setInterviewInit({ comment: null, reevaluation: null, reevaluatedAt: null });
    lastSubmittedData.current = null;
    // URLからhistoryIdパラメータを削除
    if (historyId) {
      window.history.replaceState({}, '', '/');
    }
  };

  const handleDownloadPdf = async () => {
    if (!result) {
      setError({ type: 'unknown', message: '分析データが見つかりません。再度分析を実行してください。' });
      return;
    }

    try {
      // 画面表示中の分析結果をそのままPDF化（再分析しない）
      const response = await fetch(`${API_BASE_URL}/api/analyze/pdf-from-result`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          result_json: result,
          resume_text: result.resume_text || resumeText || '',
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `PDF生成に失敗しました（${response.status}）`);
      }

      // Blobとしてダウンロード
      const blob = await response.blob();
      const contentDisposition = response.headers.get('content-disposition');
      let filename = '分析結果.pdf';

      if (contentDisposition) {
        // RFC 5987形式（filename*=UTF-8''...）に対応
        const rfc5987Match = contentDisposition.match(/filename\*=UTF-8''(.+?)(?:;|$)/i);
        if (rfc5987Match) {
          filename = decodeURIComponent(rfc5987Match[1]);
        } else {
          // 通常のfilename形式にもフォールバック
          const match = contentDisposition.match(/filename="?(.+?)"?$/);
          if (match) {
            filename = decodeURIComponent(match[1]);
          }
        }
      }

      // ダウンロードリンクを作成
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('PDF download error:', err);
      setError({
        type: 'unknown',
        message: err instanceof Error ? err.message : 'PDF生成中にエラーが発生しました'
      });
    }
  };

  // 求人票を保存
  // 注：既に文字化けして保存されたデータは手動で削除する必要があります
  const handleSaveJob = async (title: string, company: string) => {
    if (!lastSubmittedData.current) return;

    let content: string;

    // 優先順位：
    // 1. 分析結果のjob_description_text（バックエンドでパース済み）
    // 2. テキスト直接入力の場合はそのまま
    // 3. フォールバック: File.text()（.txtファイル用）
    if (result?.job_description_text) {
      // バックエンドでパース済みのテキストを使用（PDF/Word対応）
      content = result.job_description_text;
    } else {
      const jdData = lastSubmittedData.current.jd;
      if (jdData instanceof File) {
        // .txtファイルの場合のみFile.text()を使用
        content = await jdData.text();
      } else {
        // テキスト直接入力の場合
        content = jdData;
      }
    }

    setIsSavingJob(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/jobs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title,
          company: company || null,
          content,
        }),
      });

      if (response.ok) {
        setShowSaveModal(false);
        setJobSaved(true);
      } else {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '保存に失敗しました');
      }
    } catch (err) {
      console.error('Save job error:', err);
      setError({
        type: 'unknown',
        message: err instanceof Error ? err.message : '求人票の保存に失敗しました'
      });
    } finally {
      setIsSavingJob(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* エラー表示 */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
          <span className="text-xl flex-shrink-0">&#9888;</span>
          <div className="flex-1">
            <p className="font-medium text-red-800">エラーが発生しました</p>
            <p className="text-sm text-red-600 mt-1">{error.message}</p>
          </div>
          <div className="flex items-center gap-2 flex-shrink-0">
            {lastSubmittedData.current && (
              <button
                onClick={handleRetry}
                disabled={isLoading}
                className="px-3 py-1.5 bg-red-600 text-white text-sm font-medium rounded-md hover:bg-red-700 transition-colors disabled:opacity-50"
              >
                再試行する
              </button>
            )}
            <button
              onClick={() => setError(null)}
              className="text-red-400 hover:text-red-600 p-1"
            >
              &#10005;
            </button>
          </div>
        </div>
      )}

      {/* アップロードフォーム */}
      <section>
        <div className="text-center mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            採用候補者を分析
          </h2>
          <p className="text-gray-500">
            履歴書・職務経歴書と求人票をアップロードして、AIによる分析を開始しましょう
          </p>
        </div>
        <UploadForm onSubmit={handleSubmit} isLoading={isLoading} />
      </section>

      {/* ローディング状態 */}
      {isLoading && (
        <section className="bg-white rounded-xl shadow-sm border border-gray-100 p-8">
          <LoadingState />
        </section>
      )}

      {/* 分析結果 */}
      {result && !isLoading && (
        <section>
          <AnalysisResult
            result={result}
            onReset={handleReset}
            onDownloadPdf={handleDownloadPdf}
            resumeText={result.resume_text || resumeText}
          />

          {/* カジュアル面談後のコメント・再評価（履歴レコードに紐付く） */}
          {historyRecordId && (
            <div className="mt-6">
              <InterviewFeedback
                key={historyRecordId}
                historyId={historyRecordId}
                documentScore={result.score.total}
                documentPriority={result.recommendation}
                initialComment={interviewInit.comment}
                initialReevaluation={interviewInit.reevaluation}
                initialReevaluatedAt={interviewInit.reevaluatedAt}
              />
            </div>
          )}

          {/* 求人票保存ボタン */}
          <div className="mt-6 flex justify-center">
            {jobSaved ? (
              <div className="px-6 py-3 bg-green-50 border border-green-200 rounded-xl text-green-700 flex items-center gap-2">
                <span>&#10003;</span>
                求人票を保存しました
              </div>
            ) : (
              <button
                onClick={() => setShowSaveModal(true)}
                className="px-6 py-3 bg-white border border-gray-200 rounded-xl text-gray-700 hover:bg-gray-50 hover:border-gray-300 transition-colors flex items-center gap-2 shadow-sm"
              >
                <Save className="w-5 h-5" />
                この求人票を保存する
              </button>
            )}
          </div>
        </section>
      )}

      {/* 求人票保存モーダル */}
      <SaveJobModal
        isOpen={showSaveModal}
        onClose={() => setShowSaveModal(false)}
        onSave={handleSaveJob}
        isSaving={isSavingJob}
        defaultTitle={result?.job_title}
      />
    </div>
  );
}

// Suspense でラップしてエクスポート（useSearchParams を使うため）
export default function Home() {
  return (
    <Suspense fallback={<div className="flex justify-center p-8"><LoadingState /></div>}>
      <HomeContent />
    </Suspense>
  );
}
