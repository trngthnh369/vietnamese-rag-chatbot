import axios, { AxiosInstance, AxiosError } from 'axios';
import { LoginRequest, RegisterRequest, TokenResponse, User } from '@/types/user';
import { ChatRequest, ChatResponse, Conversation, Message } from '@/types/chat';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = this.getAccessToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor to handle token refresh
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest: any = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const refreshToken = this.getRefreshToken();
            if (refreshToken) {
              const response = await this.refreshAccessToken(refreshToken);
              this.setTokens(response.access_token, response.refresh_token);
              originalRequest.headers.Authorization = `Bearer ${response.access_token}`;
              return this.client(originalRequest);
            }
          } catch (refreshError) {
            this.clearTokens();
            window.location.href = '/login';
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );
  }

  // Token management
  private getAccessToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('access_token');
    }
    return null;
  }

  private getRefreshToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('refresh_token');
    }
    return null;
  }

  private setTokens(accessToken: string, refreshToken: string): void {
    if (typeof window !== 'undefined') {
      localStorage.setItem('access_token', accessToken);
      localStorage.setItem('refresh_token', refreshToken);
    }
  }

  private clearTokens(): void {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
    }
  }

  // Auth endpoints
  async register(data: RegisterRequest): Promise<User> {
    const response = await this.client.post<User>('/api/v1/auth/register', data);
    return response.data;
  }

  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await this.client.post<TokenResponse>('/api/v1/auth/login', data);
    this.setTokens(response.data.access_token, response.data.refresh_token);
    return response.data;
  }

  async refreshAccessToken(refreshToken: string): Promise<TokenResponse> {
    const response = await this.client.post<TokenResponse>('/api/v1/auth/refresh', null, {
      params: { refresh_token: refreshToken },
    });
    return response.data;
  }

  logout(): void {
    this.clearTokens();
  }

  // Chat endpoints
  async sendMessage(data: ChatRequest): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/api/v1/chat/chat', data);
    return response.data;
  }

  async getConversations(skip: number = 0, limit: number = 20): Promise<{ conversations: Conversation[]; total: number }> {
    const response = await this.client.get('/api/v1/chat/conversations', {
      params: { skip, limit },
    });
    return response.data;
  }

  async getConversation(id: number): Promise<Conversation> {
    const response = await this.client.get<Conversation>(`/api/v1/chat/conversations/${id}`);
    return response.data;
  }

  async createConversation(title?: string): Promise<Conversation> {
    const response = await this.client.post<Conversation>('/api/v1/chat/conversations', { title });
    return response.data;
  }

  async deleteConversation(id: number): Promise<void> {
    await this.client.delete(`/api/v1/chat/conversations/${id}`);
  }

  async getMessages(conversationId: number, skip: number = 0, limit: number = 50): Promise<Message[]> {
    const response = await this.client.get<Message[]>(
      `/api/v1/chat/conversations/${conversationId}/messages`,
      { params: { skip, limit } }
    );
    return response.data;
  }

  // Health check
  async healthCheck(): Promise<{ status: string; version: string }> {
    const response = await this.client.get('/health');
    return response.data;
  }
}

export const apiClient = new ApiClient();