from textual.widgets import Input, Button
from textual.containers import Container
from textual.reactive import reactive
from textual.message import Message
from textual import events


class InputBar(Container):
    """输入栏组件，包含输入框和发送按钮 - 修复版"""
    
    class Submitted(Message):
        """输入提交消息"""
        def __init__(self, text: str) -> None:
            self.text = text
            super().__init__()
    
    class Changed(Message):
        """输入变化消息"""
        def __init__(self, text: str) -> None:
            self.text = text
            super().__init__()
    
    # 响应式属性
    text = reactive("")
    disabled = reactive(False)
    
    def compose(self):
        """组合输入组件"""
        self.input_widget = Input(
            placeholder="输入消息... (按 Enter 发送, Ctrl+Enter 换行)",
            id="message-input"
        )
        self.button_widget = Button("发送", variant="primary", id="send-button")
        
        yield Container(
            self.input_widget,
            self.button_widget,
            id="input-container"
        )
    
    def on_mount(self) -> None:
        """组件挂载后初始化"""
        self.input_widget.focus()
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """处理输入框提交事件"""
        text = event.value.strip()
        if text and not self.disabled:
            # 发出自定义的Submitted消息
            self.post_message(self.Submitted(text))
            # 清空输入框
            self.input_widget.value = ""
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """处理按钮点击事件"""
        if event.button.id == "send-button" and not self.disabled:
            text = self.input_widget.value.strip()
            if text:
                # 发出自定义的Submitted消息
                self.post_message(self.Submitted(text))
                # 清空输入框
                self.input_widget.value = ""
                # 保持焦点
                self.input_widget.focus()
    
    def on_input_changed(self, event: Input.Changed) -> None:
        """输入内容变化时更新响应式属性并发出消息"""
        self.text = event.value
        self.post_message(self.Changed(event.value))
    
    def watch_disabled(self, disabled: bool) -> None:
        """监视disabled属性变化"""
        self.input_widget.disabled = disabled
        self.button_widget.disabled = disabled
        
        # 更新占位符文本
        if disabled:
            self.input_widget.placeholder = "AI正在处理，请稍候..."
        else:
            self.input_widget.placeholder = "输入消息... (按 Enter 发送, Ctrl+Enter 换行)"
    
    def set_enabled(self, enabled: bool) -> None:
        """启用或禁用输入组件"""
        self.disabled = not enabled
    
    def set_focus(self) -> None:
        """设置焦点到输入框"""
        self.input_widget.focus()
    
    def clear(self) -> None:
        """清空输入框"""
        self.input_widget.value = ""
    
    def insert_text(self, text: str) -> None:
        """在当前位置插入文本"""
        self.input_widget.insert_text_at_cursor(text)