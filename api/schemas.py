"""Pydanticモデル定義"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ========== 共通スキーマ ==========

class HealthResponse(BaseModel):
    """ヘルスチェックレスポンス"""
    status: str = "ok"


class ErrorResponse(BaseModel):
    """エラーレスポンス"""
    error: str
    detail: Optional[str] = None


# ========== 分析結果のスキーマ ==========

class RequirementItem(BaseModel):
    """要件項目"""
    id: int
    description: str


class CareerSummaryItem(BaseModel):
    """職歴サマリー項目"""
    period: str
    company: str
    position: str
    description: str


class ConcernItem(BaseModel):
    """懸念点項目"""
    type: str
    description: str


class EvaluationItem(BaseModel):
    """評価項目"""
    requirement_id: int
    requirement: str
    status: str  # clear / not_met / needs_confirmation
    reason: str


class CasualQuestionItem(BaseModel):
    """カジュアル面談用質問"""
    question: str
    intent: str


class FormalQuestionItem(BaseModel):
    """正式面接用質問"""
    question: str
    category: str  # skill_confirmation / concern_check / culture_fit
    check_point: str


class PriorityConcernItem(BaseModel):
    """優先懸念点項目"""
    priority: int
    concern: str
    verification_method: str


# ========== 分析結果の構造化スキーマ ==========

class JobDescription(BaseModel):
    """求人票情報"""
    company_name: str
    position: str
    must_requirements: list[RequirementItem] = []
    want_requirements: list[RequirementItem] = []
    ng_requirements: list[str] = []
    salary_range: Optional[str] = None
    work_location: Optional[str] = None
    position_features: list[str] = []


class Candidate(BaseModel):
    """候補者情報"""
    name: str
    age: Optional[int] = None
    current_company: Optional[str] = None
    current_position: Optional[str] = None
    current_salary: Optional[int] = None
    desired_salary: Optional[int] = None
    career_summary: list[CareerSummaryItem] = []
    skills: list[str] = []
    certifications: list[str] = []
    management_experience: Optional[str] = None
    concerns: list[ConcernItem] = []
    transfer_reason: Optional[str] = None


class Scoring(BaseModel):
    """スコアリング結果"""
    must_evaluation: list[EvaluationItem] = []
    want_evaluation: list[EvaluationItem] = []
    must_score: int = 0
    want_score: int = 0
    potential_score: int = 0
    total_score: int = 0
    score_summary: str = ""


class Questions(BaseModel):
    """面談質問"""
    casual_interview_questions: list[CasualQuestionItem] = []
    formal_interview_questions: list[FormalQuestionItem] = []


class InterviewerMemo(BaseModel):
    """面接官メモ"""
    priority_concerns: list[PriorityConcernItem] = []
    estimated_transfer_motivation: str = ""
    key_evaluation_points: list[str] = []
    recommendation_priority: str = ""  # A / B / C / D
    recommendation_reason: str = ""


# ========== APIレスポンススキーマ ==========

class ScoreDetail(BaseModel):
    """スコア詳細"""
    score: int
    max: int
    details: list[EvaluationItem] = []


class ScoreResponse(BaseModel):
    """スコアレスポンス"""
    total: int
    must: ScoreDetail
    want: ScoreDetail
    potential: ScoreDetail


class AnalysisResponse(BaseModel):
    """分析結果レスポンス（API出力形式）"""
    candidate_name: str
    job_title: str
    score: ScoreResponse
    recommendation: str  # A / B / C / D
    casual_questions: list[CasualQuestionItem] = []
    formal_questions: list[FormalQuestionItem] = []
    interviewer_notes: InterviewerMemo
    generated_at: datetime = Field(default_factory=datetime.now)
    job_description_text: Optional[str] = None  # パース済み求人票テキスト（保存用）
    resume_text: Optional[str] = None  # パース済み履歴書テキスト（原文表示用）

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class FullAnalysisResult(BaseModel):
    """完全な分析結果（内部処理用）"""
    job_description: JobDescription
    candidate: Candidate
    scoring: Scoring
    questions: Questions
    interviewer_memo: InterviewerMemo


# ========== 保存済み求人票のスキーマ ==========

class SavedJobCreate(BaseModel):
    """求人票保存リクエスト"""
    title: str
    company: Optional[str] = None
    content: str


class SavedJobResponse(BaseModel):
    """求人票保存レスポンス"""
    id: str
    title: str
    company: Optional[str] = None
    created_at: str


class SavedJobListItem(BaseModel):
    """求人票一覧の項目（contentなし）"""
    id: str
    title: str
    company: Optional[str] = None
    created_at: str


class SavedJobListResponse(BaseModel):
    """求人票一覧レスポンス"""
    jobs: list[SavedJobListItem]


class SavedJobDetail(BaseModel):
    """求人票詳細（content含む）"""
    id: str
    title: str
    company: Optional[str] = None
    content: str
    created_at: str
    updated_at: str


# ========== 分析履歴のスキーマ ==========

class HistorySaveRequest(BaseModel):
    """分析履歴保存リクエスト"""
    candidate_name: str
    job_title: str
    total_score: int
    recommendation_priority: str  # A / B / C / D
    result_json: dict  # AnalysisResponseのdict
    resume_text: Optional[str] = None
    job_id: Optional[str] = None


class HistorySaveResponse(BaseModel):
    """分析履歴保存レスポンス"""
    id: str


class HistoryListItem(BaseModel):
    """履歴一覧の項目（result_json除外）"""
    id: str
    candidate_name: str
    job_title: Optional[str] = None
    total_score: int
    recommendation_priority: str
    created_at: str


class HistoryListResponse(BaseModel):
    """履歴一覧レスポンス"""
    history: list[HistoryListItem]
    total: int


class HistoryDetailResponse(BaseModel):
    """履歴詳細レスポンス（result_json含む）"""
    id: str
    candidate_name: str
    job_title: Optional[str] = None
    total_score: int
    recommendation_priority: str
    result_json: dict
    resume_text: Optional[str] = None
    interview_comment: Optional[str] = None
    reevaluation_json: Optional[dict] = None
    reevaluated_at: Optional[str] = None
    created_at: str


# ========== カジュアル面談後の再評価スキーマ ==========

class InterviewCommentRequest(BaseModel):
    """面談コメント保存・再評価リクエスト"""
    comment: str


class ConcernUpdateItem(BaseModel):
    """書類時点の懸念点に対する面談での確認結果"""
    concern: str
    status: str  # resolved / worsened / unconfirmed
    note: str = ""


class ReevaluationResult(BaseModel):
    """面談コメントを踏まえた再評価結果"""
    updated_total_score: int
    updated_recommendation_priority: str  # A / B / C / D
    level_label: str  # 即戦力 / 早期戦力化が可能 / 育成前提で検討可 / 見送り推奨
    level_reason: str = ""
    score_change_reason: str = ""
    positive_findings: list[str] = []
    negative_findings: list[str] = []
    concern_updates: list[ConcernUpdateItem] = []
    summary: str = ""


class ReevaluateResponse(BaseModel):
    """再評価実行レスポンス"""
    id: str
    reevaluation: ReevaluationResult
    reevaluated_at: str
