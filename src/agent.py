import json
import asyncio
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class AgentAction(Enum):
    """代理动作类型，参考AgentCOT框架[citation:8]"""
    RESPOND = "respond"          # 直接响应
    USE_TOOL = "use_tool"        # 使用工具
    ASK_CLARIFICATION = "ask"    # 请求澄清
    PLAN = "plan"                # 制定计划


@dataclass
class AgentState:
    """代理状态，包含原子响应状态[citation:8]"""
    step: int
    action: AgentAction
    action_description: str
    intermediate_result: str
    supporting_evidence: List[str]
    tools_used: List[str]


class AIAgent:
    """AI代理核心类"""
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.conversation_history = []
        self.agent_states = []  # 存储代理状态历史
        
        # 初始化工具集（可根据需要扩展）
        self.tools = {
            "code_execution": self.execute_code,
            "web_search": self.search_web,
            "file_operation": self.file_operation,
        }
    
    async def process_message(self, message: str, history: List[Dict]) -> str:
        """
        处理用户消息，采用多轮生成策略[citation:8]
        
        Args:
            message: 用户输入
            history: 对话历史
            
        Returns:
            AI响应内容
        """
        # 1. 分析意图和实体
        analysis = await self.analyze_message(message, history)
        
        # 2. 选择动作（模仿AgentCOT的动作选择机制[citation:8]）
        action = await self.select_action(analysis, history)
        
        # 3. 执行动作
        if action == AgentAction.RESPOND:
            response = await self.generate_response(message, history)
        elif action == AgentAction.USE_TOOL:
            response = await self.use_tool(analysis, message)
        elif action == AgentAction.ASK_CLARIFICATION:
            response = await self.ask_clarification(analysis)
        elif action == AgentAction.PLAN:
            response = await self.create_plan(analysis)
        else:
            response = "无法处理请求"
        
        # 4. 记录状态
        state = AgentState(
            step=len(self.agent_states) + 1,
            action=action,
            action_description=self._get_action_description(action, analysis),
            intermediate_result=response[:200] + "..." if len(response) > 200 else response,
            supporting_evidence=analysis.get("entities", []),
            tools_used=analysis.get("tools_needed", [])
        )
        self.agent_states.append(state)
        
        return response
    
    async def analyze_message(self, message: str, history: List[Dict]) -> Dict[str, Any]:
        """分析消息意图和实体"""
        # 这里可以集成NLP模型进行意图识别和实体抽取[citation:2]
        # 简化版实现
        analysis = {
            "intent": "general_query",
            "entities": [],
            "requires_tool": False,
            "tools_needed": [],
            "complexity": "low"
        }
        
        # 简单规则匹配
        message_lower = message.lower()
        if any(word in message_lower for word in ["代码", "编程", "写程序"]):
            analysis["intent"] = "code_generation"
            analysis["requires_tool"] = True
            analysis["tools_needed"].append("code_execution")
        
        return analysis
    
    async def select_action(self, analysis: Dict, history: List[Dict]) -> AgentAction:
        """选择代理动作"""
        if analysis["requires_tool"]:
            return AgentAction.USE_TOOL
        elif analysis["complexity"] == "high":
            return AgentAction.PLAN
        elif len(history) > 5 and "clarify" in analysis.get("intent", ""):
            return AgentAction.ASK_CLARIFICATION
        else:
            return AgentAction.RESPOND
    
    async def generate_response(self, message: str, history: List[Dict]) -> str:
        """生成响应（这里需要接入实际的LLM API）"""
        # 示例：需要替换为实际的API调用
        # response = await self.call_llm_api(message, history)
        
        # 模拟响应
        return f"我已收到你的消息：'{message}'。这是一个模拟响应，请接入实际的LLM API。"
    
    async def use_tool(self, analysis: Dict, message: str) -> str:
        """使用工具处理请求"""
        tool_name = analysis["tools_needed"][0] if analysis["tools_needed"] else None
        
        if tool_name and tool_name in self.tools:
            tool_func = self.tools[tool_name]
            try:
                result = await tool_func(message)
                return f"使用工具 '{tool_name}' 处理完成：\n{result}"
            except Exception as e:
                return f"工具执行出错：{str(e)}"
        else:
            return "未找到合适的工具处理此请求"
    
    # 工具方法示例
    async def execute_code(self, code_snippet: str) -> str:
        """执行代码工具（示例）"""
        return f"代码执行功能（示例）：\n{code_snippet[:100]}..."
    
    async def search_web(self, query: str) -> str:
        """网页搜索工具（示例）"""
        return f"搜索功能（示例）：查询 '{query}'"
    
    async def file_operation(self, operation: str) -> str:
        """文件操作工具（示例）"""
        return f"文件操作（示例）：{operation}"
    
    async def ask_clarification(self, analysis: Dict) -> str:
        """请求澄清"""
        questions = [
            "你能更具体地描述你的需求吗？",
            "你希望我重点关注哪个方面？",
            "有没有特定的格式或要求需要我遵循？"
        ]
        return f"为了更好地帮助你，请问：\n{questions[0]}"
    
    async def create_plan(self, analysis: Dict) -> str:
        """创建执行计划"""
        return "我将按照以下步骤处理这个复杂任务：\n1. 分析需求\n2. 设计解决方案\n3. 分步实施\n4. 验证结果"
    
    def _get_action_description(self, action: AgentAction, analysis: Dict) -> str:
        """获取动作描述"""
        descriptions = {
            AgentAction.RESPOND: "直接生成文本响应",
            AgentAction.USE_TOOL: f"使用工具处理：{', '.join(analysis.get('tools_needed', []))}",
            AgentAction.ASK_CLARIFICATION: "请求用户澄清需求",
            AgentAction.PLAN: "制定多步执行计划"
        }
        return descriptions.get(action, "未知动作")
    
    def get_state_history(self) -> List[AgentState]:
        """获取代理状态历史"""
        return self.agent_states