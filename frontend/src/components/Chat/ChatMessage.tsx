'use client';

import { Message } from '@/types/chat';
import { User, Bot } from 'lucide-react';
import { format } from 'date-fns';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4 animate-fade-in`}>
      <div className={`flex ${isUser ? 'flex-row-reverse' : 'flex-row'} max-w-[80%] space-x-3`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 ${isUser ? 'ml-3' : 'mr-3'}`}>
          <div
            className={`h-10 w-10 rounded-full flex items-center justify-center ${
              isUser
                ? 'bg-gradient-to-r from-primary-500 to-secondary-500'
                : 'bg-gradient-to-r from-gray-600 to-gray-700'
            }`}
          >
            {isUser ? (
              <User className="h-6 w-6 text-white" />
            ) : (
              <Bot className="h-6 w-6 text-white" />
            )}
          </div>
        </div>

        {/* Message content */}
        <div className="flex flex-col">
          <div
            className={`rounded-2xl px-4 py-3 ${
              isUser
                ? 'bg-gradient-to-r from-primary-500 to-secondary-500 text-white'
                : 'bg-gray-100 text-gray-900'
            }`}
          >
            {isUser ? (
              <p className="text-sm whitespace-pre-wrap break-words">{message.content}</p>
            ) : (
              <div className="prose prose-sm max-w-none prose-p:my-2 prose-ul:my-2 prose-ol:my-2">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              </div>
            )}
          </div>

          {/* Timestamp */}
          <span className={`text-xs text-gray-500 mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
            {format(new Date(message.created_at), 'HH:mm')}
          </span>

          {/* Metadata (for assistant messages) */}
          {!isUser && message.metadata && (
            <div className="mt-2 text-xs text-gray-500 space-y-1">
              {message.metadata.routing && (
                <div className="flex items-center space-x-1">
                  <span className="font-medium">Agent:</span>
                  <span className="bg-blue-100 text-blue-800 px-2 py-0.5 rounded">
                    {message.metadata.routing}
                  </span>
                </div>
              )}
              {message.metadata.sources && (
                <div className="flex items-center space-x-1">
                  <span className="font-medium">Nguồn:</span>
                  <span className="bg-green-100 text-green-800 px-2 py-0.5 rounded">
                    {message.metadata.sources.join(', ')}
                  </span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}