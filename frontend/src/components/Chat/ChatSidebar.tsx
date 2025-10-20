'use client';

import { useEffect, useState } from 'react';
import { useChat } from '@/hooks/useChat';
import { Conversation } from '@/types/chat';
import { Plus, MessageSquare, Trash2, ChevronLeft, ChevronRight } from 'lucide-react';
import { format } from 'date-fns';
import { vi } from 'date-fns/locale';

interface ChatSidebarProps {
  onSelectConversation: (conversation: Conversation) => void;
  currentConversationId?: number;
}

export default function ChatSidebar({ onSelectConversation, currentConversationId }: ChatSidebarProps) {
  const { conversations, fetchConversations, createConversation, deleteConversation, isLoading } = useChat();
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  const handleCreateNew = async () => {
    try {
      const newConversation = await createConversation('Cuộc trò chuyện mới');
      onSelectConversation(newConversation);
    } catch (error) {
      console.error('Failed to create conversation:', error);
    }
  };

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    
    if (confirm('Bạn có chắc chắn muốn xóa cuộc trò chuyện này?')) {
      setDeletingId(id);
      try {
        await deleteConversation(id);
      } catch (error) {
        console.error('Failed to delete conversation:', error);
      } finally {
        setDeletingId(null);
      }
    }
  };

  if (isCollapsed) {
    return (
      <div className="w-16 bg-white border-r border-gray-200 flex flex-col items-center py-4 space-y-4">
        <button
          onClick={() => setIsCollapsed(false)}
          className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
          title="Mở rộng"
        >
          <ChevronRight className="h-5 w-5" />
        </button>
        
        <button
          onClick={handleCreateNew}
          className="p-2 text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
          title="Cuộc trò chuyện mới"
        >
          <Plus className="h-5 w-5" />
        </button>

        <div className="flex-1 w-full space-y-2">
          {conversations.slice(0, 5).map((conv) => (
            <button
              key={conv.id}
              onClick={() => onSelectConversation(conv)}
              className={`w-full p-2 rounded-lg transition-colors ${
                currentConversationId === conv.id
                  ? 'bg-primary-100 text-primary-700'
                  : 'text-gray-600 hover:bg-gray-100'
              }`}
              title={conv.title}
            >
              <MessageSquare className="h-5 w-5" />
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="w-80 bg-white border-r border-gray-200 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Cuộc trò chuyện</h2>
          <button
            onClick={() => setIsCollapsed(true)}
            className="p-1.5 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors"
            title="Thu gọn"
          >
            <ChevronLeft className="h-5 w-5" />
          </button>
        </div>
        
        <button
          onClick={handleCreateNew}
          disabled={isLoading}
          className="w-full flex items-center justify-center space-x-2 px-4 py-2.5 bg-gradient-to-r from-primary-500 to-secondary-500 text-white rounded-lg hover:from-primary-600 hover:to-secondary-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        >
          <Plus className="h-5 w-5" />
          <span>Cuộc trò chuyện mới</span>
        </button>
      </div>

      {/* Conversations list */}
      <div className="flex-1 overflow-y-auto">
        {isLoading && conversations.length === 0 ? (
          <div className="flex items-center justify-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : conversations.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-32 text-gray-500">
            <MessageSquare className="h-12 w-12 mb-2 opacity-50" />
            <p className="text-sm">Chưa có cuộc trò chuyện nào</p>
          </div>
        ) : (
          <div className="p-2 space-y-1">
            {conversations.map((conversation) => (
              <button
                key={conversation.id}
                onClick={() => onSelectConversation(conversation)}
                className={`w-full group flex items-start space-x-3 p-3 rounded-lg transition-all ${
                  currentConversationId === conversation.id
                    ? 'bg-gradient-to-r from-primary-50 to-secondary-50 border border-primary-200'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className="flex-shrink-0 mt-0.5">
                  <div
                    className={`h-8 w-8 rounded-lg flex items-center justify-center ${
                      currentConversationId === conversation.id
                        ? 'bg-gradient-to-r from-primary-500 to-secondary-500'
                        : 'bg-gray-200'
                    }`}
                  >
                    <MessageSquare
                      className={`h-4 w-4 ${
                        currentConversationId === conversation.id ? 'text-white' : 'text-gray-600'
                      }`}
                    />
                  </div>
                </div>

                <div className="flex-1 min-w-0 text-left">
                  <p
                    className={`text-sm font-medium truncate ${
                      currentConversationId === conversation.id ? 'text-primary-900' : 'text-gray-900'
                    }`}
                  >
                    {conversation.title}
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {format(new Date(conversation.updated_at), 'dd/MM/yyyy HH:mm', { locale: vi })}
                  </p>
                </div>

                <button
                  onClick={(e) => handleDelete(conversation.id, e)}
                  disabled={deletingId === conversation.id}
                  className="flex-shrink-0 opacity-0 group-hover:opacity-100 p-1.5 text-red-500 hover:bg-red-50 rounded transition-all disabled:opacity-50"
                  title="Xóa"
                >
                  {deletingId === conversation.id ? (
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-red-500 border-t-transparent"></div>
                  ) : (
                    <Trash2 className="h-4 w-4" />
                  )}
                </button>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200">
        <div className="text-xs text-gray-500 text-center">
          <p>{conversations.length} cuộc trò chuyện</p>
        </div>
      </div>
    </div>
  );
}