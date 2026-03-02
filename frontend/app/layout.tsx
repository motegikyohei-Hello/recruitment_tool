import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RecruitAnalyzer - AI採用分析レポート",
  description: "履歴書・職務経歴書と求人票をAIで分析し、採用面談の準備資料を自動生成します。",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ja">
      <body className="antialiased min-h-screen bg-[#f8fafc]">
        {/* ヘッダー */}
        <header className="bg-white shadow-sm sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-2xl font-bold text-blue-600">
                  <a href="/">RecruitAnalyzer</a>
                </h1>
                <p className="text-sm text-gray-500">AI採用分析レポート</p>
              </div>
              <nav className="flex items-center gap-4">
                <a
                  href="/"
                  className="text-sm font-medium text-gray-600 hover:text-blue-600 transition-colors"
                >
                  新規分析
                </a>
                <a
                  href="/history"
                  className="text-sm font-medium text-gray-600 hover:text-blue-600 transition-colors"
                >
                  分析履歴
                </a>
              </nav>
            </div>
          </div>
        </header>

        {/* メインコンテンツ */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>

        {/* フッター */}
        <footer className="bg-white border-t border-gray-100 mt-auto">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <p className="text-center text-sm text-gray-400">
              RecruitAnalyzer - Powered by Claude AI
            </p>
          </div>
        </footer>
      </body>
    </html>
  );
}
