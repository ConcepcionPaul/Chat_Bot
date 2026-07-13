import tkinter as tk
from tkinter import scrolledtext, font as tkfont
from tkinter import ttk
from Papa_Bear import PapaBearChat

class ChatUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Papa Bear Chat")
        self.root.geometry("800x600")
        self.root.configure(bg="#f5f5f5")
        
        # Custom colors
        self.bg_color = "#f5f5f5"
        self.user_bg = "#e3f2fd"
        self.bot_bg = "#ffffff"
        self.user_fg = "#0d47a1"
        self.bot_fg = "#263238"
        self.input_bg = "#ffffff"
        self.button_bg = "#4a90e2"
        self.button_fg = "#000000"
        self.placeholder_color = "#9e9e9e"
        
        # Initialize chat bot
        self.chat_bot = PapaBearChat()
        
        # Create custom fonts
        self.title_font = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.message_font = tkfont.Font(family="Helvetica", size=12)
        self.button_font = tkfont.Font(family="Helvetica", size=12, weight="bold")
        
        # Create UI elements
        self.create_widgets()
        
    def create_widgets(self):
        # Header frame
        header_frame = tk.Frame(self.root, bg="#4a90e2", height=80)
        header_frame.pack(fill="x", side="top")
        
        # Title label
        title_label = tk.Label(
            header_frame, 
            text="Papa Bear Chat 🐻", 
            font=self.title_font, 
            bg="#4a90e2", 
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Chat history frame
        chat_frame = tk.Frame(self.root, bg=self.bg_color)
        chat_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Chat display with scrollbar
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, 
            wrap=tk.WORD, 
            width=60, 
            height=20,
            font=self.message_font,
            bg="#ffffff",
            padx=15,
            pady=15,
            state="disabled"
        )
        self.chat_display.pack(fill="both", expand=True)
        
        # Input frame
        input_frame = tk.Frame(self.root, bg=self.bg_color)
        input_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Message entry with placeholder
        self.message_entry = tk.Entry(
            input_frame, 
            font=self.message_font,
            bg=self.input_bg,
            relief="flat",
            highlightthickness=1,
            highlightcolor="#4a90e2",
            highlightbackground="#cccccc",
            fg=self.placeholder_color
        )
        self.message_entry.insert(0, "Talk to Papa...")
        self.message_entry.pack(fill="x", side="left", expand=True, ipady=8)
        self.message_entry.bind("<FocusIn>", self.clear_placeholder)
        self.message_entry.bind("<FocusOut>", self.restore_placeholder)
        self.message_entry.bind("<Return>", self.send_message)
        
        # Send button
        send_button = ttk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            style="Custom.TButton"
        )
        send_button.pack(side="right", padx=(10, 0))
        
        # Configure button style
        style = ttk.Style()
        style.configure("Custom.TButton", 
                      background=self.button_bg,
                      foreground=self.button_fg,
                      font=self.button_font,
                      borderwidth=1,
                      relief="flat")
        style.map("Custom.TButton",
                 background=[("active", "#3a7bc8"), ("pressed", "#2a6bb8")])
        
        # Add welcome message
        self.add_message("Papa Bear", "Hi ako si Papa Bear 🐻! Tara usap tayo! (Type 'bye','exit',or 'quit' to exit)", "bot")
    
    def clear_placeholder(self, event):
        if self.message_entry.get() == "Talk to Papa...":
            self.message_entry.delete(0, tk.END)
            self.message_entry.configure(fg="black")
    
    def restore_placeholder(self, event):
        if not self.message_entry.get():
            self.message_entry.insert(0, "Talk to Papa...")
            self.message_entry.configure(fg=self.placeholder_color)
    
    def send_message(self, event=None):
        msg = self.message_entry.get()
        
        # Ignore if empty or placeholder text
        if not msg.strip() or msg == "Talk to Papa...":
            return
            
        self.add_message("You", msg, "user")
        self.message_entry.delete(0, tk.END)
        self.message_entry.configure(fg="black")
        
        response, action = self.chat_bot.process_message(msg)
        
        if action == "exit":
            self.add_message("Papa Bear", response, "bot")
            self.root.after(1500, self.root.destroy)
            return
        elif action == "learn":
            self.add_message("Papa Bear", response, "bot")
            return
            
        if response:
            self.add_message("Papa Bear", response, "bot")
    
    def add_message(self, sender, message, msg_type):
        self.chat_display.configure(state="normal")
        
        # Configure tags for different message types
        if msg_type == "user":
            self.chat_display.tag_configure("user", 
                                         foreground=self.user_fg,
                                         background=self.user_bg,
                                         font=self.message_font,
                                         lmargin1=100,
                                         rmargin=20,
                                         spacing2=5,
                                         relief="flat",
                                         borderwidth=5,
                                         wrap="word")
            
            self.chat_display.insert(tk.END, f"{sender}: ", "user")
            self.chat_display.insert(tk.END, f"{message}\n\n", "user")
        else:
            self.chat_display.tag_configure("bot", 
                                           foreground=self.bot_fg,
                                           background=self.bot_bg,
                                           font=self.message_font,
                                           lmargin1=20,
                                           rmargin=100,
                                           spacing2=5,
                                           relief="flat",
                                           borderwidth=5,
                                           wrap="word")
            
            self.chat_display.insert(tk.END, f"{sender}: ", "bot")
            self.chat_display.insert(tk.END, f"{message}\n\n", "bot")
        
        self.chat_display.configure(state="disabled")
        self.chat_display.see(tk.END)

def main():
    root = tk.Tk()
    app = ChatUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()