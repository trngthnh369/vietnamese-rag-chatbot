import { create } from 'zustand';
import { apiClient } from '@/lib/api';
import { Conversation, Message, ChatRequest } from '@/types/chat';

interface ChatState {
  conversations: Conversation[];
  currentConversation: Conversation | null;
  messages: Message[];
  isLoading: boolean;
  isSending: boolean;
  error: string | null;
  
  fetchConversations: () => Promise<void>;
  fetchConversation: (id: number) => Promise<void>;
  createConversation: (title?: string) => Promise<Conversation>;
  deleteConversation: (id: number) => Promise<void>;
  sendMessage: (request: ChatRequest) => Promise<void>;
  setCurrentConversation: (conversation: Conversation | null) => void;
  clearError: () => void;
}

export const useChat = create<ChatState>((set, get) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  isLoading: false,
  isSending: false,
  error: null,

  fetchConversations: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await apiClient.getConversations();
      set({ conversations: data.conversations, isLoading: false });
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Không thể tải danh sách cuộc trò chuyện';
      set({ error: errorMessage, isLoading: false });
    }
  },

  fetchConversation: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      const conversation = await apiClient.getConversation(id);
      set({ 
        currentConversation: conversation,
        messages: conversation.messages || [],
        isLoading: false 
      });
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Không thể tải cuộc trò chuyện';
      set({ error: errorMessage, isLoading: false });
    }
  },

  createConversation: async (title?: string) => {
    set({ isLoading: true, error: null });
    try {
      const conversation = await apiClient.createConversation(title);
      set((state) => ({
        conversations: [conversation, ...state.conversations],
        currentConversation: conversation,
        messages: [],
        isLoading: false
      }));
      return conversation;
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Không thể tạo cuộc trò chuyện';
      set({ error: errorMessage, isLoading: false });
      throw error;
    }
  },

  deleteConversation: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      await apiClient.deleteConversation(id);
      set((state) => ({
        conversations: state.conversations.filter((c) => c.id !== id),
        currentConversation: state.currentConversation?.id === id ? null : state.currentConversation,
        messages: state.currentConversation?.id === id ? [] : state.messages,
        isLoading: false
      }));
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Không thể xóa cuộc trò chuyện';
      set({ error: errorMessage, isLoading: false });
    }
  },

  sendMessage: async (request: ChatRequest) => {
    set({ isSending: true, error: null });
    
    // Optimistically add user message
    const tempUserMessage: Message = {
      id: Date.now(),
      conversation_id: request.conversation_id || 0,
      role: 'user',
      content: request.message,
      created_at: new Date().toISOString(),
    };
    
    set((state) => ({
      messages: [...state.messages, tempUserMessage]
    }));
    
    try {
      const response = await apiClient.sendMessage(request);
      
      // Add assistant message
      const assistantMessage: Message = {
        id: Date.now() + 1,
        conversation_id: response.conversation_id,
        role: 'assistant',
        content: response.message,
        metadata: response.metadata,
        created_at: new Date().toISOString(),
      };
      
      set((state) => ({
        messages: [...state.messages, assistantMessage],
        isSending: false,
        currentConversation: state.currentConversation 
          ? { ...state.currentConversation, id: response.conversation_id }
          : null
      }));
      
      // Refresh conversations list
      get().fetchConversations();
    } catch (error: any) {
      // Remove optimistic user message on error
      set((state) => ({
        messages: state.messages.filter((m) => m.id !== tempUserMessage.id),
        error: error.response?.data?.detail || 'Không thể gửi tin nhắn',
        isSending: false
      }));
    }
  },

  setCurrentConversation: (conversation: Conversation | null) => {
    set({ 
      currentConversation: conversation,
      messages: conversation?.messages || []
    });
  },

  clearError: () => set({ error: null }),
}));