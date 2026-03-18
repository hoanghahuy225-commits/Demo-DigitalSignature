import json
import base64
import tkinter as tk
from tkinter import messagebox, filedialog

from cruypto_utils import load_public_key_from_pem, verify_text_signature


class VerifyFrame(tk.Frame):
    def __init__(self, parent, get_public_key_callback=None):
        super().__init__(parent)

        self.get_public_key_callback = get_public_key_callback
        self.selected_public_key = None
        self.selected_key_path = ""
        self.loaded_package_path = ""

        self.build_ui()

    def build_ui(self):
        title_label = tk.Label(self, text="FORM XÁC MINH CHỮ KÝ", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        content_label = tk.Label(self, text="Nội dung cần xác minh:", font=("Arial", 12, "bold"))
        content_label.pack(anchor="w", padx=15, pady=(10, 5))

        self.input_text = tk.Text(self, height=8, width=95, font=("Arial", 11))
        self.input_text.pack(padx=15, pady=5)

        signature_label = tk.Label(self, text="Chữ ký (Base64):", font=("Arial", 12, "bold"))
        signature_label.pack(anchor="w", padx=15, pady=(10, 5))

        self.signature_text = tk.Text(self, height=8, width=95, font=("Courier New", 10))
        self.signature_text.pack(padx=15, pady=5)

        key_frame = tk.LabelFrame(self, text="Public Key dùng để xác minh", font=("Arial", 11, "bold"))
        key_frame.pack(fill="x", padx=15, pady=10)

        self.key_path_label = tk.Label(
            key_frame,
            text="Chưa chọn file public key.",
            font=("Arial", 10),
            fg="blue",
            anchor="w",
            justify="left"
        )
        self.key_path_label.pack(fill="x", padx=10, pady=8)

        package_frame = tk.LabelFrame(self, text="Gói gửi từ bên gửi", font=("Arial", 11, "bold"))
        package_frame.pack(fill="x", padx=15, pady=10)

        self.package_path_label = tk.Label(
            package_frame,
            text="Chưa chọn file gói gửi.",
            font=("Arial", 10),
            fg="blue",
            anchor="w",
            justify="left"
        )
        self.package_path_label.pack(fill="x", padx=10, pady=8)

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        self.load_key_button = tk.Button(
            button_frame,
            text="Chọn Public Key từ file",
            font=("Arial", 10, "bold"),
            width=22,
            command=self.load_public_key_from_file
        )
        self.load_key_button.grid(row=0, column=0, padx=8, pady=5)

        self.load_package_button = tk.Button(
            button_frame,
            text="Chọn gói gửi từ file",
            font=("Arial", 10, "bold"),
            width=22,
            command=self.load_package_from_file
        )
        self.load_package_button.grid(row=0, column=1, padx=8, pady=5)

        self.verify_button = tk.Button(
            button_frame,
            text="Xác minh",
            font=("Arial", 10, "bold"),
            width=14,
            command=self.verify_data
        )
        self.verify_button.grid(row=0, column=2, padx=8, pady=5)

        self.clear_button = tk.Button(
            button_frame,
            text="Xóa nội dung",
            font=("Arial", 10, "bold"),
            width=14,
            command=self.clear_data
        )
        self.clear_button.grid(row=0, column=3, padx=8, pady=5)

        result_title = tk.Label(self, text="Kết quả:", font=("Arial", 12, "bold"))
        result_title.pack(anchor="w", padx=15, pady=(10, 0))

        self.status_label = tk.Label(self, text="Chưa có thao tác nào.", font=("Arial", 12), fg="black")
        self.status_label.pack(anchor="w", padx=15, pady=5)

    def update_status(self, message, color="black"):
        self.status_label.config(text=message, fg=color)

    def clear_data(self):
        self.input_text.delete("1.0", tk.END)
        self.signature_text.delete("1.0", tk.END)
        self.loaded_package_path = ""
        self.package_path_label.config(text="Chưa chọn file gói gửi.", fg="blue")
        self.update_status("Đã xóa dữ liệu trong form xác minh.", "black")

    def load_public_key_from_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn Public Key",
            filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
        )

        if not file_path:
            return

        try:
            public_key = load_public_key_from_pem(file_path)
            self.selected_public_key = public_key
            self.selected_key_path = file_path

            self.key_path_label.config(
                text=f"Đã chọn file public key:\n{file_path}",
                fg="green"
            )
            self.update_status("Đã nạp public key từ file.", "green")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc public key:\n{e}")

    def load_package_from_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn gói gửi từ bên gửi",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                package_data = json.load(f)

            message = package_data.get("message", "")
            signature_b64 = package_data.get("signature", "")

            if not message or not signature_b64:
                raise ValueError("File không chứa đủ 'message' và 'signature'.")

            self.input_text.delete("1.0", tk.END)
            self.input_text.insert(tk.END, message)

            self.signature_text.delete("1.0", tk.END)
            self.signature_text.insert(tk.END, signature_b64)

            self.loaded_package_path = file_path
            self.package_path_label.config(
                text=f"Đã chọn gói gửi:\n{file_path}",
                fg="green"
            )
            self.update_status("Đã nạp gói gửi từ file.", "green")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đọc gói gửi:\n{e}")

    def get_effective_public_key(self):
        if self.selected_public_key is not None:
            return self.selected_public_key

        if self.get_public_key_callback is not None:
            return self.get_public_key_callback()

        return None

    def verify_data(self):
        public_key = self.get_effective_public_key()

        if public_key is None:
            messagebox.showwarning("Cảnh báo", "Chưa có public key để xác minh.")
            return

        message = self.input_text.get("1.0", tk.END).strip()
        signature_b64 = self.signature_text.get("1.0", tk.END).strip()

        if not message:
            messagebox.showwarning("Cảnh báo", "Chưa có nội dung để xác minh.")
            return

        if not signature_b64:
            messagebox.showwarning("Cảnh báo", "Chưa có chữ ký để xác minh.")
            return

        try:
            signature_bytes = base64.b64decode(signature_b64)
        except Exception:
            messagebox.showerror("Lỗi", "Chữ ký không đúng định dạng Base64.")
            return

        is_valid = verify_text_signature(public_key, message, signature_bytes)

        if is_valid:
            self.update_status("Chữ ký hợp lệ.", "green")
        else:
            self.update_status("Chữ ký không hợp lệ.", "red")