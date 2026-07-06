// API レスポンスの型定義（バックエンドのPydanticモデルと一致）

export interface EvaluationItem {
  requirement_id: number;
  requirement: string;
  status: 'clear' | 'not_met' | 'needs_confirmation';
  reason: string;
}

export interface CasualQuestionItem {
  question: string;
  intent: string;
}

export interface FormalQuestionItem {
  question: string;
  category: 'skill_confirmation' | 'concern_check' | 'culture_fit';
  check_point: string;
}

export interface PriorityConcernItem {
  priority: number;
  concern: string;
  verification_method: string;
}

export interface ScoreDetail {
  score: number;
  max: number;
  details: EvaluationItem[];
}

export interface ScoreResponse {
  total: number;
  must: ScoreDetail;
  want: ScoreDetail;
  potential: ScoreDetail;
}

export interface InterviewerNotes {
  priority_concerns: PriorityConcernItem[];
  estimated_transfer_motivation: string;
  key_evaluation_points: string[];
  recommendation_priority: 'A' | 'B' | 'C' | 'D';
  recommendation_reason: string;
}

export interface AnalysisResponse {
  candidate_name: string;
  job_title: string;
  score: ScoreResponse;
  recommendation: 'A' | 'B' | 'C' | 'D';
  casual_questions: CasualQuestionItem[];
  formal_questions: FormalQuestionItem[];
  interviewer_notes: InterviewerNotes;
  generated_at: string;
  job_description_text?: string;  // パース済み求人票テキスト（保存用）
  resume_text?: string;  // パース済み履歴書テキスト（原文表示用）
}

// 推薦優先度の設定
export const RECOMMENDATION_CONFIG = {
  A: {
    label: '即面談推奨',
    color: '#22c55e',
    bgColor: 'bg-green-500',
    textColor: 'text-green-500',
    borderColor: 'border-green-500',
  },
  B: {
    label: '条件次第',
    color: '#eab308',
    bgColor: 'bg-yellow-500',
    textColor: 'text-yellow-500',
    borderColor: 'border-yellow-500',
  },
  C: {
    label: '保留',
    color: '#f97316',
    bgColor: 'bg-orange-500',
    textColor: 'text-orange-500',
    borderColor: 'border-orange-500',
  },
  D: {
    label: '不推薦',
    color: '#ef4444',
    bgColor: 'bg-red-500',
    textColor: 'text-red-500',
    borderColor: 'border-red-500',
  },
} as const;

// ステータスの設定
export const STATUS_CONFIG = {
  clear: {
    label: 'クリア',
    icon: '✅',
    color: 'text-green-600',
  },
  not_met: {
    label: '未充足',
    icon: '❌',
    color: 'text-red-600',
  },
  needs_confirmation: {
    label: '要確認',
    icon: '△',
    color: 'text-yellow-600',
  },
} as const;

// カテゴリの設定
export const CATEGORY_CONFIG = {
  skill_confirmation: {
    label: 'スキル確認',
    color: 'bg-blue-100 text-blue-800',
  },
  concern_check: {
    label: '懸念点確認',
    color: 'bg-orange-100 text-orange-800',
  },
  culture_fit: {
    label: 'カルチャーフィット',
    color: 'bg-purple-100 text-purple-800',
  },
} as const;

// ========== 保存済み求人票の型定義 ==========

export interface SavedJobListItem {
  id: string;
  title: string;
  company: string | null;
  created_at: string;
}

export interface SavedJobDetail {
  id: string;
  title: string;
  company: string | null;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface SavedJobsResponse {
  jobs: SavedJobListItem[];
}

// ========== 分析履歴の型定義 ==========

export interface HistoryListItem {
  id: string;
  candidate_name: string;
  job_title: string | null;
  total_score: number;
  recommendation_priority: 'A' | 'B' | 'C' | 'D';
  created_at: string;
}

export interface HistoryListResponse {
  history: HistoryListItem[];
  total: number;
}

export interface HistoryDetailResponse {
  id: string;
  candidate_name: string;
  job_title: string | null;
  total_score: number;
  recommendation_priority: string;
  result_json: AnalysisResponse;  // 保存済みの分析結果
  resume_text: string | null;
  interview_comment: string | null;
  reevaluation_json: ReevaluationResult | null;
  reevaluated_at: string | null;
  created_at: string;
}

// ========== カジュアル面談後の再評価 ==========

export interface ConcernUpdateItem {
  concern: string;
  status: 'resolved' | 'worsened' | 'unconfirmed';
  note: string;
}

export interface ReevaluationResult {
  updated_total_score: number;
  updated_recommendation_priority: 'A' | 'B' | 'C' | 'D';
  level_label: string;  // 即戦力 / 早期戦力化が可能 / 育成前提で検討可 / 見送り推奨
  level_reason: string;
  score_change_reason: string;
  positive_findings: string[];
  negative_findings: string[];
  concern_updates: ConcernUpdateItem[];
  summary: string;
}

// 懸念点の確認結果の設定
export const CONCERN_STATUS_CONFIG = {
  resolved: {
    label: '解消',
    icon: '✅',
    color: 'text-green-700',
    bgColor: 'bg-green-50 border-green-200',
  },
  worsened: {
    label: '悪化・裏付け',
    icon: '⚠️',
    color: 'text-red-700',
    bgColor: 'bg-red-50 border-red-200',
  },
  unconfirmed: {
    label: '未確認',
    icon: '△',
    color: 'text-yellow-700',
    bgColor: 'bg-yellow-50 border-yellow-200',
  },
} as const;
