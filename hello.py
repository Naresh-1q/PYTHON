import tkinter as tk
import pyttsx3
import threading

# --- Global Variables ---
engine = None
is_speaking = False
speech_thread = None

# --- Root Setup ---
root = tk.Tk()
root.title("🎧 Text to Speech")
root.geometry('550x450')
root.configure(bg='#dfe9f3')  # soft gradient-like base

# --- Helper Function for Hover Effect ---
def on_enter(e):
    e.widget['background'] = '#5aa9e6'

def on_leave(e):
    e.widget['background'] = e.widget.default_bg

# --- Main Frame ---
main_frame = tk.Frame(root, bg='#f7f9fc', bd=3, relief='flat', highlightbackground="#bcd4f2", highlightthickness=2)
main_frame.pack(fill='both', expand=True, padx=15, pady=15)

# --- Title ---
title_label = tk.Label(main_frame, text="🎤 Text-to-Speech Converter",
                       bg='#f7f9fc', fg='#2a5298', font=('Poppins', 16, 'bold'))
title_label.pack(pady=(10, 5))

# --- Text Box ---
text_box = tk.Text(main_frame, font=('Segoe UI', 12), fg='grey', bg='white',
                   wrap=tk.WORD, height=8, relief='flat', bd=4)
text_box.pack(fill='both', expand=True, padx=12, pady=10)
text_box.insert("1.0", "Type your text here...")

# --- Control Section ---
control_frame = tk.Frame(main_frame, bg='#f7f9fc')
control_frame.pack(fill='x', pady=5)

tk.Label(control_frame, text="Voice:", bg='#f7f9fc', fg='#2a5298', font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, padx=5, sticky='w')
voice_var = tk.StringVar(value="Male")
voice_menu = tk.OptionMenu(control_frame, voice_var, "Male", "Female")
voice_menu.config(bg='#a9c1e8', fg='white', font=('Segoe UI', 10, 'bold'), relief='flat', width=8, highlightthickness=0, activebackground='#5aa9e6')
voice_menu.grid(row=0, column=1, padx=5)

tk.Label(control_frame, text="Rate:", bg='#f7f9fc', fg='#2a5298', font=('Segoe UI', 10, 'bold')).grid(row=0, column=2, padx=5, sticky='w')
rate_scale = tk.Scale(control_frame, from_=100, to=250, orient=tk.HORIZONTAL, length=200,
                      bg='#f7f9fc', fg='#2a5298', troughcolor='#bcd4f2', highlightthickness=0)
rate_scale.set(150)
rate_scale.grid(row=0, column=3, padx=5)

# --- Buttons ---
button_frame = tk.Frame(main_frame, bg='#f7f9fc')
button_frame.pack(fill='x', pady=15)

def make_button(text, bg, fg, cmd):
    btn = tk.Button(button_frame, text=text, bg=bg, fg=fg, width=10,
                    font=('Segoe UI', 10, 'bold'), relief='flat',
                    activebackground='#5aa9e6', activeforeground='white', command=cmd)
    btn.default_bg = bg
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn

speak_btn = make_button("🎙 Speak", '#4a90e2', 'white', lambda: speak_text())
stop_btn = make_button("⏹ Stop", '#f5a623', 'white', lambda: stop_speech())
clear_btn = make_button("🧹 Clear", '#e94e77', 'white', lambda: clear_text())
exit_btn = make_button("❌ Exit", '#2a5298', 'white', root.quit)

speak_btn.pack(side=tk.LEFT, padx=8)
stop_btn.pack(side=tk.LEFT, padx=8)
clear_btn.pack(side=tk.LEFT, padx=8)
exit_btn.pack(side=tk.RIGHT, padx=8)

stop_btn.config(state='disabled')

# --- Status Label ---
status_label = tk.Label(main_frame, text="Ready", bg='#f7f9fc', fg='#3bb273', font=('Segoe UI', 10, 'italic'))
status_label.pack(fill='x', pady=5)

# --- Functional Logic ---
def stop_speech():
    global engine, is_speaking
    if engine and is_speaking:
        engine.stop()
        is_speaking = False
        status_label.config(text="Speech stopped", fg="#f5a623")
        speak_btn.config(state='normal')
        stop_btn.config(state='disabled')


def speak_text():
    global speech_thread
    text = text_box.get("1.0", tk.END).strip()
    if text and text != "Type your text here...":
        speak_btn.config(state='disabled')
        stop_btn.config(state='normal')
        status_label.config(text="Speaking...", fg="#4a90e2")
        speech_thread = threading.Thread(target=start_speech, args=(text,))
        speech_thread.daemon = True
        speech_thread.start()
    else:
        status_label.config(text="⚠ Please enter text", fg="#e94e77")


def start_speech(text):
    global engine, is_speaking
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', rate_scale.get())
        voices = engine.getProperty('voices')
        voice_id = voices[0].id if voice_var.get() == "Male" else voices[1].id
        engine.setProperty('voice', voice_id)
        is_speaking = True

        def on_end(name, completed):
            if completed:
                root.after(0, finish_speech)
            else:
                root.after(0, lambda: status_label.config(text="Speech interrupted", fg="#f5a623"))
                root.after(0, reset_buttons)

        engine.connect('finished-utterance', on_end)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        root.after(0, lambda: status_label.config(text=f"Error: {str(e)}", fg="#e94e77"))
        root.after(0, reset_buttons)
    finally:
        if engine:
            try:
                engine.stop()
                engine = None
            except:
                pass


def finish_speech():
    global is_speaking
    if is_speaking:
        status_label.config(text="✅ Speech completed", fg="#3bb273")
    reset_buttons()


def reset_buttons():
    global is_speaking
    is_speaking = False
    speak_btn.config(state='normal')
    stop_btn.config(state='disabled')


def clear_text():
    text_box.delete("1.0", tk.END)
    text_box.config(fg='grey')
    text_box.insert("1.0", "Type your text here...")
    status_label.config(text="🧹 Text cleared", fg="#4a90e2")

# --- Placeholder ---
text_box.bind('<Button-1>', lambda e: (
    text_box.delete("1.0", tk.END) if text_box.get("1.0", "end-1c") == "Type your text here..." else None,
    text_box.config(fg='black')
))
text_box.bind('<FocusOut>', lambda e: (
    text_box.insert("1.0", "Type your text here...") if text_box.get("1.0", "end-1c") == "" else None,
    text_box.config(fg='grey') if text_box.get("1.0", "end-1c") == "" else None
))

root.mainloop()
