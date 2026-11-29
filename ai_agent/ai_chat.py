import os
from dotenv import load_dotenv
from langchain_ollama import OllamaLLM
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

load_dotenv()

# 读取配置
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")

# 初始化 LLM
llm = OllamaLLM(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0.7
)

# 状态定义
class ChatState(TypedDict):
    query: str
    context: List[str]
    answer: str

# 空检索节点（彻底禁用 Milvus）
def retrieve(state: ChatState) -> ChatState:
    # 不走向量库，直接空上下文
    state["context"] = []
    return state

# 纯大模型直接回答
def generate(state: ChatState):
    try:
        prompt = f"""
你是一名专业友好的旅游攻略智能助手，擅长解答旅游路线、景点、美食、住宿、出行建议问题。
用户问题：{state['query']}

请用自然、简洁、通俗的中文回答，适合游客阅读。
"""
        # 调用流式接口，逐块返回
        stream = llm.stream(prompt)
        full_answer = ""
        for chunk in stream:
            # 适配不同llm格式（langchain常用chunk.content）
            if hasattr(chunk, "content"):
                text = chunk.content
            else:
                text = str(chunk)
            full_answer += text
            state["answer"] = full_answer
            yield state  # 逐段返回最新state
    except Exception as e:
        print("LLM调用异常：", e)
        state["answer"] = "AI服务暂时异常，请稍后再试！"
        yield state


# 构建链路
def build_graph():
    graph = StateGraph(ChatState)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate", generate)
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)
    return graph.compile()

chat_graph = build_graph()

# 对外统一接口
def chat_travel(query: str) -> str:
    result = chat_graph.invoke({
        "query": query,
        "context": [],
        "answer": ""
    })
    return result["answer"]

# 废弃 Milvus 入库函数（保留不报错）
def add_post_vector(post_id: int, post_text: str):
    pass
