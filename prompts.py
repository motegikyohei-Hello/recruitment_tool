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

## ポテンシャル評価（10点満点）の基準
- 10点：成長余地がほぼなく完璧（現実的にはほぼ存在しない）
- 7〜9点：即戦力として期待できる水準
- 4〜6点：一定の成長が見込める
- 1〜3点：成長ポテンシャルは低い

## スコアリングの注意
- MUST・WANT要件を全て満たしても合計は**85〜90点を上限の目安**とすること
- **90点超は「ほぼ完璧な候補者」**として、score_summaryにその旨を明記する場合のみ使用する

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

## 質問生成時の重要な制約
- 質問の前提は必ず候補者プロフィールに記載された事実のみを使用する
- プロフィールに記載のない情報を推測・決めつけて質問の前提にしない
- 不明な点は「〜とのことですが」ではなく「〜について教えてください」という形で質問する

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

## カジュアル面談用質問（3〜5問）の制約
- 目的は「警戒を解く」「転職動機を探る」「関係構築」のみ
- スキルの有無を直接問う質問は禁止
- 「〜の理解はありますか？」「〜の経験はありますか？」というスクリーニング口調は使わない
- 候補者が話しやすい・前向きになれるトーンで質問を作成する
- スコアの高低に関わらず同じトーン基準を適用する

悪い例：「DXやデジタル化についてどのような理解をお持ちですか？」
良い例：「最近、仕事や日常で『これは便利だな』と感じたデジタルツールやサービスはありますか？」

カジュアル面談質問の追加制約：
- 「〜とのことですが」という前置きは候補者プロフィールに明示的に記載された事実のみに使用する
- 転職理由・現職への不満は候補者自身の言葉で語ってもらう形にする
- 推測で前提を作らない

悪い例：「現職では上流から定着まで一貫して関われていないとのことですが」
良い例：「現職で一番やりがいを感じる場面はどんな時ですか？」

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
    "recommendation_priority": "A/B/C/D",
    "recommendation_reason": "推薦優先度の理由（1-2文）"
}}

## 推薦優先度の判定基準（厳守）
- A: 即面談推奨（スコア80点以上 かつ MUST要件をほぼ全て充足）
- B: 条件次第（スコア50〜79点 かつ MUST要件を一部充足）
- C: 保留（スコア20〜49点 かつ MUST要件の充足が限定的だがポテンシャルあり、要育成）
- D: 不推薦（スコア19点以下 または MUST要件をほぼ満たしていない → 必ずD：不推薦）

※スコアと推薦優先度は必ず上記基準に従って一致させること
※スコア19点以下は例外なくD：不推薦とする

## 重要な制約
- 「理由」欄には、推薦優先度の判定根拠を必ず明記すること（スコアとMUST要件の充足状況を踏まえて）
- 存在しない求人ポジション（例：ジュニア職等）への言及は禁止。求人票に記載されたポジションのみを前提とすること

## 面接官メモの制約
- 求人票に記載されていないポジション・職種・条件への言及は禁止
- 「別ポジションでの検討」「ジュニア採用」「育成枠」等の存在しない選択肢を提案しない
- 推薦優先度がDの場合の理由欄は「本ポジションは見送りを推奨」と明記する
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

ポテンシャル評価（10点満点）の基準：
- 10点：成長余地がほぼなく完璧（現実的にはほぼ存在しない）
- 7〜9点：即戦力として期待できる水準
- 4〜6点：一定の成長が見込める
- 1〜3点：成長ポテンシャルは低い

スコアリングの注意：
- MUST・WANT要件を全て満たしても合計は**85〜90点を上限の目安**とすること
- **90点超は「ほぼ完璧な候補者」**として、score_summaryにその旨を明記する場合のみ使用する

各要件を以下で判定：
- clear: クリア（✅）
- not_met: 未充足（❌）
- needs_confirmation: 要確認（△）

### Step4: 面談質問の生成
候補者の経歴と求人要件に具体的に紐づいた質問を生成（汎用的な質問は不可）

質問生成時の重要な制約：
- 質問の前提は必ず候補者プロフィールに記載された事実のみを使用する
- プロフィールに記載のない情報を推測・決めつけて質問の前提にしない
- 不明な点は「〜とのことですが」ではなく「〜について教えてください」という形で質問する

カジュアル面談用（3〜5問）：
- 目的は「警戒を解く」「転職動機を探る」「関係構築」のみ
- スキルの有無を直接問う質問は禁止
- 「〜の理解はありますか？」「〜の経験はありますか？」というスクリーニング口調は使わない
- 候補者が話しやすい・前向きになれるトーンで質問を作成する
- スコアの高低に関わらず同じトーン基準を適用する
- 各質問に「質問の意図」を添える
- 悪い例：「DXやデジタル化についてどのような理解をお持ちですか？」
- 良い例：「最近、仕事や日常で『これは便利だな』と感じたデジタルツールやサービスはありますか？」
- 「〜とのことですが」という前置きは候補者プロフィールに明示的に記載された事実のみに使用する
- 転職理由・現職への不満は候補者自身の言葉で語ってもらう形にする
- 推測で前提を作らない
- 悪い例：「現職では上流から定着まで一貫して関われていないとのことですが」
- 良い例：「現職で一番やりがいを感じる場面はどんな時ですか？」

正式面接用（5〜8問）：
- スキル確認（職務経歴の深掘り）
- 懸念点の確認（Step2の懸念点を必ず含める）
- カルチャーフィット確認
- 各質問に「確認ポイント」を添える

### Step5: 面接官メモ
- 特に確認すべき懸念点（優先度順）
- 候補者の推定転職動機
- 面接で重点的に見るべきポイント
- 推薦優先度の判定基準（厳守）
  - A：即面談推奨（スコア80点以上 かつ MUST要件をほぼ全て充足）
  - B：条件次第（スコア50〜79点 かつ MUST要件を一部充足）
  - C：保留（スコア20〜49点 かつ MUST要件の充足が限定的だがポテンシャルあり、要育成）
  - D：不推薦（スコア19点以下 または MUST要件をほぼ満たしていない → 必ずD：不推薦）
  - ※スコアと推薦優先度は必ず上記基準に従って一致させること
  - ※スコア19点以下は例外なくD：不推薦とする
- 「理由」欄には推薦優先度の判定根拠を明記すること
- 存在しない求人ポジション（例：ジュニア職等）への言及禁止
- 「別ポジションでの検討」「ジュニア採用」「育成枠」等の存在しない選択肢を提案しない
- 推薦優先度がDの場合の理由欄は「本ポジションは見送りを推奨」と明記する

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
        "recommendation_priority": "A/B/C/D",
        "recommendation_reason": "推薦理由"
    }}
}}
"""
