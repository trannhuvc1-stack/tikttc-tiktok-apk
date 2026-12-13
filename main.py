import os
import sys
import runpy
import queue
import threading
import traceback
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.utils import platform

BASE = Path(__file__).resolve().parent
ASSET = BASE / "assets" / "tool.py"

class TerminalOutput:
    def __init__(self, app):
        self.app = app
    def write(self, value):
        if value:
            Clock.schedule_once(lambda dt, s=str(value): self.app.append_output(s))
    def flush(self):
        pass
    def isatty(self):
        return False

class AndroidTerminalApp(App):
    title = "TTC TikTok - Neon Terminal"

    def build(self):
        self.input_queue = queue.Queue()
        self.waiting_for_input = False
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        root.canvas.before.clear()
        self.output = Label(
            text="[b][color=00ffff]TTC TIKTOK - ANDROID TERMINAL[/color][/b]\n",
            markup=True, color=(0.75, 1, 1, 1), size_hint_y=None,
            halign="left", valign="top"
        )
        self.output.bind(texture_size=lambda inst, size: setattr(inst, "height", size[1]))
        self.output.text_size = (Window.width - dp(28), None)
        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        scroll.add_widget(self.output)
        root.add_widget(scroll)

        self.prompt_label = Label(text="Đang khởi động...", size_hint_y=None, height=dp(28),
                                  color=(1, .85, .2, 1), halign="left")
        root.add_widget(self.prompt_label)

        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        self.entry = TextInput(multiline=False, hint_text="Nhập lệnh / Access Token...",
                               foreground_color=(0, 1, 1, 1), cursor_color=(0, 1, 1, 1),
                               background_color=(.04, .05, .09, 1))
        self.entry.bind(on_text_validate=self.submit_input)
        row.add_widget(self.entry)
        send = Button(text="GỬI", size_hint_x=None, width=dp(76),
                      background_normal="", background_color=(.05, .35, .45, 1))
        send.bind(on_release=self.submit_input)
        row.add_widget(send)
        root.add_widget(row)

        self.append_output("[color=66ff99]Màn hình terminal đã sẵn sàng.[/color]\n")
        Clock.schedule_once(lambda dt: self.start_tool(), .5)
        Window.bind(on_keyboard=self.on_keyboard)
        return root

    def append_output(self, text):
        # Preserve terminal ANSI intent by stripping escape sequences for readable Android output.
        import re
        text = re.sub(r'\x1b\\[[0-9;]*m', '', text)
        self.output.text += text
        self.output.texture_update()
        self.output.height = max(self.output.texture_size[1], dp(30))
        self.prompt_label.text = "Đang chờ nhập dữ liệu..." if self.waiting_for_input else "Đang chạy..."

    def request_input(self, prompt=""):
        self.waiting_for_input = True
        Clock.schedule_once(lambda dt: self._show_prompt(prompt))
        value = self.input_queue.get()
        self.waiting_for_input = False
        return value

    def _show_prompt(self, prompt):
        self.append_output(prompt)
        self.prompt_label.text = "Hãy nhập nội dung rồi nhấn GỬI"
        self.entry.focus = True

    def submit_input(self, *args):
        value = self.entry.text
        self.entry.text = ""
        self.append_output(value + "\n")
        self.input_queue.put(value)

    def start_tool(self):
        if not ASSET.exists():
            self.append_output("[LỖI] Không tìm thấy assets/tool.py\n")
            return
        threading.Thread(target=self.run_tool, daemon=True).start()

    def run_tool(self):
        old_stdout, old_stderr, old_input = sys.stdout, sys.stderr, __builtins__["input"]
        sys.stdout = TerminalOutput(self)
        sys.stderr = TerminalOutput(self)
        __builtins__["input"] = self.request_input

        # Android cannot execute Termux/ADB shell commands from a normal APK.
        # Handle URL intents directly; unsupported shell commands safely return failure.
        old_system = os.system
        def android_system(command):
            if command.strip() in ("clear", "cls"):
                Clock.schedule_once(lambda dt: setattr(self.output, "text", ""))
                return 0
            if "am start" in command and "snssdk1233://user/profile/" in command:
                try:
                    uid = command.split("snssdk1233://user/profile/", 1)[1].split('"', 1)[0]
                    self.open_url("snssdk1233://user/profile/" + uid)
                    return 0
                except Exception:
                    return 1
            if "termux-open-url" in command:
                try:
                    url = command.split("termux-open-url", 1)[1].strip().strip("'")
                    self.open_url(url)
                    return 0
                except Exception:
                    return 1
            return 1
        os.system = android_system
        try:
            runpy.run_path(str(ASSET), run_name="__main__")
        except SystemExit:
            pass
        except Exception:
            traceback.print_exc(file=TerminalOutput(self))
        finally:
            os.system = old_system
            __builtins__["input"] = old_input
            sys.stdout, sys.stderr = old_stdout, old_stderr
            Clock.schedule_once(lambda dt: setattr(self.prompt_label, "text", "Chương trình đã dừng."))

    def open_url(self, url):
        if platform == "android":
            try:
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                Intent = autoclass("android.content.Intent")
                Uri = autoclass("android.net.Uri")
                intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                PythonActivity.mActivity.startActivity(intent)
                return
            except Exception as exc:
                Clock.schedule_once(lambda dt: self.append_output("[Không mở được TikTok] " + str(exc) + "\n"))
        import webbrowser
        webbrowser.open(url)

    def on_keyboard(self, window, key, *args):
        # Android back key: do not try privileged shell/ADB actions.
        if key == 27:
            self.append_output("\n[Android] Dùng nút Back của hệ thống để quay lại ứng dụng.\n")
            return True
        return False

if __name__ == "__main__":
    AndroidTerminalApp().run()
