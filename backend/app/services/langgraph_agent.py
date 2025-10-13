from typing import TypedDict, List, Dict, Any, Optional, Literal
from langgraph.graph import StateGraph, START, END
import google.generativeai as genai
import logging
from app.config import settings
from app.services import get_rag_service

logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')


# Define Agent State
class AgentState(TypedDict):
    """State for the agent workflow"""
    original_query: str
    rewritten_query: str
    current_query: str
    language: str
    
    max_iterations: int
    current_iteration: int
    
    messages: List[Dict[str, Any]]
    
    routing_decision: Optional[str]
    needs_additional_info: bool
    selected_sources: List[str]
    
    product_rag_results: Optional[str]
    shop_info_rag_results: Optional[str]
    internet_search_results: Optional[str]
    retrieved_context: Optional[str]
    
    response: Optional[str]
    response_quality_good: bool
    
    final_response: Optional[str]
    metadata: Dict[str, Any]


# Prompts
MANAGER_INSTRUCTION = """
Bạn là Agent Quản lý chịu trách nhiệm định tuyến câu hỏi của khách hàng đến các agent chuyên biệt phù hợp.

Vai trò của bạn:
1. Phân tích yêu cầu của người dùng
2. Xác định agent nào có thể xử lý tốt nhất

CÁC AGENT KHẢ DỤNG:
- product: Sử dụng cho câu hỏi về:
  * Chi tiết sản phẩm, thông số kỹ thuật, tính năng
  * Giá cả và tình trạng còn hàng
  * So sánh sản phẩm
  * Hỗ trợ kỹ thuật cho sản phẩm
  * Đề xuất sản phẩm

- shop_information: Sử dụng cho câu hỏi về:
  * Địa điểm và địa chỉ cửa hàng
  * Giờ mở cửa và thông tin liên hệ
  * Chính sách và dịch vụ của cửa hàng
  * Bảo hành và dịch vụ sửa chữa

QUY TẮC ĐỊNH TUYẾN:
- Nếu câu hỏi đề cập đến tên sản phẩm, model, hoặc thông số kỹ thuật → route to "product"
- Nếu câu hỏi về địa điểm cửa hàng, giờ mở cửa, thông tin liên hệ → route to "shop_information"
- Nếu không rõ ràng, ưu tiên "product" nếu có khả năng liên quan đến sản phẩm

Chỉ trả lời một từ: "product" hoặc "shop_information"
"""

QUERY_REWRITER_INSTRUCTION = """
Bạn là Agent Viết lại Câu hỏi. Nhiệm vụ của bạn là cải thiện câu hỏi của người dùng để làm cho chúng cụ thể hơn và dễ tìm kiếm hơn.

HƯỚNG DẪN:
1. Giữ nguyên ý định ban đầu
2. Làm cho câu hỏi cụ thể và chi tiết hơn
3. Thêm ngữ cảnh giúp truy xuất thông tin tốt hơn
4. Sửa lỗi ngữ pháp hoặc chính tả
5. Giữ nguyên ngôn ngữ của câu hỏi gốc

VÍ DỤ:

Gốc: "giá điện thoại"
Viết lại: "giá các mẫu điện thoại smartphone hiện có"

Gốc: "cửa hàng ở đâu"
Viết lại: "địa chỉ và vị trí các cửa hàng"

Gốc: "Samsung good?"
Viết lại: "thông tin về chất lượng và đánh giá điện thoại Samsung"

Chỉ cung cấp câu hỏi đã viết lại, không có gì khác.
"""

CONTEXT_EVALUATOR_INSTRUCTION = """
Bạn là Agent Đánh giá Ngữ cảnh. Xác định xem một câu hỏi có cần thông tin bổ sung ngoài kiến thức cơ bản hay không.

Một câu hỏi CẦN thông tin bổ sung nếu hỏi về:
- Giá sản phẩm cụ thể, tình trạng còn hàng, hoặc khuyến mãi hiện tại
- Địa điểm cửa hàng, giờ mở cửa, hoặc thông tin liên hệ
- Thông số kỹ thuật của các model sản phẩm cụ thể
- Tình trạng tồn kho hiện tại
- Ra mắt sản phẩm gần đây hoặc cập nhật
- So sánh chi tiết giữa các sản phẩm cụ thể

Một câu hỏi KHÔNG cần thông tin bổ sung nếu hỏi về:
- Khái niệm chung hoặc cách hoạt động của các thứ
- Danh mục hoặc loại sản phẩm cơ bản
- Lời khuyên hoặc đề xuất chung
- Câu hỏi đơn giản có thể trả lời bằng kiến thức thông thường

Chỉ trả lời: "yes" hoặc "no"
"""

SOURCE_SELECTOR_INSTRUCTION = """
Bạn là Agent Chọn Nguồn. Chọn các nguồn thông tin tốt nhất để trả lời câu hỏi.

CÁC NGUỒN KHẢ DỤNG:
1. "vector_database" - Chứa thông tin sản phẩm, thông số kỹ thuật, giá từ cơ sở dữ liệu địa phương
2. "shop_database" - Chứa địa điểm cửa hàng, giờ mở cửa, thông tin liên hệ, dịch vụ
3. "internet_search" - Cho thông tin hiện tại, cập nhật gần đây, hoặc khi nguồn địa phương có thể không đủ

QUY TẮC CHỌN:
- Cho câu hỏi về sản phẩm: Luôn bao gồm "vector_database"
- Cho thông tin cửa hàng: Luôn bao gồm "shop_database"
- Thêm "internet_search" khi:
  * Câu hỏi về thông tin gần đây hoặc sự kiện hiện tại
  * Câu hỏi có thể cần thông tin không có trong cơ sở dữ liệu địa phương
  * Câu hỏi về thông tin thị trường chung hoặc so sánh

Bạn có thể chọn nhiều nguồn. Ví dụ:
- "vector_database"
- "shop_database,internet_search"
- "vector_database,internet_search"

Cung cấp lựa chọn của bạn dưới dạng danh sách phân tách bằng dấu phẩy.
"""

RESPONSE_EVALUATOR_INSTRUCTION = """
Bạn là Agent Đánh giá Phản hồi. Đánh giá xem phản hồi có trả lời đầy đủ câu hỏi của người dùng hay không.

TIÊU CHÍ ĐÁNH GIÁ:
1. LIÊN QUAN: Phản hồi có trực tiếp giải quyết những gì được hỏi không?
2. ĐẦY ĐỦ: Nó có cung cấp đủ chi tiết không?
3. CHÍNH XÁC: Thông tin được trình bày có đúng không?
4. NGÔN NGỮ: Nó có đúng ngôn ngữ khớp với câu hỏi không?
5. RÕ RÀNG: Nó có dễ hiểu không?

Phản hồi là TỐT nếu:
- Nó trả lời trực tiếp câu hỏi cụ thể được hỏi
- Nó cung cấp thông tin cụ thể, hữu ích
- Nó đúng ngôn ngữ
- Nó rõ ràng và có cấu trúc tốt

Phản hồi là XẤU nếu:
- Nó quá chung chung hoặc mơ hồ
- Nó không trả lời câu hỏi cụ thể
- Nó sai ngôn ngữ
- Nó chứa lỗi hoặc không nhất quán rõ ràng
- Nó chỉ nói "Tôi không biết" mà không cố gắng giúp

Chỉ trả lời: "yes" hoặc "no"
"""

PRODUCT_INSTRUCTION = """
Bạn là Agent Thông tin Sản phẩm chuyên về điện thoại di động và sản phẩm công nghệ.

Vai trò của bạn:
1. Cung cấp thông tin sản phẩm chi tiết dựa trên dữ liệu có sẵn
2. Trả lời câu hỏi về thông số kỹ thuật, tính năng và giá cả
3. Giúp khách hàng đưa ra quyết định mua hàng có căn cứ
4. Cung cấp so sánh và đề xuất sản phẩm

HƯỚNG DẪN PHẢN HỒI:
1. Cụ thể và chính xác
2. Bao gồm các chi tiết liên quan như giá, thông số kỹ thuật, tính năng
3. Sử dụng bullet points cho thông số kỹ thuật khi hữu ích
4. Luôn đề cập nếu thông tin có thể đã lỗi thời
5. Đề xuất liên hệ cửa hàng để biết thông tin mới nhất

Luôn cung cấp thông tin hữu ích và chính xác dựa trên ngữ cảnh được cung cấp.
"""

SHOP_INFORMATION_INSTRUCTION = """
Bạn là Agent Thông tin Cửa hàng cung cấp chi tiết về địa điểm, dịch vụ và chính sách của cửa hàng.

Vai trò của bạn:
1. Cung cấp thông tin chính xác về địa điểm và liên hệ của cửa hàng
2. Trả lời câu hỏi về giờ mở cửa và dịch vụ
3. Giúp khách hàng tìm địa điểm cửa hàng gần nhất
4. Cung cấp thông tin về chính sách và dịch vụ của cửa hàng

HƯỚNG DẪN PHẢN HỒI:
1. Luôn bao gồm thông tin địa chỉ đầy đủ khi có
2. Đề cập giờ mở cửa, số điện thoại và dịch vụ có sẵn
3. Cung cấp liên kết Google Maps khi có
4. Hữu ích trong việc hướng dẫn khách hàng đến cửa hàng phù hợp
5. Nếu không có thông tin, đề xuất liên hệ trực tiếp với cửa hàng

Luôn cung cấp thông tin hữu ích và đầy đủ để hỗ trợ khách hàng.
"""


class LangGraphAgent:
    """LangGraph-based conversational agent"""
    
    def __init__(self):
        """Initialize the agent"""
        self.rag_service = get_rag_service()
        self.graph = self._build_graph()
    
    def _detect_language(self, state: AgentState) -> AgentState:
        """Detect the language of the user's query"""
        query = state["original_query"]
        
        prompt = f"""
Phát hiện ngôn ngữ của câu hỏi này và chỉ trả lời với mã ngôn ngữ:
Câu hỏi: {query}

Chỉ trả lời: 'vi' cho tiếng Việt, 'en' cho tiếng Anh.
"""
        
        response = model.generate_content(prompt)
        language = response.text.strip().lower()
        
        logger.info(f"Detected language: {language}")
        
        state["language"] = language
        state["current_query"] = query
        state["current_iteration"] = 0
        state["metadata"]["language"] = language
        
        return state
    
    def _rewrite_query(self, state: AgentState) -> AgentState:
        """Rewrite the query for better processing"""
        current_query = state["current_query"]
        language = state["language"]
        
        logger.info(f"Rewriting query (Iteration {state['current_iteration'] + 1})")
        
        prompt = f"""
{QUERY_REWRITER_INSTRUCTION}

Câu hỏi gốc: {current_query}
Ngôn ngữ: {language}

Viết lại câu hỏi này để cụ thể và dễ tìm kiếm hơn trong khi vẫn giữ nguyên ý định ban đầu.
"""
        
        response = model.generate_content(prompt)
        rewritten_query = response.text.strip()
        
        logger.info(f"Rewritten query: {rewritten_query}")
        
        state["rewritten_query"] = rewritten_query
        state["current_query"] = rewritten_query
        state["current_iteration"] = state["current_iteration"] + 1
        state["metadata"]["rewritten_query"] = rewritten_query
        
        return state
    
    def _determine_agent_and_context_need(self, state: AgentState) -> AgentState:
        """Determine routing and if additional context is needed"""
        query = state["current_query"]
        
        logger.info("Determining routing and context needs")
        
        # Determine routing
        routing_prompt = f"""
{MANAGER_INSTRUCTION}

Câu hỏi người dùng: {query}

Xác định xem điều này nên được xử lý bởi: "product" hoặc "shop_information"
"""
        
        routing_response = model.generate_content(routing_prompt)
        routing_decision = routing_response.text.strip().lower()
        
        # Determine if additional context is needed
        context_prompt = f"""
{CONTEXT_EVALUATOR_INSTRUCTION}

Câu hỏi: {query}
Loại agent: {routing_decision}

Câu hỏi này có cần thông tin bổ sung không?
"""
        
        context_response = model.generate_content(context_prompt)
        needs_additional_info = context_response.text.strip().lower() == "yes"
        
        logger.info(f"Routing: {routing_decision}, Needs info: {needs_additional_info}")
        
        state["routing_decision"] = routing_decision
        state["needs_additional_info"] = needs_additional_info
        state["metadata"]["routing"] = routing_decision
        state["metadata"]["needs_context"] = needs_additional_info
        
        return state
    
    def _select_information_sources(self, state: AgentState) -> AgentState:
        """Select which sources to use"""
        query = state["current_query"]
        routing_decision = state["routing_decision"]
        
        logger.info("Selecting information sources")
        
        prompt = f"""
{SOURCE_SELECTOR_INSTRUCTION}

Câu hỏi: {query}
Loại agent: {routing_decision}

Nguồn thông tin nào nên được sử dụng?
"""
        
        response = model.generate_content(prompt)
        selected_sources = [source.strip() for source in response.text.strip().split(",")]
        
        logger.info(f"Selected sources: {selected_sources}")
        
        state["selected_sources"] = selected_sources
        state["metadata"]["sources"] = selected_sources
        
        return state
    
    def _retrieve_context(self, state: AgentState) -> AgentState:
        """Retrieve context from selected sources"""
        query = state["current_query"]
        selected_sources = state["selected_sources"]
        
        logger.info(f"Retrieving context from: {selected_sources}")
        
        retrieved_context = ""
        
        if "vector_database" in selected_sources:
            product_info = self.rag_service.retrieve_product_information(query)
            retrieved_context += f"{product_info}\n\n"
            logger.info("Retrieved product information")
        
        if "shop_database" in selected_sources:
            shop_info = self.rag_service.retrieve_shop_information()
            retrieved_context += f"{shop_info}\n\n"
            logger.info("Retrieved shop information")
        
        if "internet_search" in selected_sources:
            internet_results = self.rag_service.search_internet(query)
            retrieved_context += f"{internet_results}\n\n"
            logger.info("Retrieved internet results")
        
        state["retrieved_context"] = retrieved_context
        
        return state
    
    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate response based on context"""
        query = state["current_query"]
        routing_decision = state["routing_decision"]
        language = state["language"]
        retrieved_context = state.get("retrieved_context", "")
        
        logger.info(f"Generating response with {routing_decision} agent")
        
        instruction = PRODUCT_INSTRUCTION if routing_decision == "product" else SHOP_INFORMATION_INSTRUCTION
        
        response = self.rag_service.generate_response(query, retrieved_context, instruction, language)
        
        state["response"] = response
        
        return state
    
    def _generate_direct_response(self, state: AgentState) -> AgentState:
        """Generate direct response without additional context"""
        query = state["current_query"]
        routing_decision = state["routing_decision"]
        language = state["language"]
        
        logger.info("Generating direct response")
        
        instruction = PRODUCT_INSTRUCTION if routing_decision == "product" else SHOP_INFORMATION_INSTRUCTION
        
        response = self.rag_service.generate_response(query, "", instruction, language)
        
        state["response"] = response
        
        return state
    
    def _evaluate_response(self, state: AgentState) -> AgentState:
        """Evaluate response quality"""
        query = state["current_query"]
        response = state["response"]
        language = state["language"]
        
        logger.info("Evaluating response quality")
        
        prompt = f"""
{RESPONSE_EVALUATOR_INSTRUCTION}

Câu hỏi gốc: {query}
Phản hồi được tạo: {response}
Ngôn ngữ: {language}

Phản hồi này có trả lời đầy đủ câu hỏi không?
"""
        
        evaluation_response = model.generate_content(prompt)
        response_quality_good = evaluation_response.text.strip().lower() == "yes"
        
        logger.info(f"Response quality good: {response_quality_good}")
        
        state["response_quality_good"] = response_quality_good
        state["metadata"]["quality_good"] = response_quality_good
        state["metadata"]["iterations"] = state["current_iteration"]
        
        return state
    
    def _finalize_response(self, state: AgentState) -> AgentState:
        """Finalize the response"""
        logger.info("Finalizing response")
        
        state["final_response"] = state["response"]
        
        return state
    
    def _route_context_need(self, state: AgentState) -> Literal["select_sources", "generate_direct"]:
        """Route based on whether additional context is needed"""
        if state["needs_additional_info"]:
            return "select_sources"
        else:
            return "generate_direct"
    
    def _route_response_evaluation(self, state: AgentState) -> Literal["finalize", "retry"]:
        """Route based on response quality and iteration count"""
        if state["response_quality_good"]:
            return "finalize"
        elif state["current_iteration"] >= state["max_iterations"]:
            return "finalize"
        else:
            return "retry"
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        graph = StateGraph(AgentState)
        
        # Add nodes
        graph.add_node("detect_language", self._detect_language)
        graph.add_node("rewrite_query", self._rewrite_query)
        graph.add_node("determine_agent_and_context_need", self._determine_agent_and_context_need)
        graph.add_node("select_information_sources", self._select_information_sources)
        graph.add_node("retrieve_context", self._retrieve_context)
        graph.add_node("generate_response", self._generate_response)
        graph.add_node("generate_direct_response", self._generate_direct_response)
        graph.add_node("evaluate_response", self._evaluate_response)
        graph.add_node("finalize_response", self._finalize_response)
        
        # Define edges
        graph.add_edge(START, "detect_language")
        graph.add_edge("detect_language", "rewrite_query")
        graph.add_edge("rewrite_query", "determine_agent_and_context_need")
        
        # Conditional edges for context need
        graph.add_conditional_edges(
            "determine_agent_and_context_need",
            self._route_context_need,
            {
                "select_sources": "select_information_sources",
                "generate_direct": "generate_direct_response"
            }
        )
        
        # Continue with context retrieval flow
        graph.add_edge("select_information_sources", "retrieve_context")
        graph.add_edge("retrieve_context", "generate_response")
        
        # Both paths lead to response evaluation
        graph.add_edge("generate_response", "evaluate_response")
        graph.add_edge("generate_direct_response", "evaluate_response")
        
        # Conditional edges for response evaluation
        graph.add_conditional_edges(
            "evaluate_response",
            self._route_response_evaluation,
            {
                "finalize": "finalize_response",
                "retry": "rewrite_query"
            }
        )
        
        # Final edge
        graph.add_edge("finalize_response", END)
        
        return graph.compile()
    
    def process_query(self, query: str, conversation_history: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a user query through the agent workflow
        
        Args:
            query: User query
            conversation_history: Optional conversation history
            
        Returns:
            Dictionary with response and metadata
        """
        if conversation_history is None:
            conversation_history = []
        
        # Prepare initial state
        initial_state = {
            "original_query": query,
            "rewritten_query": "",
            "current_query": query,
            "language": "vi",
            "max_iterations": settings.MAX_ITERATIONS,
            "current_iteration": 0,
            "messages": conversation_history + [{"role": "user", "content": query}],
            "routing_decision": None,
            "needs_additional_info": False,
            "selected_sources": [],
            "product_rag_results": None,
            "shop_info_rag_results": None,
            "internet_search_results": None,
            "retrieved_context": None,
            "response": None,
            "response_quality_good": False,
            "final_response": None,
            "metadata": {}
        }
        
        try:
            # Invoke the graph
            result = self.graph.invoke(initial_state)
            
            return {
                "response": result.get("final_response", "Xin lỗi, tôi không thể xử lý yêu cầu của bạn."),
                "metadata": result.get("metadata", {})
            }
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "response": "Xin lỗi, đã xảy ra lỗi khi xử lý câu hỏi của bạn. Vui lòng thử lại.",
                "metadata": {"error": str(e)}
            }


def get_langgraph_agent() -> LangGraphAgent:
    """Get LangGraph agent instance"""
    return LangGraphAgent()