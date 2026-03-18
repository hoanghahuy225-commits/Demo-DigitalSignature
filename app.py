# app.py

import tkinter as tk

from keygen_frame import KeyGenFrame
from sign_frame import SignFrame
from verify_frame import VerifyFrame


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("RSA Digital Signature Demo")
        self.geometry("1000x650")
        self.minsize(900, 600)

        self._build_ui()

    def _build_ui(self):
        # ===== Container tổng =====
        main_container = tk.Frame(self)
        main_container.pack(fill="both", expand=True)

        # ===== Navigation bar =====
        nav_frame = tk.Frame(main_container, bg="#2c3e50", width=200)
        nav_frame.pack(side="left", fill="y")
        nav_frame.pack_propagate(False)

        title_label = tk.Label(
            nav_frame,
            text="RSA Demo",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#2c3e50"
        )
        title_label.pack(pady=20)

        # ===== Khu vực hiển thị form =====
        self.content_frame = tk.Frame(main_container, bg="white")
        self.content_frame.pack(side="right", fill="both", expand=True)

        # Tạo các frame
        self.frames = {
            "keygen": KeyGenFrame(self.content_frame),
            "sign": SignFrame(self.content_frame),
            "verify": VerifyFrame(self.content_frame),
        }

        for frame in self.frames.values():
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Nút điều hướng
        btn_keygen = tk.Button(
            nav_frame,
            text="Tạo khóa",
            font=("Arial", 11),
            width=18,
            height=2,
            command=lambda: self.show_frame("keygen")
        )
        btn_keygen.pack(pady=10)

        btn_sign = tk.Button(
            nav_frame,
            text="Ký dữ liệu",
            font=("Arial", 11),
            width=18,
            height=2,
            command=lambda: self.show_frame("sign")
        )
        btn_sign.pack(pady=10)

        btn_verify = tk.Button(
            nav_frame,
            text="Xác minh chữ ký",
            font=("Arial", 11),
            width=18,
            height=2,
            command=lambda: self.show_frame("verify")
        )
        btn_verify.pack(pady=10)

        # Hiển thị form mặc định
        self.show_frame("keygen")

    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        frame.tkraise()


if __name__ == "__main__":
    app = App()
    app.mainloop()