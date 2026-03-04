"use client";

import { useState, useCallback, useRef, useEffect } from 'react';
import { Upload, FileText, X, Loader2, Trash2 } from 'lucide-react';
import { SavedJobListItem } from '../types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

type ResumeInputMode = 'file' | 'text';
type JdInputMode = 'text' | 'saved' | 'file';

interface UploadFormProps {
  onSubmit: (resumeData: File | string, jdData: File | string) => Promise<void>;
  isLoading: boolean;
}

interface ResumeDropZoneProps {
  label: string;
  file: File | null;
  text: string;
  mode: ResumeInputMode;
  onModeChange: (mode: ResumeInputMode) => void;
  onFileChange: (file: File | null) => void;
  onTextChange: (text: string) => void;
  placeholder: string;
}

function ResumeDropZone({
  label,
  file,
  text,
  mode,
  onModeChange,
  onFileChange,
  onTextChange,
  placeholder,
}: ResumeDropZoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const getFileIcon = (filename: string) => {
    const ext = filename.toLowerCase().split('.').pop();
    switch (ext) {
      case 'pdf':
        return '📄';
      case 'docx':
        return '📝';
      case 'txt':
        return '📃';
      default:
        return '📄';
    }
  };

  const isValidFile = (file: File) => {
    const validTypes = [
      'application/pdf',
      'text/plain',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    ];
    const validExtensions = ['.pdf', '.txt', '.docx'];
    const ext = '.' + file.name.toLowerCase().split('.').pop();
    return validTypes.includes(file.type) || validExtensions.includes(ext);
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && isValidFile(droppedFile)) {
      onFileChange(droppedFile);
      onModeChange('file');
    }
  }, [onFileChange, onModeChange]);

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      onFileChange(selectedFile);
    }
  };

  const handleRemoveFile = () => {
    onFileChange(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="flex flex-col h-full">
      <h3 className="text-lg font-semibold text-gray-800 mb-3">{label}</h3>

      <div className="flex border-b border-gray-200 mb-4">
        <button
          type="button"
          onClick={() => onModeChange('file')}
          className={`px-4 py-2 font-medium text-sm transition-colors ${
            mode === 'file'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          ファイルアップロード
        </button>
        <button
          type="button"
          onClick={() => onModeChange('text')}
          className={`px-4 py-2 font-medium text-sm transition-colors ${
            mode === 'text'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          テキスト入力
        </button>
      </div>

      {mode === 'file' ? (
        <div className="flex-1">
          {file ? (
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl flex items-center gap-3">
              <span className="text-3xl">{getFileIcon(file.name)}</span>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-gray-800 truncate">{file.name}</p>
                <p className="text-sm text-gray-500">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <button
                type="button"
                onClick={handleRemoveFile}
                className="p-1 text-gray-400 hover:text-red-500 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          ) : (
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`drop-zone flex-1 min-h-[200px] rounded-xl flex flex-col items-center justify-center p-6 cursor-pointer ${
                isDragging ? 'dragging' : ''
              }`}
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="w-12 h-12 text-gray-400 mb-4" />
              <p className="text-gray-600 text-center mb-2">
                ファイルをドラッグ＆ドロップ
              </p>
              <p className="text-gray-400 text-sm text-center">
                または クリックしてファイルを選択
              </p>
              <p className="text-gray-400 text-xs mt-2">
                対応形式: PDF / Word / テキスト
              </p>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain"
                onChange={handleFileInputChange}
                className="hidden"
              />
            </div>
          )}
        </div>
      ) : (
        <textarea
          value={text}
          onChange={(e) => onTextChange(e.target.value)}
          placeholder={placeholder}
          className="flex-1 min-h-[200px] w-full p-4 border border-gray-200 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      )}
    </div>
  );
}

interface JdInputProps {
  file: File | null;
  text: string;
  mode: JdInputMode;
  savedJobs: SavedJobListItem[];
  selectedJobId: string;
  isLoadingJobs: boolean;
  onModeChange: (mode: JdInputMode) => void;
  onFileChange: (file: File | null) => void;
  onTextChange: (text: string) => void;
  onSelectJob: (jobId: string) => void;
  onDeleteJob: (jobId: string) => void;
}

function JdInput({
  file,
  text,
  mode,
  savedJobs,
  selectedJobId,
  isLoadingJobs,
  onModeChange,
  onFileChange,
  onTextChange,
  onSelectJob,
  onDeleteJob,
}: JdInputProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [deleteConfirmId, setDeleteConfirmId] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const getFileIcon = (filename: string) => {
    const ext = filename.toLowerCase().split('.').pop();
    switch (ext) {
      case 'pdf':
        return '📄';
      case 'docx':
        return '📝';
      case 'txt':
        return '📃';
      default:
        return '📄';
    }
  };

  const isValidFile = (file: File) => {
    const validTypes = [
      'application/pdf',
      'text/plain',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    ];
    const validExtensions = ['.pdf', '.txt', '.docx'];
    const ext = '.' + file.name.toLowerCase().split('.').pop();
    return validTypes.includes(file.type) || validExtensions.includes(ext);
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && isValidFile(droppedFile)) {
      onFileChange(droppedFile);
      onModeChange('file');
    }
  }, [onFileChange, onModeChange]);

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      onFileChange(selectedFile);
    }
  };

  const handleRemoveFile = () => {
    onFileChange(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('ja-JP', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
  };

  const handleDeleteClick = (jobId: string) => {
    setDeleteConfirmId(jobId);
  };

  const handleDeleteConfirm = () => {
    if (deleteConfirmId) {
      onDeleteJob(deleteConfirmId);
      setDeleteConfirmId(null);
    }
  };

  const handleDeleteCancel = () => {
    setDeleteConfirmId(null);
  };

  return (
    <div className="flex flex-col h-full">
      <h3 className="text-lg font-semibold text-gray-800 mb-3">求人票</h3>

      <div className="flex border-b border-gray-200 mb-4">
        <button
          type="button"
          onClick={() => onModeChange('text')}
          className={`px-4 py-2 font-medium text-sm transition-colors ${
            mode === 'text'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          新規入力
        </button>
        <button
          type="button"
          onClick={() => onModeChange('saved')}
          className={`px-4 py-2 font-medium text-sm transition-colors ${
            mode === 'saved'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          保存済みから選択
        </button>
        <button
          type="button"
          onClick={() => onModeChange('file')}
          className={`px-4 py-2 font-medium text-sm transition-colors ${
            mode === 'file'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          ファイル
        </button>
      </div>

      {mode === 'text' && (
        <textarea
          value={text}
          onChange={(e) => onTextChange(e.target.value)}
          placeholder="求人要件をここに貼り付け..."
          className="flex-1 min-h-[200px] w-full p-4 border border-gray-200 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
      )}

      {mode === 'saved' && (
        <div className="flex-1">
          {isLoadingJobs ? (
            <div className="flex items-center justify-center h-[200px]">
              <Loader2 className="w-8 h-8 animate-spin text-blue-500" />
            </div>
          ) : savedJobs.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-[200px] text-gray-400">
              <FileText className="w-12 h-12 mb-2" />
              <p>保存済みの求人票がありません</p>
              <p className="text-sm mt-1">分析後に求人票を保存できます</p>
            </div>
          ) : (
            <div className="space-y-3">
              <div className="flex gap-2">
                <select
                  value={selectedJobId}
                  onChange={(e) => onSelectJob(e.target.value)}
                  className="flex-1 p-3 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="">求人票を選択してください</option>
                  {savedJobs.map((job) => (
                    <option key={job.id} value={job.id}>
                      {job.title}
                      {job.company ? `（${job.company}）` : ''} - {formatDate(job.created_at)}
                    </option>
                  ))}
                </select>
                {selectedJobId && (
                  <button
                    type="button"
                    onClick={() => handleDeleteClick(selectedJobId)}
                    className="p-3 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-xl transition-colors"
                    title="削除"
                  >
                    <Trash2 className="w-5 h-5" />
                  </button>
                )}
              </div>

              {selectedJobId && text && (
                <div className="p-4 bg-green-50 border border-green-200 rounded-xl">
                  <p className="text-sm text-green-700 font-medium mb-2">選択中の求人票</p>
                  <p className="text-sm text-gray-600 line-clamp-3">{text.substring(0, 200)}...</p>
                </div>
              )}
            </div>
          )}

          {/* 削除確認ダイアログ */}
          {deleteConfirmId && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
              <div className="bg-white rounded-xl p-6 max-w-md mx-4 shadow-xl">
                <h4 className="text-lg font-semibold text-gray-800 mb-2">削除の確認</h4>
                <p className="text-gray-600 mb-4">
                  この求人票を削除してもよろしいですか？この操作は取り消せません。
                </p>
                <div className="flex justify-end gap-3">
                  <button
                    type="button"
                    onClick={handleDeleteCancel}
                    className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    キャンセル
                  </button>
                  <button
                    type="button"
                    onClick={handleDeleteConfirm}
                    className="px-4 py-2 bg-red-600 text-white hover:bg-red-700 rounded-lg transition-colors"
                  >
                    削除
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {mode === 'file' && (
        <div className="flex-1">
          {file ? (
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl flex items-center gap-3">
              <span className="text-3xl">{getFileIcon(file.name)}</span>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-gray-800 truncate">{file.name}</p>
                <p className="text-sm text-gray-500">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <button
                type="button"
                onClick={handleRemoveFile}
                className="p-1 text-gray-400 hover:text-red-500 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          ) : (
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`drop-zone flex-1 min-h-[200px] rounded-xl flex flex-col items-center justify-center p-6 cursor-pointer ${
                isDragging ? 'dragging' : ''
              }`}
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="w-12 h-12 text-gray-400 mb-4" />
              <p className="text-gray-600 text-center mb-2">
                ファイルをドラッグ＆ドロップ
              </p>
              <p className="text-gray-400 text-sm text-center">
                または クリックしてファイルを選択
              </p>
              <p className="text-gray-400 text-xs mt-2">
                対応形式: PDF / Word / テキスト
              </p>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain"
                onChange={handleFileInputChange}
                className="hidden"
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function UploadForm({ onSubmit, isLoading }: UploadFormProps) {
  // 履歴書
  const [resumeMode, setResumeMode] = useState<ResumeInputMode>('file');
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [resumeText, setResumeText] = useState('');

  // 求人票
  const [jdMode, setJdMode] = useState<JdInputMode>('text');
  const [jdFile, setJdFile] = useState<File | null>(null);
  const [jdText, setJdText] = useState('');

  // 保存済み求人票
  const [savedJobs, setSavedJobs] = useState<SavedJobListItem[]>([]);
  const [selectedJobId, setSelectedJobId] = useState('');
  const [isLoadingJobs, setIsLoadingJobs] = useState(false);

  // 保存済み求人票一覧を取得
  const fetchSavedJobs = useCallback(async () => {
    setIsLoadingJobs(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/jobs`);
      if (response.ok) {
        const data = await response.json();
        setSavedJobs(data.jobs);
      }
    } catch (error) {
      console.error('Failed to fetch saved jobs:', error);
    } finally {
      setIsLoadingJobs(false);
    }
  }, []);

  // 保存済みタブに切り替えたときに一覧を取得
  useEffect(() => {
    if (jdMode === 'saved') {
      fetchSavedJobs();
    }
  }, [jdMode, fetchSavedJobs]);

  // 求人票を選択したときにcontentを取得
  const handleSelectJob = useCallback(async (jobId: string) => {
    setSelectedJobId(jobId);
    if (!jobId) {
      setJdText('');
      return;
    }

    // 最後に使った求人票IDを記憶
    try {
      localStorage.setItem('lastUsedJobId', jobId);
    } catch {
      // プライベートブラウジング等でlocalStorageが使えない場合は無視
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/jobs/${jobId}`);
      if (response.ok) {
        const data = await response.json();
        setJdText(data.content);
      }
    } catch (error) {
      console.error('Failed to fetch job detail:', error);
    }
  }, []);

  // 「保存済み」タブで求人票一覧が読み込まれたとき、最後に使った求人票を自動選択
  useEffect(() => {
    if (jdMode === 'saved' && savedJobs.length > 0 && !selectedJobId) {
      try {
        const lastUsedId = localStorage.getItem('lastUsedJobId');
        if (lastUsedId && savedJobs.some(job => job.id === lastUsedId)) {
          handleSelectJob(lastUsedId);
        }
      } catch {
        // プライベートブラウジング等でlocalStorageが使えない場合は無視
      }
    }
  }, [jdMode, savedJobs, selectedJobId, handleSelectJob]);

  // 求人票を削除
  const handleDeleteJob = useCallback(async (jobId: string) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/jobs/${jobId}`, {
        method: 'DELETE',
      });
      if (response.ok) {
        setSavedJobs((prev) => prev.filter((job) => job.id !== jobId));
        if (selectedJobId === jobId) {
          setSelectedJobId('');
          setJdText('');
        }
      }
    } catch (error) {
      console.error('Failed to delete job:', error);
    }
  }, [selectedJobId]);

  const hasResumeData = resumeMode === 'file' ? resumeFile !== null : resumeText.trim().length > 0;
  const hasJdData = jdMode === 'file' ? jdFile !== null : jdText.trim().length > 0;
  const canSubmit = hasResumeData && hasJdData && !isLoading;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!canSubmit) return;

    const resumeData = resumeMode === 'file' ? resumeFile! : resumeText;
    const jdData = jdMode === 'file' ? jdFile! : jdText;

    await onSubmit(resumeData, jdData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* 履歴書・職務経歴書 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <ResumeDropZone
            label="履歴書・職務経歴書"
            file={resumeFile}
            text={resumeText}
            mode={resumeMode}
            onModeChange={setResumeMode}
            onFileChange={setResumeFile}
            onTextChange={setResumeText}
            placeholder="職務経歴をここに貼り付け..."
          />
        </div>

        {/* 求人票 */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <JdInput
            file={jdFile}
            text={jdText}
            mode={jdMode}
            savedJobs={savedJobs}
            selectedJobId={selectedJobId}
            isLoadingJobs={isLoadingJobs}
            onModeChange={setJdMode}
            onFileChange={setJdFile}
            onTextChange={setJdText}
            onSelectJob={handleSelectJob}
            onDeleteJob={handleDeleteJob}
          />
        </div>
      </div>

      {/* 送信ボタン */}
      <div className="flex justify-center">
        <button
          type="submit"
          disabled={!canSubmit}
          className={`px-8 py-4 rounded-xl font-bold text-lg transition-all duration-200 flex items-center gap-3 ${
            canSubmit
              ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-lg hover:shadow-xl'
              : 'bg-gray-200 text-gray-400 cursor-not-allowed'
          }`}
        >
          {isLoading ? (
            <>
              <Loader2 className="w-6 h-6 animate-spin" />
              分析中...
            </>
          ) : (
            <>
              <FileText className="w-6 h-6" />
              分析開始
            </>
          )}
        </button>
      </div>

      {!hasResumeData && !hasJdData && (
        <p className="text-center text-gray-400 text-sm">
          両方のデータを入力すると分析を開始できます
        </p>
      )}
    </form>
  );
}
