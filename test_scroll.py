import tkinter as tk

root = tk.Tk()
text = tk.Text(root, wrap="word", height=5)
text.pack()

text.insert("1.0", "Line 1\nLine 2\n\nLine 4\n\n\nLine 7\nLine 8\nLine 9\nLine 10\n")
def show_top():
    print(text.index("@0,0"))

tk.Button(root, text="up", command=lambda: [text.yview_scroll(-1, "units"), show_top()]).pack()
tk.Button(root, text="down", command=lambda: [text.yview_scroll(1, "units"), show_top()]).pack()

root.after(1000, lambda: root.destroy())
root.mainloop()
