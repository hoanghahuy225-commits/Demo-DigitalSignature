# keygen_frame.py

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from cruypto_utils import (
    generate_rsa_keypair,
    save_private_key_to_pem,
    save_public_key_to_pem,
)


class KeyGenFrame(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.private_key = None
        self.public_key = None

        self._build_ui()

    def _build_ui(self):
        title_label = tk.Label(
            self,
            text="Tạo cặp khóa RSA",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=10)

        option_frame = tk.Frame(self)
        option_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(option_frame, text="Độ dài khóa:").pack(side="left")

        self.key_size_var = tk.StringVar(value="2048")
        self.key_size_menu = tk.OptionMenu(
            option_frame,
            self.key_size_var,
            "1024", "2048", "3072", "4096"
        )
        self.key_size_menu.pack(side="left", padx=10)

        name_frame = tk.Frame(self)
        name_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(name_frame, text="Tên file private key:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.private_name_var = tk.StringVar(value="private_key")
        self.private_name_entry = tk.Entry(name_frame, textvariable=self.private_name_var, width=30)
        self.private_name_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)

        tk.Label(name_frame, text="Tên file public key:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.public_name_var = tk.StringVar(value="public_key")
        self.public_name_entry = tk.Entry(name_frame, textvariable=self.public_name_var, width=30)
        self.public_name_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        button_frame = tk.Frame(self)
        button_frame.pack(fill="x", padx=10, pady=10)

        self.btn_generate = tk.Button(
            button_frame,
            text="Tạo khóa",
            width=15,
            command=self.generate_keys
        )
        self.btn_generate.pack(side="left", padx=5)

        self.btn_save = tk.Button(
            button_frame,
            text="Lưu 2 file",
            width=15,
            command=self.save_keys_to_two_files
        )
        self.btn_save.pack(side="left", padx=5)

        self.btn_clear = tk.Button(
            button_frame,
            text="Xóa nội dung",
            width=15,
            command=self.clear_info
        )
        self.btn_clear.pack(side="left", padx=5)

        info_frame = tk.Frame(self)
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(info_frame, text="Thông tin khóa:").pack(anchor="w")

        self.info_text = tk.Text(info_frame, height=18, wrap="word")
        self.info_text.pack(fill="both", expand=True, pady=5)

    def generate_keys(self):
        try:
            key_size = int(self.key_size_var.get())
            self.private_key, self.public_key = generate_rsa_keypair(key_size)

            self.info_text.delete("1.0", tk.END)
            self.info_text.insert(
                tk.END,
                f"Tạo cặp khóa RSA thành công.\n\n"
                f"- Key size: {key_size} bit\n"
                f"- Public exponent: 65537\n\n"
                f"Bạn có thể nhập tên file rồi bấm 'Lưu 2 file'."
            )

            messagebox.showinfo("Thành công", "Đã tạo cặp khóa RSA.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo khóa:\n{e}")

    def save_keys_to_two_files(self):
        if self.private_key is None or self.public_key is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng tạo khóa trước.")
            return

        private_name = self.private_name_var.get().strip()
        public_name = self.public_name_var.get().strip()

        if not private_name:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên file private key.")
            return

        if not public_name:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên file public key.")
            return

        folder_path = filedialog.askdirectory(title="Chọn thư mục lưu khóa")
        if not folder_path:
            return

        if not private_name.lower().endswith(".pem"):
            private_name += ".pem"

        if not public_name.lower().endswith(".pem"):
            public_name += ".pem"

        private_key_path = os.path.join(folder_path, private_name)
        public_key_path = os.path.join(folder_path, public_name)

        try:
            save_private_key_to_pem(self.private_key, private_key_path)
            save_public_key_to_pem(self.public_key, public_key_path)

            self.info_text.insert(
                tk.END,
                f"\n\nĐã lưu:\n- {private_key_path}\n- {public_key_path}"
            )

            messagebox.showinfo(
                "Thành công",
                f"Đã lưu khóa thành công:\n\n"
                f"Private key: {private_key_path}\n"
                f"Public key: {public_key_path}"
            )
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu khóa:\n{e}")

    def clear_info(self):
        self.private_key = None
        self.public_key = None
        self.info_text.delete("1.0", tk.END)
        self.private_name_var.set("private_key")
        self.public_name_var.set("public_key")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("RSA Key Generator")
    root.geometry("750x550")

    frame = KeyGenFrame(root)
    frame.pack(fill="both", expand=True)

    root.mainloop()