import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import '../styles/globals.css';

const inter = Inter({ subsets: ['latin', 'vietnamese'] });

export const metadata: Metadata = {
  title: 'AI Chatbot - Vietnamese RAG Assistant',
  description: 'Trợ lý ảo thông minh với RAG và LangGraph',
  keywords: 'AI, Chatbot, RAG, Vietnamese, LangGraph, Gemini',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="vi">
      <body className={inter.className}>
        {children}
      </body>
    </html>
  );
}