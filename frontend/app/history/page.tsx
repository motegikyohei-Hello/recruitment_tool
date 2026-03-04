"use client";

import { useState, useEffect, useCallback } from 'react';
import { Search, Trash2, FileText, Download, Eye, Loader2, ChevronLeft, ChevronRight } from 'lucide-react';
import { HistoryListItem, HistoryListResponse, RECOMMENDATION_CONFIG } from '../types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const ITEMS_PER_PAGE = 20;

export default function HistoryPage() {
  const [histories, setHistories] = useState<HistoryListItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 履歴一覧を取得
  const fetchHistories = useCallback(async (currentPage: number) => {
    setIsLoading(true);
    setError(null);
    try {
      const offset = (currentPage - 1) * ITEMS_PER_PAGE;
      const res = await fetch(
        `${API_BASE_URL}/api/history?limit=${ITEMS_PER_PAGE}&offset=${offset}`
      );
      if (!res.ok) throw new Error('履歴の取得に失敗しました');
      const data: HistoryListResponse = await res.json();
      setHistories(data.history);
      setTotal(data.total);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : '履歴の取得に失敗しました');
    } finally {
      setIsLoading(false);
    }
  }, []);

  // 検索
  const handleSearch = useCallback(async () => {
    if (!searchQuery.trim()) {
      fetchHistories(1);
      setPage(1);
      return;
    }

    setIsSearching(true);
    setError(null);
    try {
      const res = await fetch(
        `${API_BASE_URL}/api/history/search?q=${encodeURIComponent(searchQuery.trim())}`
      );
      if (!res.ok) throw new Error('検索に失敗しました');
      const data: HistoryListResponse = await res.json();
      setHistories(data.history);
      setTotal(data.total);
      setPage(1);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : '検索に失敗しました');
    } finally {
      setIsSearching(false);
    }
  }, [searchQuery, fetchHistories]);

  // 初期ロード
  useEffect(() => {
    fetchHistories(1);
  }, [fetchHistories]);

  // ページ変更
  const handlePageChange = (newPage: number) => {
    setPage(newPage);
    if (!searchQuery.trim()) {
      fetchHistories(newPage);
    }
  };

  // 削除
  const handleDelete = async (id: string, candidateName: string) => {
    if (!window.confirm(`${candidateName} の分析結果を削除しますか？\nこの操作は取り消せません。`)) {
      return;
    }

    try {
      const res = await fetch(`${API_BASE_URL}/api/history/${id}`, {
        method: 'DELETE',
      });
      if (!res.ok) throw new Error('削除に失敗しました');

      // リスト再取得
      if (searchQuery.trim()) {
        handleSearch();
      } else {
        fetchHistories(page);
      }
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : '削除に失敗しました');
    }
  };

  // PDFダウンロード
  const handleDownloadPdf = async (id: string) => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/history/${id}/pdf`);
      if (!res.ok) throw new Error('PDF生成に失敗しました');

      const blob = await res.blob();
      const contentDisposition = res.headers.get('content-disposition');
      let filename = '分析結果.pdf';

      if (contentDisposition) {
        const rfc5987Match = contentDisposition.match(/filename\*=UTF-8''(.+?)(?:;|$)/i);
        if (rfc5987Match) {
          filename = decodeURIComponent(rfc5987Match[1]);
        }
      }

      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
      setError(err instanceof Error ? err.message : 'PDFのダウンロードに失敗しました');
    }
  };

  // CSVエクスポート
  const handleExportCsv = async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/api/history/export/csv`);
      if (!res.ok) throw new Error('エクスポートに失敗しました');

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = '分析履歴.csv';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error(err);
      setError('CSVエクスポートに失敗しました');
    }
  };

  // スコアバッジの色
  const getScoreBadgeClass = (score: number) => {
    if (score >= 80) return 'bg-green-100 text-green-800';
    if (score >= 50) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  // 日付フォーマット
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('ja-JP', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
  };

  const totalPages = Math.ceil(total / ITEMS_PER_PAGE);

  return (
    <div className="space-y-6">
      {/* ヘッダー */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">分析履歴</h2>
          <p className="text-gray-500 text-sm mt-1">過去の分析結果一覧</p>
        </div>
      </div>

      {/* 検索バー */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4">
        <div className="flex gap-3">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="候補者名で検索..."
              className="w-full pl-10 pr-4 py-2.5 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <button
            onClick={handleSearch}
            disabled={isSearching}
            className="px-5 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 flex items-center gap-2"
          >
            {isSearching ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
            検索
          </button>
          {searchQuery && (
            <button
              onClick={() => {
                setSearchQuery('');
                fetchHistories(1);
                setPage(1);
              }}
              className="px-4 py-2.5 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              クリア
            </button>
          )}
          <button
            onClick={handleExportCsv}
            className="px-5 py-2.5 bg-green-500 text-white font-medium rounded-lg hover:bg-green-600 transition-colors flex items-center gap-2"
          >
            <Download className="w-4 h-4" />
            CSV
          </button>
        </div>
        <p className="text-sm text-gray-500 mt-2">{total}件の履歴</p>
      </div>

      {/* エラー表示 */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
          {error}
        </div>
      )}

      {/* ローディング */}
      {isLoading ? (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-12 flex justify-center">
          <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
        </div>
      ) : histories.length === 0 ? (
        /* 空状態 */
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-12 text-center">
          <FileText className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <p className="text-gray-500">
            {searchQuery ? `「${searchQuery}」に一致する履歴はありません。` : 'まだ分析履歴がありません。'}
          </p>
          <a
            href="/"
            className="inline-block mt-4 px-6 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors"
          >
            分析を開始する
          </a>
        </div>
      ) : (
        /* テーブル */
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    候補者名
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    求人ポジション
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    スコア
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    推薦
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    分析日
                  </th>
                  <th className="px-6 py-3 text-right text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    操作
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {histories.map((h) => {
                  const config = RECOMMENDATION_CONFIG[h.recommendation_priority];
                  return (
                    <tr key={h.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="font-medium text-gray-800">{h.candidate_name}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-gray-500 max-w-[200px] truncate block">
                          {h.job_title || '-'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2.5 py-1 rounded-full text-xs font-semibold ${getScoreBadgeClass(h.total_score)}`}>
                          {h.total_score}点
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span
                          className={`inline-flex px-2.5 py-1 rounded text-xs font-semibold text-white ${config?.bgColor || 'bg-gray-500'}`}
                        >
                          {h.recommendation_priority}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-gray-500 text-sm">
                        {formatDate(h.created_at)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right">
                        <div className="flex items-center justify-end gap-2">
                          <a
                            href={`/?historyId=${h.id}`}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-blue-600 text-white text-xs font-medium rounded hover:bg-blue-700 transition-colors"
                          >
                            <Eye className="w-3.5 h-3.5" />
                            詳細
                          </a>
                          <button
                            onClick={() => handleDownloadPdf(h.id)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-gray-600 text-white text-xs font-medium rounded hover:bg-gray-700 transition-colors"
                          >
                            <Download className="w-3.5 h-3.5" />
                            PDF
                          </button>
                          <button
                            onClick={() => handleDelete(h.id, h.candidate_name)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-red-600 text-white text-xs font-medium rounded hover:bg-red-700 transition-colors"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                            削除
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {/* ページネーション */}
          {totalPages > 1 && !searchQuery && (
            <div className="flex items-center justify-center gap-4 py-4 border-t border-gray-100">
              <button
                onClick={() => handlePageChange(page - 1)}
                disabled={page <= 1}
                className="inline-flex items-center gap-1 px-3 py-1.5 text-gray-600 hover:bg-gray-100 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
                前へ
              </button>
              <span className="text-sm text-gray-500">
                {page} / {totalPages} ページ
              </span>
              <button
                onClick={() => handlePageChange(page + 1)}
                disabled={page >= totalPages}
                className="inline-flex items-center gap-1 px-3 py-1.5 text-gray-600 hover:bg-gray-100 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                次へ
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
