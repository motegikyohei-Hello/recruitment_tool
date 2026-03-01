"use client";

import { MessageCircle, ClipboardCheck } from 'lucide-react';
import { CasualQuestionItem, FormalQuestionItem, CATEGORY_CONFIG } from '../types';

interface QuestionListProps {
  casualQuestions: CasualQuestionItem[];
  formalQuestions: FormalQuestionItem[];
}

function CasualQuestionCard({ question, index }: { question: CasualQuestionItem; index: number }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 card-hover">
      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center font-semibold text-sm">
          Q{index + 1}
        </div>
        <div className="flex-1">
          <p className="font-medium text-gray-800 leading-relaxed">
            {question.question}
          </p>
          <p className="mt-2 text-sm text-gray-500 flex items-center gap-1">
            <span className="text-gray-400">意図:</span>
            {question.intent}
          </p>
        </div>
      </div>
    </div>
  );
}

function FormalQuestionCard({ question, index }: { question: FormalQuestionItem; index: number }) {
  const categoryConfig = CATEGORY_CONFIG[question.category];

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 card-hover">
      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 w-8 h-8 bg-purple-100 text-purple-600 rounded-full flex items-center justify-center font-semibold text-sm">
          Q{index + 1}
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <span className={`text-xs px-2 py-1 rounded-full font-medium ${categoryConfig.color}`}>
              {categoryConfig.label}
            </span>
          </div>
          <p className="font-medium text-gray-800 leading-relaxed">
            {question.question}
          </p>
          <p className="mt-2 text-sm text-gray-500 flex items-center gap-1">
            <span className="text-gray-400">確認ポイント:</span>
            {question.check_point}
          </p>
        </div>
      </div>
    </div>
  );
}

export default function QuestionList({ casualQuestions, formalQuestions }: QuestionListProps) {
  return (
    <div className="space-y-8">
      {/* カジュアル面談用質問 */}
      <div>
        <div className="flex items-center gap-2 mb-4">
          <MessageCircle className="w-5 h-5 text-blue-600" />
          <h3 className="text-lg font-semibold text-gray-800">カジュアル面談用質問</h3>
          <span className="text-sm text-gray-500">({casualQuestions.length}問)</span>
        </div>
        <div className="grid gap-4">
          {casualQuestions.map((question, index) => (
            <CasualQuestionCard key={index} question={question} index={index} />
          ))}
        </div>
      </div>

      {/* 正式面接用質問 */}
      <div>
        <div className="flex items-center gap-2 mb-4">
          <ClipboardCheck className="w-5 h-5 text-purple-600" />
          <h3 className="text-lg font-semibold text-gray-800">正式面接用質問</h3>
          <span className="text-sm text-gray-500">({formalQuestions.length}問)</span>
        </div>
        <div className="grid gap-4">
          {formalQuestions.map((question, index) => (
            <FormalQuestionCard key={index} question={question} index={index} />
          ))}
        </div>
      </div>
    </div>
  );
}
