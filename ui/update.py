"""
RZ Upscaller - Update Notification UI
GitHub-based update system. No license screen.
"""

import customtkinter as ctk
import threading
import logging
from ui.theme import COLORS
from core.auto_updater import (
    check_for_updates, download_update,
    apply_update_and_restart, is_frozen, CURRENT_VERSION,
)

logger = logging.getLogger(__name__)


class UpdateMixin:
    """Mixin for update checking and notification popup."""

    def _check_for_updates(self):
        """Check for updates in background thread."""
        def _do_check():
            try:
                result = check_for_updates()
                if result:
                    self.after(0, lambda: self._show_update_popup(result))
            except Exception as e:
                logger.warning(f"Update check error: {e}")

        threading.Thread(target=_do_check, daemon=True).start()

    def _show_update_popup(self, update_info):
        """Show update notification popup."""
        version = update_info["version"]
        notes = update_info.get("release_notes", "")
        mandatory = update_info.get("is_mandatory", False)
        download_url = update_info["download_url"]

        popup = ctk.CTkToplevel(self)
        popup.title("Update Available" if not mandatory else "⚠️ Update Required")
        popup.geometry("460x340")
        popup.resizable(False, False)
        popup.configure(fg_color=COLORS["bg_darkest"])
        popup.transient(self)
        popup.grab_set()

        if mandatory:
            popup.protocol("WM_DELETE_WINDOW", lambda: None)

        # Content
        frame = ctk.CTkFrame(popup, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24, pady=20)

        icon = "⚠️" if mandatory else "🚀"
        title = "Update Wajib!" if mandatory else "Update Tersedia!"
        ctk.CTkLabel(
            frame, text=f"{icon} {title}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["error"] if mandatory else COLORS["neon_blue"],
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            frame,
            text=f"v{CURRENT_VERSION}  →  v{version}",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_primary"],
        ).pack(pady=(0, 12))

        if notes:
            clean_notes = notes.replace("[MANDATORY]", "").strip()
            if clean_notes:
                notes_box = ctk.CTkTextbox(
                    frame, height=100, fg_color=COLORS["bg_input"],
                    text_color=COLORS["text_secondary"],
                    font=ctk.CTkFont(size=11), corner_radius=8,
                    border_width=1, border_color=COLORS["border"],
                )
                notes_box.pack(fill="x", pady=(0, 16))
                notes_box.insert("1.0", clean_notes)
                notes_box.configure(state="disabled")

        # Buttons
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x")

        update_btn = ctk.CTkButton(
            btn_frame, text="📥 Update Sekarang",
            fg_color=COLORS["accent_blue"], hover_color=COLORS["neon_blue"],
            font=ctk.CTkFont(size=13, weight="bold"), height=40, corner_radius=8,
            command=lambda: self._do_update(popup, update_btn, download_url),
        )
        update_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        if mandatory:
            ctk.CTkButton(
                btn_frame, text="Keluar",
                fg_color=COLORS["bg_input"], hover_color=COLORS["bg_card_hover"],
                text_color=COLORS["error"],
                font=ctk.CTkFont(size=12), height=40, corner_radius=8,
                command=lambda: self.destroy(),
            ).pack(side="left", expand=True, fill="x")
        else:
            ctk.CTkButton(
                btn_frame, text="Nanti Saja",
                fg_color=COLORS["bg_input"], hover_color=COLORS["bg_card_hover"],
                text_color=COLORS["text_muted"],
                font=ctk.CTkFont(size=12), height=40, corner_radius=8,
                command=popup.destroy,
            ).pack(side="left", expand=True, fill="x")

    def _do_update(self, popup, btn, url):
        """Download and apply update."""
        if not is_frozen():
            btn.configure(text="⚠️ Dev mode — update manual", state="disabled")
            return

        btn.configure(text="⏳ Downloading...", state="disabled")

        def _download():
            def progress(pct, dl_mb, total_mb):
                self.after(0, lambda: btn.configure(
                    text=f"⏳ {dl_mb:.1f}/{total_mb:.1f} MB ({pct:.0f}%)"
                ))

            path = download_update(url, on_progress=progress)
            if path:
                self.after(0, lambda: self._apply_update(popup, path))
            else:
                self.after(0, lambda: btn.configure(
                    text="❌ Download gagal — coba lagi", state="normal"
                ))

        threading.Thread(target=_download, daemon=True).start()

    def _apply_update(self, popup, path):
        """Apply the update and restart."""
        success = apply_update_and_restart(path)
        if success:
            popup.destroy()
            self.destroy()
        else:
            logger.error("Failed to apply update")
