from tkinter import *
from tkinter import colorchooser
from time import strftime, localtime, time
from datetime import datetime
import pytz
import colorsys
import math

class DigitalClock:
    def __init__(self, root):
        self.root = root
        self.root.title("数字时钟")
        self.root.config(bg='black')
        
        self.time_format_24h = True
        self.show_seconds = True
        self.show_milliseconds = False
        self.current_timezone = None
        self.opacity = 1.0
        self.current_font = "ds-digital"
        self.is_fullscreen = False
        self.dynamic_effect = "none"
        
        self.color_phase = 0
        self.breath_phase = 0
        self.seconds_blink_state = True
        self.last_seconds = -1
        
        self.timezones = {
            "本地": None,
            "北京": "Asia/Shanghai",
            "东京": "Asia/Tokyo",
            "伦敦": "Europe/London",
            "纽约": "America/New_York",
            "洛杉矶": "America/Los_Angeles",
            "悉尼": "Australia/Sydney",
            "迪拜": "Asia/Dubai"
        }
        
        self.fonts = {
            "数码字体": "ds-digital",
            "等线": "DengXian",
            "微软雅黑": "Microsoft YaHei UI"
        }
        
        self.setup_ui()
        self.setup_menu()
        self.update_time()
        self.update_date()
        self.update_day()
        
    def setup_ui(self):
        self.time_container = Frame(self.root, bg='black')
        self.time_container.pack(anchor='center', expand=True)
        
        self.hours_minutes_label = Label(
            self.time_container,
            font=(self.current_font, 80),
            background="black",
            foreground="cyan"
        )
        self.hours_minutes_label.pack(side=LEFT)
        
        self.seconds_label = Label(
            self.time_container,
            font=(self.current_font, 80),
            background="black",
            foreground="cyan"
        )
        self.seconds_label.pack(side=LEFT)
        
        self.milliseconds_label = Label(
            self.time_container,
            font=(self.current_font, 80),
            background="black",
            foreground="cyan"
        )
        self.milliseconds_label.pack(side=LEFT)
        
        self.ampm_label = Label(
            self.time_container,
            font=(self.current_font, 40),
            background="black",
            foreground="cyan"
        )
        self.ampm_label.pack(side=LEFT, padx=10)
        
        self.date_label = Label(
            self.root,
            font=(self.current_font, 20),
            background="black",
            foreground="cyan"
        )
        self.date_label.pack(anchor='se')
        
        self.day_label = Label(
            self.root,
            font=(self.current_font, 20),
            background="black",
            foreground="cyan"
        )
        self.day_label.pack(anchor='se')
        
        self.control_frame = Frame(self.root, bg='black')
        self.control_frame.pack(anchor='n', pady=10)
        
        Button(
            self.control_frame,
            text="12/24小时",
            command=self.toggle_time_format,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            self.control_frame,
            text="显示/隐藏秒",
            command=self.toggle_seconds,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            self.control_frame,
            text="毫秒显示",
            command=self.toggle_milliseconds,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            self.control_frame,
            text="全屏",
            command=self.toggle_fullscreen,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            self.control_frame,
            text="透明度",
            command=self.show_opacity_menu,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            self.control_frame,
            text="选择颜色",
            command=self.choose_color,
            bg='gray20',
            fg='white',
            font=(self.current_font, 12),
            relief=FLAT,
            padx=10,
            pady=5
        ).pack(side=LEFT, padx=5)
        
    def setup_menu(self):
        self.context_menu = Menu(self.root, tearoff=0, bg='gray10', fg='white')
        
        self.time_format_var = StringVar(value="24小时制")
        self.context_menu.add_radiobutton(
            label="24小时制",
            variable=self.time_format_var,
            value="24小时制",
            command=lambda: self.set_time_format(True),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_radiobutton(
            label="12小时制",
            variable=self.time_format_var,
            value="12小时制",
            command=lambda: self.set_time_format(False),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        self.show_seconds_var = BooleanVar(value=True)
        self.context_menu.add_checkbutton(
            label="显示秒数",
            variable=self.show_seconds_var,
            command=self.toggle_seconds,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        
        self.show_ms_var = BooleanVar(value=False)
        self.context_menu.add_checkbutton(
            label="显示毫秒",
            variable=self.show_ms_var,
            command=self.toggle_milliseconds,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        timezone_menu = Menu(self.context_menu, tearoff=0, bg='gray10', fg='white')
        for tz_name in self.timezones.keys():
            timezone_menu.add_radiobutton(
                label=tz_name,
                command=lambda t=tz_name: self.set_timezone(t),
                background='gray10',
                foreground='white',
                activebackground='gray30'
            )
        self.context_menu.add_cascade(
            label="时区",
            menu=timezone_menu,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        font_menu = Menu(self.context_menu, tearoff=0, bg='gray10', fg='white')
        for font_name in self.fonts.keys():
            font_menu.add_radiobutton(
                label=font_name,
                command=lambda f=font_name: self.set_font(f),
                background='gray10',
                foreground='white',
                activebackground='gray30'
            )
        self.context_menu.add_cascade(
            label="字体",
            menu=font_menu,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        effect_menu = Menu(self.context_menu, tearoff=0, bg='gray10', fg='white')
        effect_menu.add_radiobutton(
            label="无效果",
            command=lambda: self.set_dynamic_effect("none"),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        effect_menu.add_radiobutton(
            label="呼吸灯效果",
            command=lambda: self.set_dynamic_effect("breath"),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        effect_menu.add_radiobutton(
            label="秒数闪烁",
            command=lambda: self.set_dynamic_effect("blink"),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        effect_menu.add_radiobutton(
            label="渐变色",
            command=lambda: self.set_dynamic_effect("gradient"),
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_cascade(
            label="动态效果",
            menu=effect_menu,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        opacity_menu = Menu(self.context_menu, tearoff=0, bg='gray10', fg='white')
        for opacity in [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]:
            opacity_menu.add_radiobutton(
                label=f"{int(opacity * 100)}%",
                command=lambda o=opacity: self.set_opacity(o),
                background='gray10',
                foreground='white',
                activebackground='gray30'
            )
        self.context_menu.add_cascade(
            label="透明度",
            menu=opacity_menu,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_separator()
        
        self.context_menu.add_command(
            label="全屏模式",
            command=self.toggle_fullscreen,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        self.context_menu.add_command(
            label="选择颜色",
            command=self.choose_color,
            background='gray10',
            foreground='white',
            activebackground='gray30'
        )
        
        self.root.bind("<Button-3>", self.show_context_menu)
        self.root.bind("<Escape>", self.exit_fullscreen)
        
    def show_context_menu(self, event):
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
            
    def get_current_time(self):
        if self.current_timezone is None:
            return datetime.now()
        else:
            tz = pytz.timezone(self.current_timezone)
            return datetime.now(tz)
            
    def update_time(self):
        now = self.get_current_time()
        current_seconds = now.second
        
        if self.time_format_24h:
            hours_minutes_str = now.strftime('%H:%M')
        else:
            hours_minutes_str = now.strftime('%I:%M')
            
        seconds_str = now.strftime(':%S') if self.show_seconds else ''
        
        milliseconds_str = ''
        if self.show_milliseconds:
            ms = int(now.microsecond / 1000)
            milliseconds_str = f'.{ms:03d}'
            
        ampm_str = now.strftime('%p') if not self.time_format_24h else ''
        
        if self.dynamic_effect == "gradient":
            self.color_phase += 0.01
            if self.color_phase >= 1.0:
                self.color_phase = 0.0
            r, g, b = colorsys.hsv_to_rgb(self.color_phase, 1, 1)
            color = f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}'
            self.hours_minutes_label.config(foreground=color)
            self.seconds_label.config(foreground=color)
            self.milliseconds_label.config(foreground=color)
            self.ampm_label.config(foreground=color)
            
        elif self.dynamic_effect == "breath":
            self.breath_phase += 0.05
            if self.breath_phase >= 6.283:
                self.breath_phase = 0.0
            breath = (math.sin(self.breath_phase) + 1) / 2
            brightness = 0.3 + breath * 0.7
            r = int(0 * brightness)
            g = int(255 * brightness)
            b = int(255 * brightness)
            color = f'#{r:02x}{g:02x}{b:02x}'
            self.hours_minutes_label.config(foreground=color)
            self.seconds_label.config(foreground=color)
            self.milliseconds_label.config(foreground=color)
            self.ampm_label.config(foreground=color)
            
        elif self.dynamic_effect == "blink":
            if current_seconds != self.last_seconds:
                self.seconds_blink_state = not self.seconds_blink_state
                self.last_seconds = current_seconds
                
            if self.show_seconds:
                if self.seconds_blink_state:
                    self.seconds_label.config(foreground='cyan')
                    if self.show_milliseconds:
                        self.milliseconds_label.config(foreground='cyan')
                else:
                    self.seconds_label.config(foreground='black')
                    if self.show_milliseconds:
                        self.milliseconds_label.config(foreground='black')
                        
        self.hours_minutes_label.config(text=hours_minutes_str)
        self.seconds_label.config(text=seconds_str)
        self.milliseconds_label.config(text=milliseconds_str)
        self.ampm_label.config(text=ampm_str)
        
        update_interval = 100
        if self.show_milliseconds:
            update_interval = 10
            
        self.hours_minutes_label.after(update_interval, self.update_time)
        
    def update_date(self):
        now = self.get_current_time()
        date_str = now.strftime('%Y年%m月%d日')
        self.date_label.config(text=date_str)
        self.date_label.after(86400000, self.update_date)
        
    def update_day(self):
        now = self.get_current_time()
        day_str = now.strftime('%A')
        day_map = {
            'Monday': '星期一',
            'Tuesday': '星期二',
            'Wednesday': '星期三',
            'Thursday': '星期四',
            'Friday': '星期五',
            'Saturday': '星期六',
            'Sunday': '星期日'
        }
        self.day_label.config(text=day_map.get(day_str, day_str))
        self.day_label.after(86400000, self.update_day)
        
    def toggle_time_format(self):
        self.time_format_24h = not self.time_format_24h
        self.time_format_var.set("24小时制" if self.time_format_24h else "12小时制")
        
    def set_time_format(self, is_24h):
        self.time_format_24h = is_24h
        self.time_format_var.set("24小时制" if is_24h else "12小时制")
        
    def toggle_seconds(self):
        self.show_seconds = not self.show_seconds
        self.show_seconds_var.set(self.show_seconds)
        
    def toggle_milliseconds(self):
        self.show_milliseconds = not self.show_milliseconds
        self.show_ms_var.set(self.show_milliseconds)
        
    def set_timezone(self, timezone_name):
        self.current_timezone = self.timezones.get(timezone_name)
        self.root.title(f"数字时钟 - {timezone_name}")
        
    def set_font(self, font_name):
        self.current_font = self.fonts.get(font_name, "ds-digital")
        self.hours_minutes_label.config(font=(self.current_font, 80))
        self.seconds_label.config(font=(self.current_font, 80))
        self.milliseconds_label.config(font=(self.current_font, 80))
        self.ampm_label.config(font=(self.current_font, 40))
        self.date_label.config(font=(self.current_font, 20))
        self.day_label.config(font=(self.current_font, 20))
        
    def set_dynamic_effect(self, effect):
        self.dynamic_effect = effect
        self.color_phase = 0
        self.breath_phase = 0
        if effect == "none":
            self.hours_minutes_label.config(foreground="cyan")
            self.seconds_label.config(foreground="cyan")
            self.milliseconds_label.config(foreground="cyan")
            self.ampm_label.config(foreground="cyan")
            
    def set_opacity(self, opacity):
        self.opacity = opacity
        self.root.attributes('-alpha', opacity)
        
    def exit_fullscreen(self, event=None):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes('-fullscreen', False)
            self.hours_minutes_label.config(font=(self.current_font, 80))
            self.seconds_label.config(font=(self.current_font, 80))
            self.milliseconds_label.config(font=(self.current_font, 80))
            self.ampm_label.config(font=(self.current_font, 40))
            self.date_label.config(font=(self.current_font, 20))
            self.day_label.config(font=(self.current_font, 20))
            self.control_frame.pack(anchor='n', pady=10)
            
    def show_opacity_menu(self):
        try:
            self.opacity_menu = Menu(self.root, tearoff=0, bg='gray10', fg='white')
            for opacity in [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]:
                self.opacity_menu.add_radiobutton(
                    label=f"{int(opacity * 100)}%",
                    command=lambda o=opacity: self.set_opacity(o),
                    background='gray10',
                    foreground='white',
                    activebackground='gray30'
                )
            self.opacity_menu.post(self.root.winfo_pointerx(), self.root.winfo_pointery())
        finally:
            pass
        
    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes('-fullscreen', self.is_fullscreen)
        
        if self.is_fullscreen:
            self.hours_minutes_label.config(font=(self.current_font, 150))
            self.seconds_label.config(font=(self.current_font, 150))
            self.milliseconds_label.config(font=(self.current_font, 150))
            self.ampm_label.config(font=(self.current_font, 75))
            self.date_label.config(font=(self.current_font, 40))
            self.day_label.config(font=(self.current_font, 40))
            self.control_frame.pack_forget()
        else:
            self.hours_minutes_label.config(font=(self.current_font, 80))
            self.seconds_label.config(font=(self.current_font, 80))
            self.milliseconds_label.config(font=(self.current_font, 80))
            self.ampm_label.config(font=(self.current_font, 40))
            self.date_label.config(font=(self.current_font, 20))
            self.day_label.config(font=(self.current_font, 20))
            self.control_frame.pack(anchor='n', pady=10)
            
    def choose_color(self):
        color_code = colorchooser.askcolor(title="选择时间颜色")
        if color_code[1]:
            self.hours_minutes_label.config(foreground=color_code[1])
            self.seconds_label.config(foreground=color_code[1])
            self.milliseconds_label.config(foreground=color_code[1])
            self.ampm_label.config(foreground=color_code[1])
            self.date_label.config(foreground=color_code[1])
            self.day_label.config(foreground=color_code[1])
            self.dynamic_effect = "none"

if __name__ == "__main__":
    root = Tk()
    app = DigitalClock(root)
    root.mainloop()
