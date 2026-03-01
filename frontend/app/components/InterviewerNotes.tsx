"use client";

import { AlertTriangle, Target, Lightbulb, FileText } from 'lucide-react';
import { InterviewerNotes as InterviewerNotesType } from '../types';

interface InterviewerNotesProps {
  notes: InterviewerNotesType;
}

export default function InterviewerNotes({ notes }: InterviewerNotesProps) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <div className="flex items-center gap-2 mb-6">
        <FileText className="w-5 h-5 text-gray-600" />
        <h3 className="text-lg font-semibold text-gray-800">面接官メモ</h3>
      </div>

      <div className="space-y-6">
        {/* 懸念点（優先度順） */}
        {notes.priority_concerns.length > 0 && (
          <div>
            <div className="flex items-center gap-2 mb-3">
              <AlertTriangle className="w-4 h-4 text-orange-500" />
              <h4 className="font-semibold text-gray-700">確認すべき懸念点（優先度順）</h4>
            </div>
            <div className="space-y-3">
              {notes.priority_concerns.map((concern, index) => (
                <div
                  key={index}
                  className="flex gap-3 p-4 bg-orange-50 rounded-lg border border-orange-100"
                >
                  <div className="flex-shrink-0 w-6 h-6 bg-orange-500 text-white rounded-full flex items-center justify-center text-sm font-bold">
                    {concern.priority}
                  </div>
                  <div className="flex-1">
                    <p className="font-medium text-gray-800">{concern.concern}</p>
                    <p className="text-sm text-gray-600 mt-1">
                      <span className="text-orange-600">確認方法:</span>{' '}
                      {concern.verification_method}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 推定転職動機 */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Target className="w-4 h-4 text-blue-500" />
            <h4 className="font-semibold text-gray-700">推定転職動機</h4>
          </div>
          <div className="p-4 bg-blue-50 rounded-lg border border-blue-100">
            <p className="text-gray-700 leading-relaxed">
              {notes.estimated_transfer_motivation}
            </p>
          </div>
        </div>

        {/* 重点確認ポイント */}
        {notes.key_evaluation_points.length > 0 && (
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Lightbulb className="w-4 h-4 text-yellow-500" />
              <h4 className="font-semibold text-gray-700">面接で重点的に見るべきポイント</h4>
            </div>
            <ul className="space-y-2">
              {notes.key_evaluation_points.map((point, index) => (
                <li
                  key={index}
                  className="flex items-start gap-2 p-3 bg-yellow-50 rounded-lg border border-yellow-100"
                >
                  <span className="text-yellow-600 mt-0.5">•</span>
                  <span className="text-gray-700">{point}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* 推薦理由 */}
        <div className="pt-4 border-t border-gray-100">
          <h4 className="font-semibold text-gray-700 mb-2">推薦理由</h4>
          <p className="text-gray-600">{notes.recommendation_reason}</p>
        </div>
      </div>
    </div>
  );
}
