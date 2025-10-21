'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import { MessageSquare, Zap, Shield, Globe } from 'lucide-react';
import Link from 'next/link';

export default function HomePage() {
  const { isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (isAuthenticated) {
      router.push('/chat');
    }
  }, [isAuthenticated, router]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-secondary-50">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <div className="text-center">
            <div className="inline-flex items-center justify-center p-4 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-full mb-8">
              <MessageSquare className="h-16 w-16 text-white" />
            </div>
            
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
              <span className="bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
                AI Chatbot
              </span>
              <br />
              Trợ lý ảo thông minh
            </h1>
            
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-12">
              Hỗ trợ tìm kiếm thông tin sản phẩm, giá cả, địa chỉ cửa hàng với công nghệ 
              RAG và LangGraph tiên tiến
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
              <Link
                href="/register"
                className="inline-flex items-center px-8 py-4 bg-gradient-to-r from-primary-500 to-secondary-500 text-white text-lg font-medium rounded-xl hover:from-primary-600 hover:to-secondary-600 transition-all transform hover:scale-105 shadow-lg"
              >
                Bắt đầu miễn phí
              </Link>
              <Link
                href="/login"
                className="inline-flex items-center px-8 py-4 bg-white text-gray-900 text-lg font-medium rounded-xl hover:bg-gray-50 transition-all border-2 border-gray-200"
              >
                Đăng nhập
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
            Tính năng nổi bật
          </h2>
          <p className="text-lg text-gray-600">
            Công nghệ AI tiên tiến mang đến trải nghiệm tốt nhất
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div
              key={index}
              className="bg-white p-8 rounded-2xl shadow-lg hover:shadow-xl transition-all transform hover:-translate-y-2"
            >
              <div className="inline-flex p-4 bg-gradient-to-r from-primary-100 to-secondary-100 rounded-xl mb-6">
                {feature.icon}
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-3">
                {feature.title}
              </h3>
              <p className="text-gray-600">
                {feature.description}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* CTA Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <div className="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-3xl p-12 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            Sẵn sàng trải nghiệm?
          </h2>
          <p className="text-xl text-white/90 mb-8">
            Đăng ký ngay để bắt đầu sử dụng AI Chatbot miễn phí
          </p>
          <Link
            href="/register"
            className="inline-flex items-center px-8 py-4 bg-white text-primary-600 text-lg font-medium rounded-xl hover:bg-gray-100 transition-all transform hover:scale-105"
          >
            Đăng ký miễn phí
          </Link>
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-gray-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-gray-600">
            © 2025 AI Chatbot. Powered by LangGraph & Gemini.
          </p>
        </div>
      </footer>
    </div>
  );
}

const features = [
  {
    icon: <Zap className="h-8 w-8 text-primary-600" />,
    title: 'Trả lời nhanh chóng',
    description: 'Sử dụng RAG để truy xuất thông tin chính xác và phản hồi tức thì',
  },
  {
    icon: <Shield className="h-8 w-8 text-primary-600" />,
    title: 'Bảo mật cao',
    description: 'Dữ liệu được mã hóa và bảo vệ với các biện pháp an ninh hiện đại',
  },
  {
    icon: <Globe className="h-8 w-8 text-primary-600" />,
    title: 'Hỗ trợ tiếng Việt',
    description: 'Tối ưu hóa cho ngôn ngữ tiếng Việt với embeddings chuyên biệt',
  },
];