import tkinter as tk
from tkinter import scrolledtext
import threading
from chat import get_response

chat_history = []

def send_message(event=None):
    user_msg = entry_box.get()
    if not user_msg.strip():
        return
    
    # Display User Message
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, f"{user_msg} :أنت\n", "user")
    entry_box.delete(0, tk.END)
    chat_box.see(tk.END)
    chat_box.config(state=tk.DISABLED)
    
    # Disable entry while waiting
    entry_box.config(state=tk.DISABLED)
    send_button.config(state=tk.DISABLED)
    
    # Run API call in a thread to prevent freezing the GUI
    threading.Thread(target=fetch_response, args=(user_msg,)).start()

def fetch_response(user_msg):
    global chat_history
    try:
        reply = get_response(user_msg, chat_history)
        chat_history.append({"role": "user", "content": user_msg})
        chat_history.append({"role": "assistant", "content": reply})
        if len(chat_history) > 20:
            chat_history = chat_history[-20:]
    except Exception as e:
        reply = "حدث خطأ في الاتصال."
        
    # Schedule UI update on the main thread
    root.after(0, update_ui_with_reply, reply)

def update_ui_with_reply(reply):
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, f"سُفَر: {reply}\n\n", "bot")
    chat_box.see(tk.END)
    chat_box.config(state=tk.DISABLED)
    
    # Re-enable entry
    entry_box.config(state=tk.NORMAL)
    send_button.config(state=tk.NORMAL)
    entry_box.focus()

# GUI Setup
root = tk.Tk()
root.title("مساعد سُفَر الذكي (Sufar Chat)")
root.geometry("500x600")

# Instruction Label
lbl = tk.Label(root, text="تحدث مع مساعد سُفَر الذكي", font=("Arial", 16, "bold"))
lbl.pack(pady=10)

# Chat History Box
chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 14), justify="right")
chat_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
chat_box.tag_configure("user", foreground="blue", justify="right")
chat_box.tag_configure("bot", foreground="green", justify="right")

# Initial greeting
chat_box.insert(tk.END, "سُفَر: مرحباً بك! كيف يمكنني مساعدتك اليوم؟\n\n", "bot")
chat_box.config(state=tk.DISABLED)

# Input Box
entry_box = tk.Entry(root, font=("Arial", 14), justify="right")
entry_box.pack(padx=10, pady=5, fill=tk.X)
entry_box.bind("<Return>", send_message)
entry_box.focus()

# Send Button
send_button = tk.Button(root, text="إرسال", font=("Arial", 14), bg="#4CAF50", fg="white", command=send_message)
send_button.pack(pady=10)

root.mainloop()
