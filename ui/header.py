"""
RZ Upscaller - Header UI
Simplified header. No license info, no machine ID.
"""

import customtkinter as ctk
import os
import sys
from ui.theme import COLORS
from core.auto_updater import CURRENT_VERSION


class HeaderMixin:
    """Mixin that builds the top header bar."""

    def _build_header(self):
        header = ctk.CTkFrame(
            self.main_frame,
            fg_color=COLORS["bg_dark"],
            corner_radius=0,
            height=48,
        )
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        inner = ctk.CTkFrame(header, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16)

        # App title
        ctk.CTkLabel(
            inner,
            text="⚡ RZ Upscaller",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=COLORS["neon_blue"],
        ).pack(side="left", pady=8)

        # Version badge
        ctk.CTkLabel(
            inner,
            text=f"v{CURRENT_VERSION}",
            font=ctk.CTkFont(size=10),
            text_color=COLORS["text_muted"],
            fg_color=COLORS["bg_input"],
            corner_radius=6,
            width=50,
            height=22,
        ).pack(side="left", padx=(8, 0), pady=8)

        # Separator
        ctk.CTkFrame(
            header, fg_color=COLORS["border"], height=1, corner_radius=0
        ).pack(side="bottom", fill="x")
