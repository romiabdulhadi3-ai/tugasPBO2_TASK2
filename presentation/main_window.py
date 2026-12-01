import threading
from tkinter import ttk, messagebox
from typing import Callable, List, Optional
import customtkinter as ctk

from domain.entities import Mahasiswa
from use_cases.mahasiswa_usecases import MahasiswaUseCases, ValidationException
from data.api_repository import ApiException

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class MainWindow(ctk.CTk):
    JURUSAN_LIST = [
        "Teknik Informatika",
        "Teknik Mesin",
        "Teknik Elektro Industri",
        "Teknik Otomotif",
    ]

    def __init__(self, use_cases: MahasiswaUseCases):
        super().__init__()
        self.use_cases = use_cases
        self.selected_id: Optional[int] = None
        self.mahasiswa_cache: List[Mahasiswa] = []

        self.title("Sistem Manajemen Data Mahasiswa — REST API Client")
        self.geometry("1120x660")
        self.minsize(980, 600)

        self._build_layout()
        self._apply_treeview_style("Dark")
        self.load_data()

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- TOP HEADER ---
        header = ctk.CTkFrame(self, height=64, corner_radius=0, fg_color=("#E5E7EB", "#111827"))
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        title_lbl = ctk.CTkLabel(
            header,
            text="🎓  SIAKAD PBJT— DFATA MAHASISWA",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        title_lbl.grid(row=0, column=0, padx=24, pady=16, sticky="w")

        self.status_badge = ctk.CTkLabel(
            header,
            text="● Siap",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#10B981",
        )
        self.status_badge.grid(row=0, column=1, padx=16, sticky="e")

        self.theme_switch = ctk.CTkSegmentedButton(
            header,
            values=["Dark", "Light"],
            command=self._change_theme,
            width=120,
        )
        self.theme_switch.set("Dark")
        self.theme_switch.grid(row=0, column=2, padx=(0, 24), pady=16)

        # --- LEFT PANEL: FORM INPUT ---
        form_card = ctk.CTkFrame(self, width=340, corner_radius=12)
        form_card.grid(row=1, column=0, padx=(20, 10), pady=20, sticky="nsew")
        form_card.grid_propagate(False)
        form_card.grid_columnconfigure(0, weight=1)

        form_title = ctk.CTkLabel(
            form_card,
            text="Form Data Mahasiswa",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        form_title.grid(row=0, column=0, padx=20, pady=(20, 12), sticky="w")

        # NIM
        ctk.CTkLabel(form_card, text="NIM", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=0, padx=20, pady=(4, 2), sticky="w"
        )
        self.entry_nim = ctk.CTkEntry(form_card, placeholder_text="Contoh: 202401005", height=36)
        self.entry_nim.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Nama
        ctk.CTkLabel(form_card, text="Nama Lengkap", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=3, column=0, padx=20, pady=(4, 2), sticky="w"
        )
        self.entry_nama = ctk.CTkEntry(form_card, placeholder_text="Masukkan nama lengkap", height=36)
        self.entry_nama.grid(row=4, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Jurusan
        ctk.CTkLabel(form_card, text="Program Studi / Jurusan", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=5, column=0, padx=20, pady=(4, 2), sticky="w"
        )
        self.combo_jurusan = ctk.CTkComboBox(
            form_card, values=self.JURUSAN_LIST, height=36, state="readonly"
        )
        self.combo_jurusan.set(self.JURUSAN_LIST[0])
        self.combo_jurusan.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Angkatan
        ctk.CTkLabel(form_card, text="Tahun Angkatan", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=7, column=0, padx=20, pady=(4, 2), sticky="w"
        )
        self.entry_angkatan = ctk.CTkEntry(form_card, placeholder_text="Contoh: 2024", height=36)
        self.entry_angkatan.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Email
        ctk.CTkLabel(form_card, text="Email (Opsional)", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=9, column=0, padx=20, pady=(4, 2), sticky="w"
        )
        self.entry_email = ctk.CTkEntry(form_card, placeholder_text="nama@kampus.ac.id", height=36)
        self.entry_email.grid(row=10, column=0, padx=20, pady=(0, 18), sticky="ew")

        # Action Buttons
        btn_grid = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_grid.grid(row=11, column=0, padx=20, pady=(0, 10), sticky="ew")
        btn_grid.grid_columnconfigure((0, 1), weight=1)

        self.btn_simpan = ctk.CTkButton(
            btn_grid,
            text="Tambah",
            height=38,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(weight="bold"),
            command=self.on_create,
        )
        self.btn_simpan.grid(row=0, column=0, padx=(0, 5), pady=(0, 8), sticky="ew")

        self.btn_update = ctk.CTkButton(
            btn_grid,
            text="Update",
            height=38,
            fg_color="#059669",
            hover_color="#047857",
            font=ctk.CTkFont(weight="bold"),
            state="disabled",
            command=self.on_update,
        )
        self.btn_update.grid(row=0, column=1, padx=(5, 0), pady=(0, 8), sticky="ew")

        self.btn_hapus = ctk.CTkButton(
            btn_grid,
            text="Hapus",
            height=38,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            font=ctk.CTkFont(weight="bold"),
            state="disabled",
            command=self.on_delete,
        )
        self.btn_hapus.grid(row=1, column=0, padx=(0, 5), sticky="ew")

        self.btn_reset = ctk.CTkButton(
            btn_grid,
            text="Reset Form",
            height=38,
            fg_color="#4B5563",
            hover_color="#374151",
            font=ctk.CTkFont(weight="bold"),
            command=self.reset_form,
        )
        self.btn_reset.grid(row=1, column=1, padx=(5, 0), sticky="ew")

        # --- RIGHT PANEL: SEARCH & DATA TABLE ---
        table_card = ctk.CTkFrame(self, corner_radius=12)
        table_card.grid(row=1, column=1, padx=(10, 20), pady=20, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        # Toolbar Pencarian
        toolbar = ctk.CTkFrame(table_card, fg_color="transparent")
        toolbar.grid(row=0, column=0, padx=16, pady=(16, 10), sticky="ew")
        toolbar.grid_columnconfigure(0, weight=1)

        self.entry_search = ctk.CTkEntry(
            toolbar,
            placeholder_text="Cari berdasarkan NIM, Nama, atau Jurusan...",
            height=36,
        )
        self.entry_search.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        self.entry_search.bind("<Return>", lambda _: self.load_data())

        btn_cari = ctk.CTkButton(toolbar, text="Cari", width=80, height=36, command=self.load_data)
        btn_cari.grid(row=0, column=1, padx=(0, 8))

        btn_refresh = ctk.CTkButton(
            toolbar,
            text="Refresh",
            width=85,
            height=36,
            fg_color="#4B5563",
            hover_color="#374151",
            command=self._refresh_all,
        )
        btn_refresh.grid(row=0, column=2, padx=(0, 12))

        self.lbl_total = ctk.CTkLabel(
            toolbar,
            text="Total: 0",
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.lbl_total.grid(row=0, column=3)

        # Treeview Container
        tree_container = ctk.CTkFrame(table_card, fg_color="transparent")
        tree_container.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
        tree_container.grid_columnconfigure(0, weight=1)
        tree_container.grid_rowconfigure(0, weight=1)

        columns = ("id", "nim", "nama", "jurusan", "angkatan", "email")
        self.tree = ttk.Treeview(tree_container, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("nim", text="NIM")
        self.tree.heading("nama", text="Nama Lengkap")
        self.tree.heading("jurusan", text="Jurusan")
        self.tree.heading("angkatan", text="Angkatan")
        self.tree.heading("email", text="Email")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("nim", width=110, anchor="center")
        self.tree.column("nama", width=190, anchor="w")
        self.tree.column("jurusan", width=160, anchor="w")
        self.tree.column("angkatan", width=80, anchor="center")
        self.tree.column("email", width=180, anchor="w")

        scrollbar = ctk.CTkScrollbar(tree_container, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def _apply_treeview_style(self, mode: str) -> None:
        style = ttk.Style()
        style.theme_use("clam")

        if mode == "Dark":
            bg_color = "#1F2937"
            fg_color = "#F9FAFB"
            header_bg = "#111827"
            selected_bg = "#2563EB"
        else:
            bg_color = "#FFFFFF"
            fg_color = "#111827"
            header_bg = "#E5E7EB"
            selected_bg = "#3B82F6"

        style.configure(
            "Treeview",
            background=bg_color,
            foreground=fg_color,
            fieldbackground=bg_color,
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=header_bg,
            foreground=fg_color,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=(6, 8),
        )
        style.map("Treeview", background=[("selected", selected_bg)], foreground=[("selected", "#FFFFFF")])

    def _change_theme(self, mode: str) -> None:
        ctk.set_appearance_mode(mode)
        self._apply_treeview_style(mode)

    def _set_loading(self, is_loading: bool, text: str = "● Siap", color: str = "#10B981") -> None:
        if is_loading:
            self.status_badge.configure(text="⏳ Memproses API...", text_color="#F59E0B")
        else:
            self.status_badge.configure(text=text, text_color=color)

    def _run_async(self, task: Callable, on_success: Callable) -> None:
        self._set_loading(True)

        def worker():
            try:
                result = task()
                self.after(0, lambda: self._handle_async_success(result, on_success))
            except (ValidationException, ApiException) as err:
                self.after(0, lambda: self._handle_async_error(str(err)))
            except Exception as err:
                self.after(0, lambda: self._handle_async_error(f"Error tak terduga: {err}"))

        threading.Thread(target=worker, daemon=True).start()

    def _handle_async_success(self, result, on_success: Callable) -> None:
        self._set_loading(False, "● Terhubung ke API", "#10B981")
        on_success(result)

    def _handle_async_error(self, message: str) -> None:
        self._set_loading(False, "● Gangguan Koneksi / Input", "#EF4444")
        messagebox.showerror("Peringatan", message)

    # --- CRUD HANDLERS ---
    def load_data(self) -> None:
        keyword = self.entry_search.get()
        self._run_async(
            task=lambda: self.use_cases.fetch_mahasiswa(keyword),
            on_success=self._populate_table,
        )

    def _refresh_all(self) -> None:
        self.entry_search.delete(0, "end")
        self.load_data()

    def _populate_table(self, data: List[Mahasiswa]) -> None:
        self.mahasiswa_cache = data
        for item in self.tree.get_children():
            self.tree.delete(item)

        for mhs in data:
            self.tree.insert("", "end", values=(mhs.id, mhs.nim, mhs.nama, mhs.jurusan, mhs.angkatan, mhs.email))

        self.lbl_total.configure(text=f"Total: {len(data)}")

    def _on_row_select(self, _event) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        self.selected_id = int(values[0])

        self.entry_nim.delete(0, "end")
        self.entry_nim.insert(0, values[1])

        self.entry_nama.delete(0, "end")
        self.entry_nama.insert(0, values[2])

        if values[3] in self.JURUSAN_LIST:
            self.combo_jurusan.set(values[3])

        self.entry_angkatan.delete(0, "end")
        self.entry_angkatan.insert(0, values[4])

        self.entry_email.delete(0, "end")
        self.entry_email.insert(0, values[5])

        self.btn_simpan.configure(state="disabled")
        self.btn_update.configure(state="normal")
        self.btn_hapus.configure(state="normal")

    def on_create(self) -> None:
        nim = self.entry_nim.get()
        nama = self.entry_nama.get()
        jurusan = self.combo_jurusan.get()
        angkatan = self.entry_angkatan.get()
        email = self.entry_email.get()

        def after_create(_):
            messagebox.showinfo("Sukses", "Data mahasiswa berhasil ditambahkan.")
            self.reset_form()
            self.load_data()

        self._run_async(
            task=lambda: self.use_cases.tambah_mahasiswa(nim, nama, jurusan, angkatan, email),
            on_success=after_create,
        )

    def on_update(self) -> None:
        mhs_id = self.selected_id
        nim = self.entry_nim.get()
        nama = self.entry_nama.get()
        jurusan = self.combo_jurusan.get()
        angkatan = self.entry_angkatan.get()
        email = self.entry_email.get()

        def after_update(_):
            messagebox.showinfo("Sukses", "Data mahasiswa berhasil diperbarui.")
            self.reset_form()
            self.load_data()

        self._run_async(
            task=lambda: self.use_cases.ubah_mahasiswa(mhs_id, nim, nama, jurusan, angkatan, email),
            on_success=after_update,
        )

    def on_delete(self) -> None:
        mhs_id = self.selected_id
        if not mhs_id:
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus data mahasiswa dengan NIM {self.entry_nim.get()}?",
        )
        if not konfirmasi:
            return

        def after_delete(_):
            messagebox.showinfo("Sukses", "Data mahasiswa berhasil dihapus.")
            self.reset_form()
            self.load_data()

        self._run_async(
            task=lambda: self.use_cases.hapus_mahasiswa(mhs_id),
            on_success=after_delete,
        )

    def reset_form(self) -> None:
        self.selected_id = None
        self.entry_nim.delete(0, "end")
        self.entry_nama.delete(0, "end")
        self.combo_jurusan.set(self.JURUSAN_LIST[0])
        self.entry_angkatan.delete(0, "end")
        self.entry_email.delete(0, "end")

        for item in self.tree.selection():
            self.tree.selection_remove(item)

        self.btn_simpan.configure(state="normal")
        self.btn_update.configure(state="disabled")
        self.btn_hapus.configure(state="disabled")