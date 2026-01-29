import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import requests
import json

class KannadaTranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("English to Kannada Translator")
        self.root.geometry("700x600")
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Title
        title_label = ttk.Label(root, text="English to Kannada Translator", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Input section
        input_label = ttk.Label(main_frame, text="English Text:", font=("Arial", 10, "bold"))
        input_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.input_text = scrolledtext.ScrolledText(main_frame, height=8, width=80, 
                                                     wrap=tk.WORD, font=("Arial", 10))
        self.input_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.input_text.bind('<KeyRelease>', self.on_text_change)
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.translate_btn = ttk.Button(button_frame, text="Translate", 
                                       command=self.translate_text)
        self.translate_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(button_frame, text="Clear", command=self.clear_text)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        copy_btn = ttk.Button(button_frame, text="Copy Translation", 
                             command=self.copy_translation)
        copy_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = ttk.Label(button_frame, text="", foreground="blue")
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Output section
        output_label = ttk.Label(main_frame, text="Kannada Translation:", 
                               font=("Arial", 10, "bold"))
        output_label.pack(anchor=tk.W, pady=(10, 5))
        
        self.output_text = scrolledtext.ScrolledText(main_frame, height=8, width=80, 
                                                      wrap=tk.WORD, font=("Arial", 10),
                                                      state=tk.DISABLED)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
    def translate_text(self):
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("Warning", "Please enter some text to translate")
            return
        
        self.status_label.config(text="Translating...", foreground="blue")
        self.translate_btn.config(state=tk.DISABLED)
        
        # Run translation in a separate thread to prevent UI freezing
        thread = threading.Thread(target=self._do_translation, args=(text,))
        thread.daemon = True
        thread.start()
    
    def _do_translation(self, text):
        try:
            # Using MyMemory Translation API (free, no authentication required)
            url = "https://api.mymemory.translated.net/get"
            params = {
                'q': text,
                'langpair': 'en|kn'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data['responseStatus'] == 200:
                translated_text = data['responseData']['translatedText']
            else:
                translated_text = "Translation failed. Please try again."
            
            # Update UI from main thread
            self.output_text.config(state=tk.NORMAL)
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert("1.0", translated_text)
            self.output_text.config(state=tk.DISABLED)
            
            self.status_label.config(text="Translation completed!", foreground="green")
        except Exception as e:
            messagebox.showerror("Error", f"Translation failed: {str(e)}")
            self.status_label.config(text="Translation failed", foreground="red")
        finally:
            self.translate_btn.config(state=tk.NORMAL)
    
    def on_text_change(self, event=None):
        # Auto-translate as user types (optional, can be removed for performance)
        text = self.input_text.get("1.0", tk.END).strip()
        if len(text) > 0 and len(text) < 50:  # Auto-translate only for short text
            self.translate_text()
    
    def clear_text(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.status_label.config(text="")
    
    def copy_translation(self):
        translation = self.output_text.get("1.0", tk.END).strip()
        if translation:
            self.root.clipboard_clear()
            self.root.clipboard_append(translation)
            messagebox.showinfo("Success", "Translation copied to clipboard!")
        else:
            messagebox.showwarning("Warning", "No translation to copy")

if __name__ == "__main__":
    root = tk.Tk()
    app = KannadaTranslatorApp(root)
    root.mainloop()
