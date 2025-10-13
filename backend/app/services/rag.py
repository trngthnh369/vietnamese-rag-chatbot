import google.generativeai as genai
from typing import List, Dict, Any
import logging
import requests
from app.config import settings
from app.services import get_vector_store

logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)


class RAGService:
    """RAG (Retrieval-Augmented Generation) Service"""
    
    def __init__(self):
        """Initialize RAG service"""
        self.vector_store = get_vector_store()
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.shop_info = self._load_shop_information()
    
    def _load_shop_information(self) -> List[Dict[str, Any]]:
        """Load shop information"""
        return [
            {
                "address": "89 Đ. Tam Trinh, Mai Động, Hoàng Mai, Hà Nội 100000, Vietnam",
                "maps_url": "https://maps.app.goo.gl/SitTbiYwUpu8jpeRA",
                "opening_hours": "8:30 AM–9:30 PM",
                "phone": "+84 24 1234 5678",
                "services": ["Tư vấn sản phẩm", "Hỗ trợ bảo hành", "Hỗ trợ kỹ thuật"]
            },
            {
                "address": "27A Nguyễn Công Trứ, Phạm Đình Hổ, Hai Bà Trưng, Hà Nội 100000, Vietnam",
                "maps_url": "https://maps.app.goo.gl/3L7iSHpbHawsEaTx9",
                "opening_hours": "8:30 AM–9:30 PM",
                "phone": "+84 24 1234 5679",
                "services": ["Tư vấn sản phẩm", "Hỗ trợ bảo hành", "Dịch vụ sửa chữa"]
            },
            {
                "address": "392 Đ. Trương Định, Tương Mai, Hoàng Mai, Hà Nội, Vietnam",
                "maps_url": "https://maps.app.goo.gl/torAE2bHddW6nMPq9",
                "opening_hours": "8:30 AM–9:30 PM",
                "phone": "+84 24 1234 5680",
                "services": ["Tư vấn sản phẩm", "Giao hàng nhanh", "Hỗ trợ cài đặt"]
            }
        ]
    
    def retrieve_product_information(self, query: str, n_results: int = 5) -> str:
        """
        Retrieve product information from vector store
        
        Args:
            query: Search query
            n_results: Number of results to retrieve
            
        Returns:
            Formatted context string
        """
        try:
            results = self.vector_store.search(query, n_results=n_results)
            
            if not results:
                return "Không tìm thấy thông tin sản phẩm phù hợp."
            
            context = "Thông tin sản phẩm:\n\n"
            for i, result in enumerate(results, 1):
                metadata = result['metadata']
                context += f"{i}. {metadata.get('title', 'N/A')}\n"
                context += f"   Giá: {metadata.get('current_price', 'N/A')}\n"
                
                if 'product_specs' in metadata:
                    specs = metadata['product_specs'][:200]  # Limit length
                    context += f"   Thông số: {specs}...\n"
                
                context += "\n"
            
            return context
        except Exception as e:
            logger.error(f"Error retrieving product information: {e}")
            return "Lỗi khi truy xuất thông tin sản phẩm."
    
    def retrieve_shop_information(self) -> str:
        """
        Retrieve shop information
        
        Returns:
            Formatted shop information string
        """
        context = "Thông tin cửa hàng:\n\n"
        
        for i, shop in enumerate(self.shop_info, 1):
            context += f"{i}. Địa chỉ: {shop['address']}\n"
            context += f"   Giờ mở cửa: {shop['opening_hours']}\n"
            context += f"   Điện thoại: {shop['phone']}\n"
            context += f"   Dịch vụ: {', '.join(shop['services'])}\n"
            context += f"   Bản đồ: {shop['maps_url']}\n\n"
        
        return context
    
    def search_internet(self, query: str, num_results: int = 3) -> str:
        """
        Search the internet using SerpAPI
        
        Args:
            query: Search query
            num_results: Number of results to retrieve
            
        Returns:
            Formatted search results string
        """
        if not settings.SERPAPI_API_KEY:
            return "Tính năng tìm kiếm internet chưa được cấu hình."
        
        try:
            url = "https://serpapi.com/search"
            params = {
                "q": query,
                "api_key": settings.SERPAPI_API_KEY,
                "engine": "google",
                "num": num_results,
                "hl": "vi",
                "gl": "vn"
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                search_results = "Kết quả tìm kiếm internet:\n\n"
                organic_results = data.get('organic_results', [])
                
                for i, result in enumerate(organic_results[:num_results], 1):
                    title = result.get('title', 'Không có tiêu đề')
                    snippet = result.get('snippet', 'Không có mô tả')
                    link = result.get('link', '')
                    
                    search_results += f"{i}. {title}\n"
                    search_results += f"   {snippet}\n"
                    search_results += f"   Nguồn: {link}\n\n"
                
                # Include answer box if available
                answer_box = data.get('answer_box', {})
                if answer_box:
                    answer = answer_box.get('answer', '')
                    if answer:
                        search_results = f"Câu trả lời nhanh: {answer}\n\n" + search_results
                
                return search_results if organic_results else "Không tìm thấy kết quả phù hợp trên internet."
            else:
                return f"Lỗi tìm kiếm internet (mã lỗi: {response.status_code})"
        
        except Exception as e:
            logger.error(f"Error in internet search: {e}")
            return "Không thể thực hiện tìm kiếm internet."
    
    def generate_response(self, 
                         query: str, 
                         context: str, 
                         instruction: str,
                         language: str = "vi") -> str:
        """
        Generate response using Gemini
        
        Args:
            query: User query
            context: Retrieved context
            instruction: System instruction
            language: Response language
            
        Returns:
            Generated response
        """
        try:
            prompt = f"""
{instruction}

Ngôn ngữ phản hồi: {language}

Câu hỏi của người dùng: {query}

Thông tin tham khảo:
{context}

Hãy trả lời câu hỏi của người dùng dựa trên thông tin tham khảo trên một cách chính xác và hữu ích.
Nếu không có thông tin phù hợp, hãy thông báo lịch sự và đưa ra gợi ý hữu ích.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Xin lỗi, tôi gặp lỗi khi tạo phản hồi. Vui lòng thử lại."


def get_rag_service() -> RAGService:
    """Get RAG service instance"""
    return RAGService()