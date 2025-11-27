import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import os

class AITerminalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI-Terminal GUI")
        self.root.geometry("800x600")

        # Create menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Exit", command=self.exit_app, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        # Load config
        self.config = self.load_config()

        # Apply theme
        self.apply_theme()

        # Create widgets
        self.create_widgets()

        # Bind keyboard shortcuts
        self.root.bind('<Control-q>', lambda e: self.exit_app())
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

    def load_config(self):
        # Simple config for theme
        return {"theme": "dark", "font": ("Courier", 10)}

    def apply_theme(self):
        if self.config["theme"] == "dark":
            self.root.configure(bg="#2e2e2e")
            style = ttk.Style()
            style.configure("TButton", background="#4e4e4e", foreground="white")
            style.configure("TLabel", background="#2e2e2e", foreground="white")
        else:
            self.root.configure(bg="white")

    def create_widgets(self):
        # Input frame
        input_frame = ttk.Frame(self.root)
        input_frame.pack(pady=10, padx=10, fill=tk.X)

        ttk.Label(input_frame, text="Enter instruction:").pack(side=tk.LEFT)
        self.input_entry = ttk.Entry(input_frame, width=50)
        self.input_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(10,0))
        self.input_entry.bind("<Return>", self.run_command)

        run_button = ttk.Button(input_frame, text="Run", command=self.run_command)
        run_button.pack(side=tk.RIGHT)

        # Mode selection
        mode_frame = ttk.Frame(self.root)
        mode_frame.pack(pady=5, padx=10, fill=tk.X)

        ttk.Label(mode_frame, text="Mode:").pack(side=tk.LEFT)
        self.mode_var = tk.StringVar(value="hybrid")
        modes = ["conservative", "hybrid", "experimental"]
        for mode in modes:
            ttk.Radiobutton(mode_frame, text=mode.capitalize(), variable=self.mode_var, value=mode).pack(side=tk.LEFT, padx=5)

        # Creative solver toggle
        creative_frame = ttk.Frame(self.root)
        creative_frame.pack(pady=5, padx=10, fill=tk.X)

        ttk.Label(creative_frame, text="AI Enhancement:").pack(side=tk.LEFT)
        self.creative_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(creative_frame, text="Use Creative Solver", variable=self.creative_var).pack(side=tk.LEFT, padx=5)

        # Output display
        output_frame = ttk.Frame(self.root)
        output_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        ttk.Label(output_frame, text="Output:").pack(anchor=tk.W)
        self.output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, height=20, font=self.config["font"])
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Configure tags for colored output
        self.output_text.tag_configure("error", foreground="red")
        self.output_text.tag_configure("warning", foreground="orange")
        self.output_text.tag_configure("success", foreground="green")
        self.output_text.tag_configure("info", foreground="blue")

        # Welcome message
        self.output_text.insert(tk.END, "Welcome to AI-Terminal GUI v1.1.0!\nEnter a natural language command above and click Run.\nFeatures: Real-time feedback, color-coded output, status indicators.\nUse the mode selector for different isolation levels.\n")

        # Buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10, padx=10, fill=tk.X)

        ttk.Button(button_frame, text="Monitor", command=self.open_monitor).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_output).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Exit", command=self.exit_app).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Settings", command=self.open_settings).pack(side=tk.RIGHT, padx=5)

        # Status bar
        status_frame = ttk.Frame(self.root)
        status_frame.pack(pady=5, padx=10, fill=tk.X)

        self.status_label = ttk.Label(status_frame, text="Ready")
        self.status_label.pack(side=tk.LEFT)

    def run_command(self, event=None):
        instruction = self.input_entry.get().strip()
        if not instruction:
            return

        self.output_text.insert(tk.END, f"> {instruction}\n")
        self.input_entry.delete(0, tk.END)
        self.status_label.config(text="Executing...")

        # Run in thread to avoid freezing GUI
        threading.Thread(target=self.execute_command, args=(instruction,)).start()

    def execute_command(self, instruction):
        try:
            # Call the CLI - try multiple paths for AppImage compatibility
            ai_paths = [
                "/usr/bin/ai",  # System installation
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ai"),  # Development
                os.path.join(os.environ.get("APPDIR", ""), "usr", "bin", "ai"),  # AppImage
            ]
            
            ai_cmd = None
            for path in ai_paths:
                if os.path.exists(path):
                    ai_cmd = path
                    break
            
            if not ai_cmd:
                # Fallback: try to find ai in PATH
                ai_cmd = "ai"
            
            # Build command with creative solver flag
            cmd_args = [ai_cmd]
            if self.creative_var.get():
                cmd_args.append("--creative")
            else:
                cmd_args.append("--no-creative")
            cmd_args.append(instruction)
            
            # Use Popen to stream output in real-time
            process = subprocess.Popen(cmd_args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=os.getcwd())
            
            # Read output line by line
            while True:
                output_line = process.stdout.readline()
                if output_line == '' and process.poll() is not None:
                    break
                if output_line:
                    # Determine tag based on content
                    tag = "normal"
                    if "error" in output_line.lower() or "failed" in output_line.lower():
                        tag = "error"
                    elif "warning" in output_line.lower():
                        tag = "warning"
                    elif "success" in output_line.lower():
                        tag = "success"
                    elif "received" in output_line.lower() or "context" in output_line.lower() or "planned" in output_line.lower():
                        tag = "info"
                    
                    self.output_text.insert(tk.END, output_line, tag)
                    self.output_text.see(tk.END)
                    self.root.update_idletasks()  # Update GUI
            
            # Read any remaining stderr
            stderr_output = process.stderr.read()
            if stderr_output:
                self.output_text.insert(tk.END, stderr_output, "error")
                self.output_text.see(tk.END)
            
            # Check return code
            if process.returncode != 0:
                self.output_text.insert(tk.END, f"\nCommand failed with exit code {process.returncode}\n", "error")
            
        except Exception as e:
            self.output_text.insert(tk.END, f"Error: {str(e)}\n", "error")
            self.output_text.see(tk.END)

        self.status_label.config(text="Ready")

    def open_monitor(self):
        try:
            # Try multiple paths for AppImage compatibility
            monitor_paths = [
                "/usr/bin/ai-monitor",  # System installation
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ai-monitor"),  # Development
                os.path.join(os.environ.get("APPDIR", ""), "usr", "bin", "ai-monitor"),  # AppImage
            ]
            
            monitor_cmd = None
            for path in monitor_paths:
                if os.path.exists(path):
                    monitor_cmd = path
                    break
            
            if not monitor_cmd:
                # Fallback: try to find ai-monitor in PATH
                monitor_cmd = "ai-monitor"
            
            subprocess.Popen([monitor_cmd])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open monitor: {str(e)}")

    def clear_output(self):
        self.output_text.delete(1.0, tk.END)

    def exit_app(self):
        """Exit the application cleanly"""
        self.root.quit()

    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About AI-Terminal", "AI-Terminal GUI\nVersion 1.1.0\nAn AI-enhanced Linux terminal interface with real-time feedback.")

    def open_settings(self):
        # Simple settings dialog
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Settings")
        settings_win.geometry("300x200")

        ttk.Label(settings_win, text="Theme:").pack(pady=10)
        theme_var = tk.StringVar(value=self.config["theme"])
        ttk.Combobox(settings_win, textvariable=theme_var, values=["light", "dark"]).pack()

        def save_settings():
            self.config["theme"] = theme_var.get()
            self.apply_theme()
            settings_win.destroy()

        ttk.Button(settings_win, text="Save", command=save_settings).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = AITerminalGUI(root)
    root.mainloop()

def main():
    root = tk.Tk()
    app = AITerminalGUI(root)
    root.mainloop()