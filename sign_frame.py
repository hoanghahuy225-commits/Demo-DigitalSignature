# sign_frame.py

import base64
import json
import tkinter as tk
from tkinter import filedialog, messagebox

from cruypto_utils import load_private_key_from_pem, sign_text


class SignFrame(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.private_key = None
        self.private_key_path = ""
        self.selected_text_file = ""

        self._build_ui()

    def _build_ui(self):
        top_frame = tk.Frame(self)
        top_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(top_frame, text="Private Key:").pack(side="left")

        self.key_path_var = tk.StringVar()
        self.key_entry = tk.Entry(
            top_frame,
            textvariable=self.key_path_var,
            width=50,
            state="readonly"
        )
        self.key_entry.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_choose_key = tk.Button(
            top_frame,
            text="Chọn Private Key",
            command=self.choose_private_key
        )
        self.btn_choose_key.pack(side="left", padx=5)

        file_frame = tk.Frame(self)
        file_frame.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(file_frame, text="File văn bản:").pack(side="left")

        self.file_path_var = tk.StringVar()
        self.file_entry = tk.Entry(
            file_frame,
            textvariable=self.file_path_var,
            width=50,
            state="readonly"
        )
        self.file_entry.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_choose_text_file = tk.Button(
            file_frame,
            text="Chọn file văn bản",
            command=self.choose_text_file
        )
        self.btn_choose_text_file.pack(side="left", padx=5)

        input_frame = tk.Frame(self)
        input_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tk.Label(input_frame, text="Nội dung cần ký:").pack(anchor="w")
        self.input_text = tk.Text(input_frame, height=10, wrap="word")
        self.input_text.pack(fill="both", expand=True, pady=5)

        output_frame = tk.Frame(self)
        output_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tk.Label(output_frame, text="Chữ ký số (Base64):").pack(anchor="w")
        self.signature_text = tk.Text(output_frame, height=10, wrap="word")
        self.signature_text.pack(fill="both", expand=True, pady=5)

        button_frame = tk.Frame(self)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.btn_sign = tk.Button(
            button_frame,
            text="Ký dữ liệu",
            width=15,
            command=self.sign_data
        )
        self.btn_sign.pack(side="left", padx=5)

        self.btn_save_signature = tk.Button(
            button_frame,
            text="Lưu chữ ký",
            width=15,
            command=self.save_signature
        )
        self.btn_save_signature.pack(side="left", padx=5)

        self.btn_save_package = tk.Button(
            button_frame,
            text="Lưu gói gửi",
            width=15,
            command=self.save_signed_package
        )
        self.btn_save_package.pack(side="left", padx=5)

        self.btn_clear = tk.Button(
            button_frame,
            text="Xóa nội dung",
            width=15,
            command=self.clear_all
        )
        self.btn_clear.pack(side="left", padx=5)

    def choose_private_key(self):
        file_path = filedialog.askopenfilename(
            title="Chọn file Private Key",
            filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
        )

        if not file_path:
            return

        try:
            self.private_key = load_private_key_from_pem(file_path)
            self.private_key_path = file_path
            self.key_path_var.set(file_path)
            messagebox.showinfo("Thành công", "Đã nạp private key thành công.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc private key:\n{e}")

    def choose_text_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn file văn bản",
            filetypes=[
                ("Text files", "*.txt"),
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.selected_text_file = file_path
            self.file_path_var.set(file_path)

            self.input_text.delete("1.0", tk.END)
            self.input_text.insert("1.0", content)

            messagebox.showinfo("Thành công", "Đã nạp nội dung file vào ô ký.")
        except UnicodeDecodeError:
            messagebox.showerror(
                "Lỗi",
                "File không phải văn bản UTF-8 hợp lệ. Hãy chọn file text."
            )
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc file:\n{e}")

    def sign_data(self):
        if self.private_key is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn private key trước.")
            return

        content = self.input_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập hoặc chọn nội dung cần ký.")
            return

        try:
            signature = sign_text(self.private_key, content)
            signature_b64 = base64.b64encode(signature).decode("utf-8")

            self.signature_text.delete("1.0", tk.END)
            self.signature_text.insert(tk.END, signature_b64)

            messagebox.showinfo("Thành công", "Ký dữ liệu thành công.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Ký dữ liệu thất bại:\n{e}")

    def save_signature(self):
        signature_data = self.signature_text.get("1.0", tk.END).strip()

        if not signature_data:
            messagebox.showwarning("Cảnh báo", "Không có chữ ký để lưu.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Lưu chữ ký",
            defaultextension=".sig",
            filetypes=[
                ("Signature files", "*.sig"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(signature_data)

            messagebox.showinfo("Thành công", "Đã lưu chữ ký thành công.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu chữ ký:\n{e}")

    def save_signed_package(self):
        content = self.input_text.get("1.0", tk.END).strip()
        signature_b64 = self.signature_text.get("1.0", tk.END).strip()

        if not content:
            messagebox.showwarning("Cảnh báo", "Không có thông điệp gốc để lưu.")
            return

        if not signature_b64:
            messagebox.showwarning("Cảnh báo", "Không có chữ ký số để lưu.")
            return

        package_data = {
            "message": content,
            "signature": signature_b64
        }

        file_path = filedialog.asksaveasfilename(
            title="Lưu gói gửi cho bên nhận",
            defaultextension=".json",
            filetypes=[
                ("JSON files", "*.json"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(package_data, f, ensure_ascii=False, indent=4)

            messagebox.showinfo(
                "Thành công",
                "Đã lưu gói gửi gồm thông điệp gốc và chữ ký số."
            )
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu gói gửi:\n{e}")

    def clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self.signature_text.delete("1.0", tk.END)
        self.file_path_var.set("")
        self.selected_text_file = ""


if __name__ == "__main__":
    root = tk.Tk()
    root.title("RSA Digital Signature - Ký dữ liệu")
    root.geometry("850x650")

    frame = SignFrame(root)
    frame.pack(fill="both", expand=True)

    root.mainloop()