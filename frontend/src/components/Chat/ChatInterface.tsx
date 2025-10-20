'use client';

import { useEffect, useRef } from 'react';
import { useChat } from '@/hooks/useChat';
import { Conversation } from '@/types/chat';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import ChatSidebar from './ChatSidebar';
import { Sparkles, MessageSquarePlus } from 'lucide-react';
import Loading from '../Common/Loading';

export default function ChatInterface() {
  const { 
    currentConversation, 
    messages, 
    isSending, 
    sendMessage, 
    fetchConversation,
    setCurrentConversation,
    createConversation
  } = useChat();

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSelectConversation = async (conversation: Conversation) => {
    setCurrentConversation(conversation);
    await fetchConversation(conversation.id);
  };

  const handleSendMessage = async (message: string) => {
    try {
      await sendMessage({
        message,
        conversation_id: currentConversation?.id,
      });
    } catch (error) {
      console.error('Failed to send message:', error);
    }
  };

  const handleStartNewChat = async () => {
    try {
      const newConversation = await createConversation('Cuộc trò chuyện mới');
      setCurrentConversation(newConversation);
    } catch (error) {
      console.error('Failed to create conversation:', error);
    }
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <ChatSidebar
        onSelectConversation={handleSelectConversation}
        currentConversationId={currentConversation?.id}
      />

      {/* Main chat area */}
      <div className="flex-1 flex flex-col">
        {currentConversation ? (
          <>
            {/* Chat header */}
            <div className="bg-white border-b border-gray-200 px-6 py-4">
              <div className="max-w-4xl mx-auto">
                <h1 className="text-xl font-semibold text-gray-900">
                  {currentConversation.title}
                </h1>
                <p className="text-sm text-gray-500 mt-1">
                  Trò chuyện với AI Assistant
                </p>
              </div>
            </div>

            {/* Messages area */}
            <div className="flex-1 overflow-y-auto px-6 py-6">
              <div className="max-w-4xl mx-auto space-y-6">
                {messages.length === 0 ? (
                  <div className="flex flex-col items-center justify-center h-full text-center py-12">
                    <div className="bg-gradient-to-r from-primary-100 to-secondary-100 p-6 rounded-full mb-6">
                      <Sparkles className="h-16 w-16 text-primary-600" />
                    </div>
                    <h2 className="text-2xl font-bold text-gray-900 mb-2">
                      Bắt đầu cuộc trò chuyện
                    </h2>
                    <p className="text-gray-600 max-w-md mb-6">
                      Tôi có thể giúp bạn tìm hiểu về sản phẩm, giá cả, địa chỉ cửa hàng và nhiều thông tin khác.
                    </p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
                      {quickQuestions.map((question, index) => (
                        <button
                          key={index}
                          onClick={() => handleSendMessage(question)}
                          className="px-4 py-3 bg-white border border-gray-200 rounded-lg text-sm text-left hover:border-primary-300 hover:bg-primary-50 transition-all"
                        >
                          {question}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <>
                    {messages.map((message) => (
                      <ChatMessage key={message.id} message={message} />
                    ))}
                    
                    {isSending && (
                      <div className="flex justify-start mb-4">
                        <div className="flex items-center space-x-3 max-w-[80%]">
                          <div className="flex-shrink-0">
                            <div className="h-10 w-10 rounded-full bg-gradient-to-r from-gray-600 to-gray-700 flex items-center justify-center">
                              <Sparkles className="h-6 w-6 text-white animate-pulse" />
                            </div>
                          </div>
                          <div className="bg-gray-100 rounded-2xl px-4 py-3">
                            <Loading size="sm" text="Đang suy nghĩ..." />
                          </div>
                        </div>
                      </div>
                    )}
                    
                    <div ref={messagesEndRef} />
                  </>
                )}
              </div>
            </div>

            {/* Input area */}
            <ChatInput
              onSend={handleSendMessage}
              disabled={isSending}
              placeholder="Hỏi tôi bất cứ điều gì..."
            />
          </>
        ) : (
          // Welcome screen
          <div className="flex-1 flex items-center justify-center px-6">
            <div className="text-center max-w-lg">
              <div className="bg-gradient-to-r from-primary-100 to-secondary-100 p-8 rounded-full inline-flex mb-6">
                <MessageSquarePlus className="h-20 w-20 text-primary-600" />
              </div>
              <h1 className="text-3xl font-bold text-gray-900 mb-4">
                Chào mừng đến với AI Chatbot
              </h1>
              <p className="text-gray-600 mb-8">
                Bắt đầu một cuộc trò chuyện mới hoặc chọn một cuộc trò chuyện từ danh sách bên trái.
              </p>
              <button
                onClick={handleStartNewChat}
                className="inline-flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-primary-500 to-secondary-500 text-white rounded-xl hover:from-primary-600 hover:to-secondary-600 transition-all transform hover:scale-105"
              >
                <MessageSquarePlus className="h-5 w-5" />
                <span>Bắt đầu cuộc trò chuyện mới</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

const quickQuestions = [
  '📱 Nokia 3210 4G có giá bao nhiêu?',
  '🏪 Cửa hàng có ở đâu?',
  '⏰ Giờ mở cửa của cửa hàng?',
  '💰 Samsung Galaxy A05s giá bao nhiêu?',
];