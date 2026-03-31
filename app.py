"""
RZ Upscaller - Desktop Application
Media Upscaler (Colab GPU + Local GPU/CPU)
Built with CustomTkinter

Main entry point — single-page app, no navigation needed.
No license/subscription required.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False
from PIL import Image, ImageTk
import threading
import os
import sys
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import core.database as db
from core.auto_updater import CURRENT_VERSION
from core.dependency_checker import ensure_dependencies

from ui.theme import COLORS
from ui.update import UpdateMixin
from ui.header import HeaderMixin
from ui.upscaler import UpscalerMixin

logger = logging.getLogger(__name__)


class RZUpscaller(
    UpdateMixin,
    HeaderMixin,
    UpscalerMixin,
    ctk.CTk,
    TkinterDnD.DnDWrapper if HAS_DND else object,
):
    def __init__(self):
        super().__init__()
        if HAS_DND:
            self.TkdndVersion = TkinterDnD._require(self)

        # ─── Window Setup ────────────────────────────────────────────────
        self.title("⚡ RZ Upscaller — Media Upscaler")
        self.geometry("1280x820")
        self.minsize(1100, 700)
        self.configure(fg_color=COLORS["bg_darkest"])

        # ─── App Icon ────────────────────────────────────────────────────
        try:
            if getattr(sys, 'frozen', False):
                base_path = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
            else:
                base_path = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(base_path, "icon.ico")
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
                self.after(200, lambda: self.iconbitmap(icon_path))
        except Exception:
            pass

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ─── Build UI ────────────────────────────────────────────────────
        self._build_ui()

        # ─── Save settings on close ──────────────────────────────────────
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # ─── Check for updates (background) ──────────────────────────────
        self.after(1500, self._check_for_updates)

        # ─── Ensure FFmpeg & RealESRGAN are available ─────────────────────
        self.after(2000, self._ensure_dependencies)

    def _on_close(self):
        """Save settings and exit."""
        if hasattr(self, 'upscale_output_path'):
            db.save_setting("upscaler_output_path", self.upscale_output_path)
        self.destroy()

    def _ensure_dependencies(self):
        """Check and auto-download FFmpeg & RealESRGAN if missing."""
        def _on_status(msg):
            if msg:
                logger.info("Dependency: %s", msg)
        ensure_dependencies(on_status=_on_status)

    def _build_ui(self):
        """Build the complete user interface."""
        self.main_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_darkest"])
        self.main_frame.pack(fill="both", expand=True)

        # Header
        self._build_header()

        # Upscaler page (fills entire window — no navigation needed)
        page_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        page_container.pack(fill="both", expand=True)
        page_container.grid_rowconfigure(0, weight=1)
        page_container.grid_columnconfigure(0, weight=1)

        self._build_upscaler_page(page_container)
        self.upscaler_page_frame.grid(row=0, column=0, sticky="nsew")


if __name__ == "__main__":
    app = RZUpscaller()
    app.mainloop()
