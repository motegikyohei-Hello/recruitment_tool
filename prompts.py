"""Claude APIに渡すプロンプト集"""

# Step1: 求人票の構造化
STEP1_JOB_DESCRIPTION_PROMPT = """
あなたは採用コンサルタントです。以下の求人票テキストを分析し、構造化された情報をJSON形式で出力してください。

## 求人票テキスト
{jd_text}

## 出力形式（JSON）
以下の形式で出力してください。必ず有効なJSONのみを出力し、他のテキストは含めないでください。

{{
    "company_name": "会社名",
    "position": "ポジション名",
    "must_requirements": [
        {{"id": 1, "description": "必須要件1"}},
        {{"id": 2, "description": "必須要件2"}}
    ],
    "want_requirements": [
        {{"id": 1, "description": "歓迎要件1"}},
        {{"id": 2, "description": "歓迎要件2"}}
    ],
    "ng_requirements": [
        "NG要件1（あれば）"
    ],
    "salary_range": "年収レンジ",
    "work_location": "勤務地",
    "position_features": [
        "ポジションの特徴・訴求ポイント1",
        "ポジションの特徴・訴求ポイント2"
    ]
}}

必須要件がない場合は空配列、NG要件がない場合も空配列としてください。
"""

# Step2: 候補者経歴の構造化
STEP2_CANDIDATE_PROMPT = """
あなたは採用コンサルタントです。以下の履歴書・職務経歴書テキストを分析し、構造化された情報をJSON形式で出力してください。

## 履歴書・職務経歴書テキスト
{resume_text}

## 出力形式（JSON）
以下の形式で出力してください。必ず有効なJSONのみを出力し、他のテキストは含めないでください。

{{
    "name": "氏名",
    "age": "年齢（数字のみ、不明の場合はnull）",
    "current_company": "現職の会社名",
    "current_position": "現職のポジション",
    "current_salary": "現在年収（万円単位の数字、不明の場合はnull）",
    "desired_salary": "希望年収（万円単位の数字、不明の場合はnull）",
    "career_summary": [
        {{
            "period": "期間",
            "company": "会社名",
            "position": "ポジション",
            "description": "業務内容の要約"
        }}
    ],
    "skills": ["スキル1", "スキル2"],
    "certifications": ["資格1", "資格2"],
    "management_experience": "マネジメント経験の詳細（なければnull）",
    "concerns": [
        {{
            "type": "懸念点の種類（short_tenure/career_gap/salary_gap/experience_lack/other）",
            "description": "懸念点の具体的な説明"
        }}
    ],
    "transfer_reason": "転職理由（推定含む）"
}}

## 懸念点の自動検出基準
- short_tenure: 1社あたり2年未満の在籍が複数ある場合
- career_gap: 職歴に空白期間がある場合
- salary_gap: 希望年収と現在年収の乖離が大きい場合（20%以上のアップ希望）
- experience_lack: 職務経歴から見て明らかに経験が不足している分野がある場合
- other: その他の懸念点
"""

# Step3: 適合度スコアリング
STEP3_SCORING_PROMPT = """
あなたは採用コンサルタントです。求人要件と候補者情報を照合し、適合度を評価してください。

## 求人要件（構造化済み）
{jd_structured}

## 候補者情報（構造化済み）
{candidate_structured}

## 評価基準
- MUST要件の充足率 × 60点
- WANT要件の充足率 × 30点
- ポテンシャル・伸びしろ評価 × 10点
- 合計100点満点

## 出力形式（JSON）
以下の形式で出力してください。必ず有効なJSONのみを出力し、他のテキストは含めないでください。

{{
    "must_evaluation": [
        {{
            "requirement_id": 1,
            "requirement": "要件の内容",
            "status": "clear/not_met/needs_confirmation",
            "reason": "判定理由"
        }}
    ],
    "want_evaluation": [
        {{
            "requirement_id": 1,
            "requirement": "要件の内容",
            "status": "clear/not_met/needs_confirmation",
            "reason": "判定理由"
        }}
    ],
    "must_score": 60以下の数値,
    "want_score": 30以下の数値,
    "potential_score": 10以下の数値,
    "total_score": 100以下の合計値,
    "score_summary": "スコアの総評（2-3文）"
}}

## statusの定義
- clear: 要件をクリアしている（✅）
- not_met: 要件を満たしていない（❌）
- needs_confirmation: 面接で確認が必要（△）
"""

# Step4: 面談質問の生成
STEP4_QUESTIONS_PROMPT = """
あなたは採用コンサルタントです。候補者の経歴と求人要件に基づいて、面談用の質問を生成してください。

## 求人要件（構造化済み）
{jd_structured}

## 候補者情報（構造化済み）
{candidate_structured}

## 適合度評価結果
{scoring_result}

## 質問生成の注意点
- 候補者の経歴と求人要件に具体的に紐づいた質問を生成すること
- 汎用的な質問（「強みを教えてください」等）は生成しないこと
- 候補者の懸念点は必ず質問に含めること

## 出力形式（JSON）
以下の形式で出力してください。必ず有効なJSONのみを出力し、他のテキストは含めないでください。

{{
    "casual_interview_questions": [
        {{
            "question": "質問文",
            "intent": "質問の意図（1行）"
        }}
    ],
    "formal_interview_questions": [
        {{
            "question": "質問文",
            "category": "skill_confirmation/concern_check/culture_fit",
            "check_point": "確認ポイント（1行）"
        }}
    ]
}}

## カジュアル面談用質問（3〜5問）
- 警戒を解くトーンで
- 転職動機・志向性を探る内容

## 正式面接用質問（5〜8問）
- skill_confirmation: スキル確認（職務経歴の具体的な深掘り）
- concern_check: 懸念点の確認（候補者の懸念点を必ず質問に含める）
- culture_fit: カルチャーフィット確認
"""

# Step5: 面接官メモの生成
STEP5_MEMO_PROMPT = """
あなたは採用コンサルタントです。これまでの分析結果を踏まえ、面接官向けのメモを作成してください。

## 求人要件（構造化済み）
{jd_structured}

## 候補者情報（構造化済み）
{candidate_structured}

## 適合度評価結果
{scoring_result}

## 出力形式（JSON）
以下の形式で出力してください。必ず有効なJSONのみを出力し、他のテキストは含めないでください。

{{
    "priority_concerns": [
        {{
            "priority": 1,
            "concern": "懸念点",
            "verification_method": "確認方法"
        }}
    ],
    "estimated_transfer_motivation": "候補者の推定転職動機（2-3文）",
    "key_evaluation_points": [
        "面接で重点的に見るべきポイント1",
        "面接で重点的に見るべきポイント2"
    ],
    "recommendation_priority": "A/B/C",
    "recommendation_reason": "推薦優先度の理由（1-2文）"
}}

## 推薦優先度の定義
- A: 即面談推奨（要件をほぼ満たし、懸念点が少ない）
- B: 条件次第（一部要件を満たすが、確認事項あり）
- C: 保留（要件充足度が低い、または懸念点が多い）
"""

# 全体分析プロンプト（1回のAPI呼び出しで全て実行）
FULL_ANALYSIS_PROMPT = """
あなたは採用コンサルタントです。求人票と候補者の履歴書・職務経歴書を分析し、採用面談の準備資料を作成してください。

## 求人票
{jd_text}

## 履歴書・職務経歴書
{resume_text}

## 分析手順
以下の5つのステップで分析を行い、結果をJSON形式で出力してください。

### Step1: 求人票の構造化
求人票から以下を抽出：
- 会社名、ポジション名
- MUST要件（必須スキル・経験）
- WANT要件（歓迎スキル・経験）
- NG要件（あれば）
- 年収レンジ、勤務地
- ポジションの特徴・訴求ポイント

### Step2: 候補者経歴の構造化
履歴書・職務経歴書から以下を抽出：
- 基本情報（氏名、年齢、現職、年収）
- 職歴サマリー（直近から順に）
- 保有スキル・資格
- マネジメント経験
- 懸念点の自動検出
  - short_tenure: 短期転職（1社2年未満が複数）
  - career_gap: 職歴ギャップ
  - salary_gap: 希望年収乖離（20%以上アップ希望）
  - experience_lack: 経験不足
  - negative_motivation: ネガティブな転職動機
  - age_concern: 年齢的な懸念

### Step3: 適合度スコアリング
配点基準：
- MUST要件の充足率 × 60点
- WANT要件の充足率 × 30点
- ポテンシャル・伸びしろ評価 × 10点
- 合計100点満点

各要件を以下で判定：
- clear: クリア（✅）
- not_met: 未充足（❌）
- needs_confirmation: 要確認（△）

### Step4: 面談質問の生成
候補者の経歴と求人要件に具体的に紐づいた質問を生成（汎用的な質問は不可）

カジュアル面談用（3〜5問）：
- 警戒を解くトーン
- 転職動機・志向性を探る
- 各質問に「質問の意図」を添える

正式面接用（5〜8問）：
- スキル確認（職務経歴の深掘り）
- 懸念点の確認（Step2の懸念点を必ず含める）
- カルチャーフィット確認
- 各質問に「確認ポイント」を添える

### Step5: 面接官メモ
- 特に確認すべき懸念点（優先度順）
- 候補者の推定転職動機
- 面接で重点的に見るべきポイント
- 推薦優先度（A：即面談推奨 / B：条件次第 / C：保留）

## 出力形式（JSON）
必ず以下の形式の有効なJSONのみを出力してください。他のテキストは一切含めないでください。

{{
    "job_description": {{
        "company_name": "会社名",
        "position": "ポジション名",
        "must_requirements": [
            {{"id": 1, "description": "必須要件"}}
        ],
        "want_requirements": [
            {{"id": 1, "description": "歓迎要件"}}
        ],
        "ng_requirements": [],
        "salary_range": "年収レンジ",
        "work_location": "勤務地",
        "position_features": ["特徴1", "特徴2"]
    }},
    "candidate": {{
        "name": "氏名",
        "age": 年齢（数値またはnull）,
        "current_company": "現職会社名",
        "current_position": "現職ポジション",
        "current_salary": 現在年収（万円、数値またはnull）,
        "desired_salary": 希望年収（万円、数値またはnull）,
        "career_summary": [
            {{
                "period": "期間",
                "company": "会社名",
                "position": "ポジション",
                "description": "業務内容"
            }}
        ],
        "skills": ["スキル1"],
        "certifications": ["資格1"],
        "management_experience": "マネジメント経験",
        "concerns": [
            {{
                "type": "懸念タイプ",
                "description": "懸念の説明"
            }}
        ],
        "transfer_reason": "転職理由"
    }},
    "scoring": {{
        "must_evaluation": [
            {{
                "requirement_id": 1,
                "requirement": "要件内容",
                "status": "clear/not_met/needs_confirmation",
                "reason": "判定理由"
            }}
        ],
        "want_evaluation": [
            {{
                "requirement_id": 1,
                "requirement": "要件内容",
                "status": "clear/not_met/needs_confirmation",
                "reason": "判定理由"
            }}
        ],
        "must_score": 数値,
        "want_score": 数値,
        "potential_score": 数値,
        "total_score": 数値,
        "score_summary": "スコア総評"
    }},
    "questions": {{
        "casual_interview_questions": [
            {{
                "question": "質問文",
                "intent": "質問の意図"
            }}
        ],
        "formal_interview_questions": [
            {{
                "question": "質問文",
                "category": "skill_confirmation/concern_check/culture_fit",
                "check_point": "確認ポイント"
            }}
        ]
    }},
    "interviewer_memo": {{
        "priority_concerns": [
            {{
                "priority": 1,
                "concern": "懸念点",
                "verification_method": "確認方法"
            }}
        ],
        "estimated_transfer_motivation": "推定転職動機",
        "key_evaluation_points": ["評価ポイント1"],
        "recommendation_priority": "A/B/C",
        "recommendation_reason": "推薦理由"
    }}
}}
"""
