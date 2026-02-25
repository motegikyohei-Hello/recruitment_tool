"""モックデータ - API未使用時のテスト用"""

# パターンA：ハイマッチ（期待スコア：85〜95点）
MOCK_RESULT_A = {
    "job_description": {
        "company_name": "株式会社A社",
        "position": "シニアDXコンサルタント",
        "must_requirements": [
            {"id": 1, "description": "IT業界での実務経験3年以上"},
            {"id": 2, "description": "システム導入・開発・運用における実務経験"},
            {"id": 3, "description": "プロジェクトマネジメント（PM／PL／PMO等）の経験"},
            {"id": 4, "description": "業務改善・業務改革に関わった経験"},
            {"id": 5, "description": "クライアントや関係者と調整しながらプロジェクトを前に進めた経験"}
        ],
        "want_requirements": [
            {"id": 1, "description": "大規模または複数チームが関わるプロジェクトの推進経験"},
            {"id": 2, "description": "SaaS・クラウド（AWS／Azure／GCP等）を活用したシステム設計・導入経験"},
            {"id": 3, "description": "ベンダーコントロール、開発チームマネジメント経験"},
            {"id": 4, "description": "PMP、AWS／Azure／GCP認定資格、応用情報技術者以上"}
        ],
        "ng_requirements": [],
        "salary_range": "800〜1,100万円",
        "work_location": "都内（リモートワーク一部可）",
        "position_features": ["構想〜定着まで一気通貫", "業務起点のDX推進", "成長中のコンサルファーム"]
    },
    "candidate": {
        "name": "山田太郎",
        "age": 38,
        "current_company": "大手SIer",
        "current_position": "DXコンサルタント",
        "current_salary": 880,
        "desired_salary": 950,
        "career_summary": [
            {"period": "直近4年", "company": "大手SIer", "position": "DXコンサルタント", "description": "製造業クライアントのDX推進PM（ERP導入・業務改革）"},
            {"period": "3年", "company": "同上", "position": "BPRコンサルタント", "description": "業務プロセス設計・BPR推進リード"},
            {"period": "過去", "company": "同上", "position": "PMO", "description": "大規模プロジェクト（50名規模）のPMO"}
        ],
        "skills": ["ERP導入", "業務改革", "Salesforce", "kintone", "プロジェクトマネジメント"],
        "certifications": ["PMP", "AWS認定ソリューションアーキテクト"],
        "management_experience": "ベンダー含む10名のチームマネジメント経験",
        "concerns": [],
        "transfer_reason": "上流から定着まで一貫して関われる環境を求めて"
    },
    "scoring": {
        "must_evaluation": [
            {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "clear", "reason": "7年以上のIT業界経験あり"},
            {"requirement_id": 2, "requirement": "システム導入・開発・運用における実務経験", "status": "clear", "reason": "ERP導入、Salesforce・kintone導入支援の実績多数"},
            {"requirement_id": 3, "requirement": "プロジェクトマネジメント経験", "status": "clear", "reason": "DX推進PMとして4年、50名規模PMO経験あり"},
            {"requirement_id": 4, "requirement": "業務改善・業務改革に関わった経験", "status": "clear", "reason": "BPR推進リードとして3年の経験"},
            {"requirement_id": 5, "requirement": "クライアント調整経験", "status": "clear", "reason": "製造業クライアントとの折衝経験豊富"}
        ],
        "want_evaluation": [
            {"requirement_id": 1, "requirement": "大規模プロジェクトの推進経験", "status": "clear", "reason": "50名規模のPMO経験あり"},
            {"requirement_id": 2, "requirement": "クラウドを活用したシステム設計・導入経験", "status": "clear", "reason": "AWS認定資格保持、クラウド導入実績あり"},
            {"requirement_id": 3, "requirement": "ベンダーコントロール・チームマネジメント経験", "status": "clear", "reason": "10名チームのマネジメント経験"},
            {"requirement_id": 4, "requirement": "PMP、クラウド認定資格", "status": "clear", "reason": "PMP、AWS認定ソリューションアーキテクト保持"}
        ],
        "must_score": 54,
        "want_score": 27,
        "potential_score": 7,
        "total_score": 88,
        "score_summary": "MUST要件・WANT要件をほぼ全て満たしており、即戦力として期待できる候補者。DX推進PMとしての実績も豊富で、希望年収も求人レンジ内。スコア88点は高評価だが、さらなる成長余地も残る。"
    },
    "questions": {
        "casual_interview_questions": [
            {"question": "製造業クライアントでのDX推進で、最も手応えを感じたプロジェクトについて教えていただけますか？", "intent": "成功体験から価値観・強みを探る"},
            {"question": "現職で一番やりがいを感じる場面はどんな時ですか？逆に、もう少しこうだったらいいなと思うことがあれば教えてください。", "intent": "転職動機の深掘りと本音を探る"},
            {"question": "当社のような成長中のコンサルファームで働くことについて、どのようなイメージをお持ちですか？", "intent": "企業理解度とカルチャーフィットの確認"},
            {"question": "今後5年間でどのようなキャリアを築いていきたいとお考えですか？", "intent": "キャリアビジョンと当社での成長可能性を確認"}
        ],
        "formal_interview_questions": [
            {"question": "製造業クライアントでのERP導入プロジェクトについて、具体的な課題と、それをどのように解決されたか教えてください。", "category": "skill_confirmation", "check_point": "課題設定力と解決アプローチの具体性"},
            {"question": "50名規模のPMOとして、どのようにプロジェクト全体を統制されていましたか？具体的な手法やツールも含めて教えてください。", "category": "skill_confirmation", "check_point": "大規模プロジェクト管理の実践力"},
            {"question": "ベンダー含む10名のチームマネジメントで、最も困難だった状況とその対処法を教えてください。", "category": "skill_confirmation", "check_point": "チームマネジメント力と問題解決力"},
            {"question": "BPR推進において、現場の抵抗をどのように乗り越えましたか？", "category": "skill_confirmation", "check_point": "変革推進力とステークホルダー調整力"},
            {"question": "希望年収950万円の根拠を教えてください。現在880万円からのアップを希望される理由は？", "category": "concern_check", "check_point": "年収期待の妥当性と自己評価の適切さ"},
            {"question": "当社はまだ成長中で、大手SIerとは異なる環境です。その点についてどのようにお考えですか？", "category": "culture_fit", "check_point": "環境変化への適応力"}
        ]
    },
    "interviewer_memo": {
        "priority_concerns": [
            {"priority": 1, "concern": "希望年収（950万）が求人上限（1,100万）に近い", "verification_method": "市場価値の根拠と期待値のすり合わせ"},
            {"priority": 2, "concern": "大手SIerから成長中ファームへの環境変化", "verification_method": "ベンチャーマインドの有無を確認"}
        ],
        "estimated_transfer_motivation": "現職では上流工程のみ、または定着フェーズに関われないことへの不満があると推定。構想〜定着まで一気通貫で関われる環境を求めている。ポジティブな転職動機。",
        "key_evaluation_points": [
            "大規模プロジェクトでのリーダーシップ発揮の具体性",
            "業務改革における現場巻き込み力",
            "成長中ファームでの働き方への適応力"
        ],
        "recommendation_priority": "A",
        "recommendation_reason": "MUST・WANT要件を高いレベルで充足。PM/PMO経験、クラウド資格、マネジメント経験いずれも豊富。即面談を推奨。"
    }
}

# パターンB：部分一致（期待スコア：55〜70点）
MOCK_RESULT_B = {
    "job_description": MOCK_RESULT_A["job_description"],
    "candidate": {
        "name": "佐藤花子",
        "age": 34,
        "current_company": "中堅IT企業",
        "current_position": "システムコンサルタント",
        "current_salary": 620,
        "desired_salary": 750,
        "career_summary": [
            {"period": "直近3年", "company": "中堅IT企業", "position": "システムコンサルタント", "description": "Salesforce・HubSpot導入支援"},
            {"period": "過去", "company": "同上", "position": "SE", "description": "要件定義〜テスト工程を担当"}
        ],
        "skills": ["Salesforce", "HubSpot", "要件定義", "業務改善提案"],
        "certifications": ["基本情報技術者"],
        "management_experience": None,
        "concerns": [
            {"type": "experience_lack", "description": "PM/PL経験なし"},
            {"type": "experience_lack", "description": "大規模プロジェクト未経験"},
            {"type": "salary_gap", "description": "希望年収750万は現年収620万から20%以上のアップ"}
        ],
        "transfer_reason": "年収アップとより上流の仕事への挑戦"
    },
    "scoring": {
        "must_evaluation": [
            {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "clear", "reason": "3年以上のIT業界経験あり"},
            {"requirement_id": 2, "requirement": "システム導入における実務経験", "status": "clear", "reason": "Salesforce・HubSpot導入支援経験あり"},
            {"requirement_id": 3, "requirement": "プロジェクトマネジメント経験", "status": "not_met", "reason": "PM経験なし、メンバーとして参画のみ"},
            {"requirement_id": 4, "requirement": "業務改善・業務改革の経験", "status": "needs_confirmation", "reason": "業務改善提案経験はあるが、BPR/DX戦略策定は未経験"},
            {"requirement_id": 5, "requirement": "クライアント調整経験", "status": "clear", "reason": "SaaS導入支援でクライアント折衝経験あり"}
        ],
        "want_evaluation": [
            {"requirement_id": 1, "requirement": "大規模プロジェクトの推進経験", "status": "not_met", "reason": "中小企業向けが中心、大規模PJT未経験"},
            {"requirement_id": 2, "requirement": "クラウドを活用したシステム設計・導入経験", "status": "needs_confirmation", "reason": "SaaS導入経験はあるが、AWS/Azure/GCP等のIaaS経験は不明"},
            {"requirement_id": 3, "requirement": "ベンダーコントロール・チームマネジメント経験", "status": "not_met", "reason": "マネジメント経験なし"},
            {"requirement_id": 4, "requirement": "PMP、クラウド認定資格", "status": "not_met", "reason": "基本情報技術者のみ"}
        ],
        "must_score": 36,
        "want_score": 8,
        "potential_score": 7,
        "total_score": 51,
        "score_summary": "SaaS導入経験はあるが、PM経験・大規模PJT経験がなく、MUST要件の一部が未充足。ポテンシャル採用として検討の余地あり。"
    },
    "questions": {
        "casual_interview_questions": [
            {"question": "Salesforce・HubSpot導入支援で最もやりがいを感じた案件について教えてください。", "intent": "成功体験と仕事への価値観を探る"},
            {"question": "より上流の仕事に挑戦したいとのことですが、具体的にどのような業務をイメージされていますか？", "intent": "キャリアビジョンの具体性を確認"},
            {"question": "今後、PMやリーダーとしてキャリアアップしていくことについて、どのようにお考えですか？", "intent": "成長意欲とリーダーシップへの関心を探る"}
        ],
        "formal_interview_questions": [
            {"question": "Salesforce導入プロジェクトで、要件定義からテストまでどのような役割を担われましたか？具体的に教えてください。", "category": "skill_confirmation", "check_point": "プロジェクト内での役割と貢献度"},
            {"question": "PM経験がないとのことですが、プロジェクトの進行管理やメンバー調整に関わった経験はありますか？", "category": "concern_check", "check_point": "PM業務への準備度合い"},
            {"question": "中小企業向けが中心とのことですが、大企業クライアントへの対応についてはどのようにお考えですか？", "category": "concern_check", "check_point": "大規模案件への適応可能性"},
            {"question": "希望年収750万円について、現年収620万円からのアップの根拠を教えてください。", "category": "concern_check", "check_point": "年収期待の妥当性"},
            {"question": "業務改善提案の経験について、具体的にどのような提案をされ、どのような成果がありましたか？", "category": "skill_confirmation", "check_point": "業務改革への関与度と成果"},
            {"question": "当社のコンサルタントは構想から定着まで一気通貫で関わります。そのような働き方についてどう思われますか？", "category": "culture_fit", "check_point": "業務範囲拡大への意欲"}
        ]
    },
    "interviewer_memo": {
        "priority_concerns": [
            {"priority": 1, "concern": "PM/PL経験がなく、MUST要件を満たしていない", "verification_method": "PM業務への適性・準備度を深掘りで確認"},
            {"priority": 2, "concern": "大規模プロジェクト未経験", "verification_method": "スケールへの適応力と学習意欲を確認"},
            {"priority": 3, "concern": "希望年収と現年収のギャップ（20%以上）", "verification_method": "市場価値の認識と根拠を確認"}
        ],
        "estimated_transfer_motivation": "現職での年収・ポジションの頭打ち感があると推定。より上流の仕事に挑戦したい意欲は本物か、単なる年収アップ目的かを見極める必要あり。",
        "key_evaluation_points": [
            "PM経験がない中でのリーダーシップポテンシャル",
            "大規模案件への適応力と学習意欲",
            "年収アップ以外の転職動機の有無"
        ],
        "recommendation_priority": "B",
        "recommendation_reason": "SaaS導入経験は評価できるが、PM経験不足が懸念。ポテンシャル採用として、成長意欲とPM適性を面接で見極めた上での判断を推奨。"
    }
}

# パターンC：要件未達（期待スコア：25〜40点）
MOCK_RESULT_C = {
    "job_description": MOCK_RESULT_A["job_description"],
    "candidate": {
        "name": "鈴木次郎",
        "age": 27,
        "current_company": "中小SIer",
        "current_position": "システムエンジニア",
        "current_salary": 400,
        "desired_salary": 650,
        "career_summary": [
            {"period": "直近2年", "company": "中小SIer", "position": "SE", "description": "社内業務システムの保守・運用"},
            {"period": "1年", "company": "同上", "position": "SE", "description": "小規模Webシステム開発（受託）"}
        ],
        "skills": ["システム保守", "Web開発", "Java", "SQL"],
        "certifications": ["ITパスポート"],
        "management_experience": None,
        "concerns": [
            {"type": "experience_lack", "description": "コンサルティング経験ゼロ"},
            {"type": "experience_lack", "description": "PM/PMO経験なし"},
            {"type": "experience_lack", "description": "クライアントワーク未経験"},
            {"type": "salary_gap", "description": "希望年収650万は現年収400万から62%アップ（大幅乖離）"}
        ],
        "transfer_reason": "コンサルタントへの憧れ・年収アップ"
    },
    "scoring": {
        "must_evaluation": [
            {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "clear", "reason": "3年のIT経験あり"},
            {"requirement_id": 2, "requirement": "システム導入における実務経験", "status": "not_met", "reason": "保守・運用中心、導入経験なし"},
            {"requirement_id": 3, "requirement": "プロジェクトマネジメント経験", "status": "not_met", "reason": "PM経験なし"},
            {"requirement_id": 4, "requirement": "業務改善・業務改革の経験", "status": "not_met", "reason": "DX推進・業務改革への関与なし"},
            {"requirement_id": 5, "requirement": "クライアント調整経験", "status": "not_met", "reason": "クライアントワーク経験なし"}
        ],
        "want_evaluation": [
            {"requirement_id": 1, "requirement": "大規模プロジェクトの推進経験", "status": "not_met", "reason": "小規模案件のみ"},
            {"requirement_id": 2, "requirement": "クラウドを活用したシステム設計・導入経験", "status": "not_met", "reason": "クラウド経験なし"},
            {"requirement_id": 3, "requirement": "ベンダーコントロール・チームマネジメント経験", "status": "not_met", "reason": "マネジメント経験なし"},
            {"requirement_id": 4, "requirement": "PMP、クラウド認定資格", "status": "not_met", "reason": "ITパスポートのみ"}
        ],
        "must_score": 12,
        "want_score": 0,
        "potential_score": 6,
        "total_score": 18,
        "score_summary": "IT業界経験はあるが、コンサル・PM・クライアントワーク経験が全くなく、MUST要件の大半を満たしていない。現時点では要件未達。"
    },
    "questions": {
        "casual_interview_questions": [
            {"question": "コンサルタントという仕事に興味を持たれたきっかけを教えてください。", "intent": "志望動機の本気度を探る"},
            {"question": "現職で一番やりがいを感じる瞬間はどんなときですか？", "intent": "現状への満足度と価値観を探る"},
            {"question": "最近、仕事や日常で『これは便利だな』と感じたデジタルツールやサービスはありますか？", "intent": "IT領域への関心度を自然に探る"}
        ],
        "formal_interview_questions": [
            {"question": "社内業務システムの保守・運用では、具体的にどのような業務を担当されていましたか？", "category": "skill_confirmation", "check_point": "技術スキルの深さと幅"},
            {"question": "コンサルティング経験がない中で、クライアントとの折衝についてはどのようにキャッチアップしていく予定ですか？", "category": "concern_check", "check_point": "クライアントワークへの準備度"},
            {"question": "PM経験がありませんが、プロジェクトを主体的にリードした経験はありますか？", "category": "concern_check", "check_point": "リーダーシップポテンシャル"},
            {"question": "希望年収650万について、現年収400万から大幅なアップを希望される根拠を教えてください。", "category": "concern_check", "check_point": "年収期待と自己評価の妥当性"},
            {"question": "当社のDXコンサルタントは、業務改革の構想から定着まで関わります。そのような仕事をするために、何を準備されていますか？", "category": "concern_check", "check_point": "コンサルタントになるための準備と覚悟"},
            {"question": "なぜ今のタイミングで転職を考えられているのですか？", "category": "culture_fit", "check_point": "転職動機の深さと計画性"}
        ]
    },
    "interviewer_memo": {
        "priority_concerns": [
            {"priority": 1, "concern": "コンサルティング経験・クライアントワーク経験ゼロ", "verification_method": "コンサルへの本気度と適性を徹底確認"},
            {"priority": 2, "concern": "PM/PMO経験なし、リーダー経験もなし", "verification_method": "リーダーシップポテンシャルの有無を確認"},
            {"priority": 3, "concern": "希望年収と現年収の大幅乖離（62%アップ）", "verification_method": "年収期待の妥当性と現実認識を確認"},
            {"priority": 4, "concern": "転職動機が「憧れ」と「年収アップ」", "verification_method": "コンサルタントの仕事への理解度を確認"}
        ],
        "estimated_transfer_motivation": "現職での成長機会の限界と年収への不満が主な動機と推定。コンサルタントへの「憧れ」が先行しており、実際の業務への理解が不足している可能性あり。",
        "key_evaluation_points": [
            "コンサルタントの仕事への理解度と覚悟",
            "クライアントワーク適性（コミュニケーション力）",
            "年収期待の現実性"
        ],
        "recommendation_priority": "D",
        "recommendation_reason": "スコア18点（19点以下）かつMUST要件の大半を満たしておらず、本ポジションは見送りを推奨。"
    }
}

# パターンD：対象外（期待スコア：5〜15点）
MOCK_RESULT_D = {
    "job_description": MOCK_RESULT_A["job_description"],
    "candidate": {
        "name": "田中三郎",
        "age": 48,
        "current_company": "製造業メーカー",
        "current_position": "生産管理部長",
        "current_salary": 750,
        "desired_salary": 900,
        "career_summary": [
            {"period": "20年以上", "company": "製造業メーカー", "position": "生産管理部長", "description": "製造業での生産管理・工場運営"},
            {"period": "過去", "company": "同上", "position": "生産管理課長", "description": "社内改善活動に参加（IT主導ではなく現場主導）"}
        ],
        "skills": ["生産管理", "工場運営", "品質管理", "現場改善"],
        "certifications": ["QC検定1級"],
        "management_experience": "製造現場の部下20名（ITとは無関係）",
        "concerns": [
            {"type": "experience_lack", "description": "IT業界経験ゼロ"},
            {"type": "experience_lack", "description": "コンサルティング経験なし"},
            {"type": "experience_lack", "description": "システム導入経験なし（ベンダーに丸投げ）"},
            {"type": "salary_gap", "description": "希望年収900万だが、未経験領域での市場価値は低い"},
            {"type": "negative_motivation", "description": "転職動機が「会社の業績悪化による将来不安」とネガティブ"},
            {"type": "age_concern", "description": "48歳で未経験領域への転職は難易度が高い"}
        ],
        "transfer_reason": "会社の業績悪化による将来不安"
    },
    "scoring": {
        "must_evaluation": [
            {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "not_met", "reason": "IT業界経験ゼロ"},
            {"requirement_id": 2, "requirement": "システム導入における実務経験", "status": "not_met", "reason": "システム導入はベンダーに丸投げ、要件整理への関与なし"},
            {"requirement_id": 3, "requirement": "プロジェクトマネジメント経験", "status": "not_met", "reason": "ITプロジェクトのPM経験なし"},
            {"requirement_id": 4, "requirement": "業務改善・業務改革の経験", "status": "needs_confirmation", "reason": "現場改善活動の経験はあるが、IT主導のDX推進経験なし"},
            {"requirement_id": 5, "requirement": "クライアント調整経験", "status": "not_met", "reason": "コンサルティング経験なし、社内業務のみ"}
        ],
        "want_evaluation": [
            {"requirement_id": 1, "requirement": "大規模プロジェクトの推進経験", "status": "not_met", "reason": "ITプロジェクト経験なし"},
            {"requirement_id": 2, "requirement": "クラウドを活用したシステム設計・導入経験", "status": "not_met", "reason": "クラウド経験なし"},
            {"requirement_id": 3, "requirement": "ベンダーコントロール・チームマネジメント経験", "status": "not_met", "reason": "製造現場のマネジメント経験のみ、IT領域は対象外"},
            {"requirement_id": 4, "requirement": "PMP、クラウド認定資格", "status": "not_met", "reason": "IT関連資格なし"}
        ],
        "must_score": 6,
        "want_score": 0,
        "potential_score": 2,
        "total_score": 8,
        "score_summary": "IT業界・コンサル経験が全くなく、MUST要件をほぼ満たしていない。48歳という年齢も考慮すると、本ポジションへの適合は難しい。"
    },
    "questions": {
        "casual_interview_questions": [
            {"question": "製造業からITコンサルタントへの転職を考えられた背景を教えてください。", "intent": "転職動機の本質を探る"},
            {"question": "最近、仕事や日常で『これは便利だな』と感じたデジタルツールやサービスはありますか？", "intent": "IT領域への関心度を自然に探る"},
            {"question": "これまでのキャリアで一番印象に残っている仕事について教えてください。", "intent": "価値観と仕事への姿勢を探る"}
        ],
        "formal_interview_questions": [
            {"question": "IT業界経験がない中で、DXコンサルタントとしてどのように貢献できるとお考えですか？", "category": "concern_check", "check_point": "自己認識と現実認識の確認"},
            {"question": "システム導入において、これまでどのような関わり方をされてきましたか？要件整理や導入推進に関わった経験は？", "category": "concern_check", "check_point": "システム導入への関与度"},
            {"question": "会社の業績悪化が転職のきっかけとのことですが、なぜDXコンサルタントを選ばれたのですか？", "category": "concern_check", "check_point": "転職動機と志望理由の整合性"},
            {"question": "希望年収900万について、未経験領域への転職でこの金額を希望される根拠を教えてください。", "category": "concern_check", "check_point": "年収期待の妥当性"},
            {"question": "48歳で新しい業界に挑戦することについて、どのような覚悟をお持ちですか？", "category": "concern_check", "check_point": "キャリアチェンジへの覚悟"},
            {"question": "製造業での生産管理経験を、DXコンサルティングにどう活かせるとお考えですか？", "category": "culture_fit", "check_point": "経験の転用可能性の認識"}
        ]
    },
    "interviewer_memo": {
        "priority_concerns": [
            {"priority": 1, "concern": "IT業界経験・コンサル経験が完全にゼロ", "verification_method": "本ポジションへの適合は困難と判断"},
            {"priority": 2, "concern": "48歳で未経験領域への転職", "verification_method": "年齢を考慮したポテンシャル評価は難しい"},
            {"priority": 3, "concern": "転職動機がネガティブ（業績悪化による将来不安）", "verification_method": "逃避的転職かどうかを確認"},
            {"priority": 4, "concern": "希望年収900万と実力の乖離", "verification_method": "市場価値の認識を確認"}
        ],
        "estimated_transfer_motivation": "現職企業の業績悪化による将来不安が主な動機。DXコンサルタントへの転職は、成長領域への憧れと年収維持の両立を狙った選択と思われるが、経験・スキルの裏付けがない。",
        "key_evaluation_points": [
            "IT領域への適性（皆無と推定）",
            "コンサルティング業務への理解（不足と推定）",
            "年収期待の現実性（乖離が大きい）"
        ],
        "recommendation_priority": "D",
        "recommendation_reason": "スコア8点（19点以下）かつMUST要件をほぼ満たしておらず、本ポジションでの採用は不推薦。IT業界経験・コンサル経験が皆無であり、要件未達のため見送りを推奨。"
    }
}

# パターンE：保留（期待スコア：20〜40点）
MOCK_RESULT_E = {
    "job_description": MOCK_RESULT_A["job_description"],
    "candidate": {
        "name": "高橋健太",
        "age": 31,
        "current_company": "中堅SIer",
        "current_position": "ITエンジニア",
        "current_salary": 480,
        "desired_salary": 600,
        "career_summary": [
            {"period": "直近3年", "company": "中堅SIer", "position": "ITエンジニア", "description": "業務システム（在庫管理・販売管理）の開発・導入"},
            {"period": "同上", "company": "同上", "position": "ITエンジニア", "description": "要件定義・基本設計の補助（リードは上司）"},
            {"period": "同上", "company": "同上", "position": "ITエンジニア", "description": "kintone・Notionを使った社内DX推進の補助"}
        ],
        "skills": ["業務システム開発", "要件定義補助", "kintone", "Notion", "業務改善提案"],
        "certifications": ["応用情報技術者"],
        "management_experience": None,
        "concerns": [
            {"type": "experience_lack", "description": "PM/PMO経験なし"},
            {"type": "experience_lack", "description": "クライアント主担当経験なし（同席のみ）"},
            {"type": "experience_lack", "description": "コンサル未経験"},
            {"type": "experience_lack", "description": "大規模PJT未経験"},
            {"type": "salary_gap", "description": "希望年収600万は現年収480万から25%アップ"}
        ],
        "transfer_reason": "上流工程に携わりたい・コンサルタントとしてキャリアを積みたい"
    },
    "scoring": {
        "must_evaluation": [
            {"requirement_id": 1, "requirement": "IT業界での実務経験3年以上", "status": "clear", "reason": "3年のIT業界経験あり"},
            {"requirement_id": 2, "requirement": "システム導入における実務経験", "status": "clear", "reason": "業務システムの開発・導入経験あり"},
            {"requirement_id": 3, "requirement": "プロジェクトマネジメント経験", "status": "not_met", "reason": "PM経験なし、補助的役割のみ"},
            {"requirement_id": 4, "requirement": "業務改善・業務改革の経験", "status": "needs_confirmation", "reason": "社内提案2件の実績あり、ただしDX戦略レベルは未経験"},
            {"requirement_id": 5, "requirement": "クライアント調整経験", "status": "needs_confirmation", "reason": "打ち合わせ同席経験あり、主担当経験なし"}
        ],
        "want_evaluation": [
            {"requirement_id": 1, "requirement": "大規模プロジェクトの推進経験", "status": "not_met", "reason": "大規模PJT未経験"},
            {"requirement_id": 2, "requirement": "クラウドを活用したシステム設計・導入経験", "status": "needs_confirmation", "reason": "kintone・Notion経験あり、IaaS経験は不明"},
            {"requirement_id": 3, "requirement": "ベンダーコントロール・チームマネジメント経験", "status": "not_met", "reason": "マネジメント経験なし"},
            {"requirement_id": 4, "requirement": "PMP、クラウド認定資格", "status": "needs_confirmation", "reason": "応用情報技術者保持、クラウド資格なし"}
        ],
        "must_score": 24,
        "want_score": 6,
        "potential_score": 5,
        "total_score": 35,
        "score_summary": "IT業界経験とシステム導入経験はあるが、PM経験・クライアント主担当経験がなく、MUST要件の一部が未充足。ただし応用情報保持、業務改善実績あり、成長意欲は高いためポテンシャル採用として検討余地あり。"
    },
    "questions": {
        "casual_interview_questions": [
            {"question": "業務システムの開発・導入で一番やりがいを感じた場面はどんな時でしたか？", "intent": "成功体験と仕事への価値観を探る"},
            {"question": "社内の業務改善提案が採用された時のことを教えてください。どんな提案でしたか？", "intent": "業務改善への取り組み姿勢と成果を確認"},
            {"question": "コンサルタントとしてキャリアを積みたいとのことですが、どんなコンサルタント像をイメージされていますか？", "intent": "キャリアビジョンの具体性を確認"},
            {"question": "最近、仕事や日常で『これは便利だな』と感じたデジタルツールやサービスはありますか？", "intent": "IT領域への関心度を自然に探る"}
        ],
        "formal_interview_questions": [
            {"question": "在庫管理・販売管理システムの開発で、要件定義・基本設計にどのように関わりましたか？具体的な役割を教えてください。", "category": "skill_confirmation", "check_point": "要件定義への関与度と理解度"},
            {"question": "クライアントとの打ち合わせで同席された際、どのような役割を担われていましたか？", "category": "skill_confirmation", "check_point": "クライアントワークへの準備度"},
            {"question": "PM経験がない中で、プロジェクトを主体的にリードした経験はありますか？", "category": "concern_check", "check_point": "リーダーシップポテンシャルの有無"},
            {"question": "kintone・Notionを使った社内DX推進では、具体的にどのような取り組みをされましたか？", "category": "skill_confirmation", "check_point": "DX推進への実践経験"},
            {"question": "希望年収600万について、現年収480万からのアップの根拠を教えてください。", "category": "concern_check", "check_point": "年収期待の妥当性"},
            {"question": "当社のコンサルタントは構想から定着まで一気通貫で関わります。そのような働き方についてどう思われますか？", "category": "culture_fit", "check_point": "業務範囲拡大への意欲"}
        ]
    },
    "interviewer_memo": {
        "priority_concerns": [
            {"priority": 1, "concern": "PM/PMO経験なし、リーダー経験もなし", "verification_method": "リーダーシップポテンシャルを深掘りで確認"},
            {"priority": 2, "concern": "クライアント主担当経験なし（同席のみ）", "verification_method": "クライアントワークへの適性と準備度を確認"},
            {"priority": 3, "concern": "コンサル未経験", "verification_method": "コンサルタントの仕事への理解度と覚悟を確認"},
            {"priority": 4, "concern": "希望年収と現年収のギャップ（25%アップ）", "verification_method": "市場価値の認識と根拠を確認"}
        ],
        "estimated_transfer_motivation": "現職でのキャリア成長の限界を感じており、上流工程・コンサルタントへのステップアップを志向。業務改善提案が採用された実績があり、成長意欲は高いと推定。",
        "key_evaluation_points": [
            "PM経験がない中でのリーダーシップポテンシャル",
            "クライアントワークへの適応力と学習意欲",
            "コンサルタントとしてのキャリアビジョンの具体性"
        ],
        "recommendation_priority": "C",
        "recommendation_reason": "スコア35点（20〜49点）でMUST要件の充足が限定的だが、応用情報保持・業務改善実績あり・成長意欲が高いためポテンシャル採用として検討の余地あり。"
    }
}

# パターン別モックデータの辞書
MOCK_RESULTS = {
    'A': MOCK_RESULT_A,
    'B': MOCK_RESULT_B,
    'C': MOCK_RESULT_C,
    'D': MOCK_RESULT_D,
    'E': MOCK_RESULT_E,
}


def get_mock_result(pattern: str = None, candidate_name: str = None) -> dict:
    """
    モックの分析結果を取得する

    Args:
        pattern: 候補者パターン（A/B/C/D）
        candidate_name: 候補者名（パターン自動判定用）

    Returns:
        モックの分析結果dict
    """
    # パターンが指定されている場合
    if pattern:
        pattern = pattern.upper()
        if pattern in MOCK_RESULTS:
            return MOCK_RESULTS[pattern]

    # 候補者名からパターンを推定
    if candidate_name:
        name_pattern_map = {
            '山田太郎': 'A',
            '佐藤花子': 'B',
            '鈴木次郎': 'C',
            '田中三郎': 'D',
            '高橋健太': 'E',
        }
        for name, pat in name_pattern_map.items():
            if name in candidate_name:
                return MOCK_RESULTS[pat]

    # デフォルトはパターンA
    return MOCK_RESULTS['A']
