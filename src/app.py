# 创建一个不使用CSS类的简单版本 simple_app.py
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Label, Input, Button
from textual.containers import Container, VerticalScroll
from textual import events
import asyncio
import time


class SimpleAIAgentTUI(App):
    """简化版AI Agent TUI，避免CSS伪类问题"""
    
    # 直接在代码中定义CSS，避免外部文件
    CSS = """
    Screen {
        background: $surface;
    }
    
    #main-container {
        layout: vertical;
        height: 100%;
        padding: 1;
    }
    
    #status-bar {
        height: 1;
        padding: 0 1;
        background: $primary;
        color: $text;
        text-style: bold;
        margin-bottom: 1;
    }
    
    #chat-area {
        height: 75%;
        border: solid $secondary;
        padding: 1;
        margin-bottom: 1;
        overflow-y: auto;
    }
    
    #input-container {
        layout: horizontal;
        height: auto;
        align: center middle;
    }
    
    #message-input {
        width: 80%;
        height: 3;
        margin-right: 1;
        border: round $primary;
        background: $surface;
        color: $text;
    }
    
    #send-button {
        width: 20%;
        height: 3;
        background: $primary;
        color: $text;
        text-style: bold;
    }
    """
    
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        
        with Container(id="main-container"):
            yield Label("AI Agent [cyan]就绪[/cyan]", id="status-bar")
            
            # 使用Static组件作为聊天区域
            yield Static("欢迎使用AI Agent！\n\n", id="chat-area")
            
            with Container(id="input-container"):
                yield Input(
                    placeholder="输入消息... (按 Enter 发送)",
                    id="message-input"
                )
                yield Button("发送", variant="primary", id="send-button")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """应用启动时执行"""
        self.input_widget = self.query_one("#message-input", Input)
        self.chat_area = self.query_one("#chat-area", Static)
        self.status_bar = self.query_one("#status-bar", Label)
        self.input_widget.focus()
        
        self.chat_history = []
        self.is_processing = False
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """处理输入框提交事件"""
        if self.is_processing:
            return
        
        text = event.value.strip()
        if not text:
            return
        
        # 异步处理消息
        asyncio.create_task(self.process_message(text))
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """处理按钮点击事件"""
        if event.button.id == "send-button" and not self.is_processing:
            text = self.query_one("#message-input", Input).value.strip()
            if text:
                asyncio.create_task(self.process_message(text))
    
    async def process_message(self, text: str):
        """处理用户消息"""
        self.is_processing = True
        self.status_bar.update("AI Agent [yellow]思考中...[/yellow]")
        self.query_one("#message-input", Input).disabled = True
        self.query_one("#send-button", Button).disabled = True
        
        # 显示用户消息
        current_text = self.chat_area.renderable or ""
        self.chat_area.update(f"{current_text}[bold blue]你:[/bold blue] {text}\n\n")
        
        try:
            # 模拟AI处理
            await asyncio.sleep(1)  # 模拟处理时间
            
            # 简单的AI回复
            response = f"我已收到: '{text}'\n这是一个模拟回复。\n\n"
            
            # 显示AI回复
            current_text = self.chat_area.renderable or ""
            self.chat_area.update(f"{current_text}[bold green]AI:[/bold green] {response}")
            
            # 更新历史
            self.chat_history.append({"role": "user", "content": text})
            self.chat_history.append({"role": "assistant", "content": response})
            
        except Exception as e:
            current_text = self.chat_area.renderable or ""
            self.chat_area.update(f"{current_text}[red]错误: {str(e)}[/red]\n\n")
        
        finally:
            self.is_processing = False
            self.status_bar.update("AI Agent [cyan]就绪[/cyan]")
            input_widget = self.query_one("#message-input", Input)
            input_widget.disabled = False
            input_widget.value = ""
            input_widget.focus()
            self.query_one("#send-button", Button).disabled = False


def main():
    app = SimpleAIAgentTUI()
    app.run()


if __name__ == "__main__":
    main()