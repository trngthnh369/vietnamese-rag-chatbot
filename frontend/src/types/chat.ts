export interface Message {
    id: number;
    conversation_id: number;
    role: 'user' | 'assistant';
    content: string;
    metadata?: Record<string, any>;
    created_at: string;
  }
  
  export interface Conversation {
    id: number;
    user_id: number;
    title: string;
    created_at: string;
    updated_at: string;
    messages: Message[];
  }
  
  export interface ChatRequest {
    message: string;
    conversation_id?: number;
    stream?: boolean;
  }
  
  export interface ChatResponse {
    message: string;
    conversation_id: number;
    metadata?: Record<string, any>;
  }