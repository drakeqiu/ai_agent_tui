from textual.widget import Widget
from textual.containers import VerticalScroll
from textual.widgets import Static
from datetime import datetime
import uuid


class ChatMessage(Static):
    """单个聊天消息组件 - 修复CSS类管理"""
    
    def __init__(self, role: str, content: str, message_id=None, timestamp=None, show_border=True):
        super().__init__()
        self.role = role
        self.content = content
        self.message_id = message_id or str(uuid.uuid4())
        self.timestamp = timestamp or datetime.now()
        self.show_border = show_border
        
        # 设置基本样式
        self.styles.margin = (0, 0, 1, 0)
        self.styles.padding = (1, 1)
        
        # 根据角色添加CSS类
        self.add_class(f"message-{role}")
        
        # 根据是否需要边框添加类
        if show_border:
            self.add_class("border-bottom")
    
    def render(self):
        time_str = self.timestamp.strftime("%H:%M:%S")
        
        # 根据角色使用不同颜色和前缀
        if self.role == "user":
            prefix = f"[bold blue]你[/bold blue] [{time_str}]"
            return f"{prefix}:\n{self.content}"
        elif self.role == "assistant":
            prefix = f"[bold green]AI[/bold green] [{time_str}]"
            return f"{prefix}:\n{self.content}"
        else:
            return f"[dim]{self.content}[/dim]"
    
    def update_border(self, show_border: bool):
        """更新边框显示状态"""
        if show_border:
            self.add_class("border-bottom")
        else:
            self.remove_class("border-bottom")


class ChatArea(VerticalScroll):
    """聊天区域容器 - 修复CSS类管理"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.messages = {}  # 使用字典存储消息，方便更新
        self.message_order = []  # 保持消息顺序
    
    async def add_message(self, role: str, content: str, with_id=False, show_border=True):
        """
        添加消息到聊天区域
        
        Args:
            role: 消息角色 (user/assistant/system)
            content: 消息内容
            with_id: 是否返回消息ID
            show_border: 是否显示底部边框
            
        Returns:
            如果with_id为True，返回消息ID，否则返回None
        """
        # 更新上一条消息的边框状态
        if self.message_order and show_border:
            last_msg_id = self.message_order[-1]
            if last_msg_id in self.messages:
                self.messages[last_msg_id].update_border(True)
        
        message = ChatMessage(role, content, show_border=show_border)
        message_id = message.message_id
        
        self.messages[message_id] = message
        self.message_order.append(message_id)
        
        await self.mount(message)
        self.scroll_end(animate=True)
        
        if with_id:
            return message_id
        return None
    
    async def update_message(self, message_id: str, new_content: str):
        """
        更新已存在的消息
        
        Args:
            message_id: 消息ID
            new_content: 新的内容
        """
        if message_id in self.messages:
            message = self.messages[message_id]
            message.content = new_content
            message.refresh()
    
    async def remove_message(self, message_id: str):
        """移除指定消息"""
        if message_id in self.messages:
            message = self.messages[message_id]
            await message.remove()
            del self.messages[message_id]
            self.message_order.remove(message_id)
            
            # 如果删除后还有消息，更新最后一条消息的边框
            if self.message_order:
                last_msg_id = self.message_order[-1]
                if last_msg_id in self.messages:
                    self.messages[last_msg_id].update_border(False)
    
    async def clear(self):
        """清空聊天区域"""
        for message_id in list(self.messages.keys()):
            await self.remove_message(message_id)
    
    def get_message_count(self):
        """获取消息数量"""
        return len(self.messages)
    
    def get_last_message_id(self):
        """获取最后一条消息的ID"""
        if self.message_order:
            return self.message_order[-1]
        return None