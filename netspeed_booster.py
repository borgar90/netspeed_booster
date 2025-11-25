import ctypes
import os
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk


APP_TITLE = "NetSpeed Booster – TCP/IP Optimizer"


def is_admin() -> bool:
    if os.name != "nt":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def run_netsh(args):
    try:
        completed = subprocess.run(
            ["netsh"] + list(args),
            capture_output=True,
            text=True,
            shell=False,
            encoding="utf-8",
            errors="replace",
        )
        output = (completed.stdout or "").strip()
        error = (completed.stderr or "").strip()
        return completed.returncode, output, error
    except FileNotFoundError:
        return 1, "", "'netsh' command was not found. This tool requires Windows."
    except Exception as exc:
        return 1, "", f"Error running netsh: {exc}"


class NetSpeedBoosterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("960x640")
        self.minsize(840, 520)

        self.is_admin = is_admin()
        self.ctcp_enabled_var = tk.BooleanVar(value=False)

        self._build_ui()
        self._refresh_settings()

    def _build_ui(self) -> None:
        top_frame = ttk.Frame(self, padding=(10, 10))
        top_frame.pack(fill="x")

        system_text = f"System: {platform.system()} {platform.release()} ({platform.version()})"
        ttk.Label(top_frame, text=system_text).pack(anchor="w")

        admin_text = "Administrator: YES" if self.is_admin else "Administrator: NO (run as admin to apply changes)"
        admin_color = "green" if self.is_admin else "red"
        self.admin_label = ttk.Label(top_frame, text=admin_text, foreground=admin_color)
        self.admin_label.pack(anchor="w", pady=(2, 0))

        ttk.Label(
            top_frame,
            text="Note: This tool wraps built‑in Windows netsh TCP commands. "
                 "Use at your own risk and consider exporting a backup.",
            foreground="#555555",
            wraplength=900,
            justify="left",
        ).pack(anchor="w", pady=(6, 0))

        controls_frame = ttk.Frame(self, padding=(10, 5))
        controls_frame.pack(fill="x")

        ttk.Button(
            controls_frame,
            text="Refresh Current Settings",
            command=self._refresh_settings,
        ).pack(side="left", padx=(0, 5))

        ttk.Button(
            controls_frame,
            text="Export Settings Snapshot",
            command=self._export_snapshot,
        ).pack(side="left", padx=5)

        ttk.Button(
            controls_frame,
            text="Apply Throughput Optimization",
            command=self._apply_optimization,
        ).pack(side="left", padx=5)

        ttk.Button(
            controls_frame,
            text="Help",
            command=self._show_help,
        ).pack(side="right", padx=(5, 0))

        preset_frame = ttk.Frame(self, padding=(10, 0))
        preset_frame.pack(fill="x")

        ttk.Label(
            preset_frame,
            text="Throughput preset changes (applied via netsh):",
            font=("", 9, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            preset_frame,
            text=(
                "• Set TCP receive window auto‑tuning to 'normal'\n"
                "• Enable Receive‑Side Scaling (RSS)\n"
                "• Enable Receive Segment Coalescing (RSC)\n"
                "• Disable Explicit Congestion Notification (ECN)\n"
            ),
            justify="left",
        ).pack(anchor="w")

        ttk.Checkbutton(
            preset_frame,
            text="Also try enabling CTCP congestion control (if supported)",
            variable=self.ctcp_enabled_var,
        ).pack(anchor="w", pady=(2, 4))

        text_frame = ttk.Frame(self, padding=(10, 5))
        text_frame.pack(fill="both", expand=True)

        self.output_text = scrolledtext.ScrolledText(
            text_frame,
            wrap="none",
            height=25,
            font=("Consolas", 9),
        )
        self.output_text.pack(fill="both", expand=True)
        self.output_text.configure(state="disabled")

        self.status_var = tk.StringVar(value="Ready.")
        status_bar = ttk.Label(self, textvariable=self.status_var, anchor="w", relief="sunken")
        status_bar.pack(side="bottom", fill="x")

    def _set_status(self, text: str) -> None:
        self.status_var.set(text)
        self.update_idletasks()

    def _clear_output(self) -> None:
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.configure(state="disabled")

    def _append_output(self, text: str) -> None:
        self.output_text.configure(state="normal")
        self.output_text.insert("end", text + "\n")
        self.output_text.see("end")
        self.output_text.configure(state="disabled")

    def _refresh_settings(self) -> None:
        self._set_status("Querying current TCP settings...")
        self._clear_output()

        sections = []
        commands = [
            ("TCP Global Parameters", ["int", "tcp", "show", "global"]),
            ("TCP Heuristics", ["int", "tcp", "show", "heuristics"]),
        ]

        for title, args in commands:
            code, out, err = run_netsh(args)
            block_lines = [f"=== {title} ==="]
            if code == 0:
                if out:
                    block_lines.append(out)
                else:
                    block_lines.append("(no output)")
            else:
                block_lines.append(f"Command failed with exit code {code}.")
                if err:
                    block_lines.append(err)
            sections.append("\n".join(block_lines))

        snapshot_text = "\n\n".join(sections)
        self._append_output(snapshot_text)
        self._set_status("Settings refreshed.")

    def _export_snapshot(self) -> None:
        self._set_status("Collecting snapshot...")

        parts = []
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parts.append(f"NetSpeed Booster TCP/IP snapshot - {timestamp}")
        parts.append(f"System: {platform.system()} {platform.release()} ({platform.version()})")
        parts.append("")

        commands = [
            ("TCP Global Parameters", ["int", "tcp", "show", "global"]),
            ("TCP Heuristics", ["int", "tcp", "show", "heuristics"]),
        ]

        for title, args in commands:
            code, out, err = run_netsh(args)
            parts.append(f"=== {title} ===")
            if code == 0:
                parts.append(out or "(no output)")
            else:
                parts.append(f"Command failed with exit code {code}.")
                if err:
                    parts.append(err)
            parts.append("")

        content = "\n".join(parts)

        default_name = f"tcp_settings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        file_path = filedialog.asksaveasfilename(
            title="Save TCP/IP settings snapshot",
            defaultextension=".txt",
            initialfile=default_name,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not file_path:
            self._set_status("Snapshot export cancelled.")
            return

        try:
            Path(file_path).write_text(content, encoding="utf-8")
        except Exception as exc:
            messagebox.showerror("Error Saving File", f"Could not save snapshot:\n{exc}")
            self._set_status("Failed to save snapshot.")
            return

        self._append_output(f"\nSnapshot saved to: {file_path}")
        self._set_status(f"Snapshot saved to {file_path}")

    def _apply_optimization(self) -> None:
        if not self.is_admin:
            messagebox.showwarning(
                "Administrator Required",
                "Changing TCP/IP parameters requires administrator privileges.\n\n"
                "Please close this app and run it again as Administrator:\n"
                "Right‑click the script or shortcut and choose 'Run as administrator'.",
            )
            return

        self._set_status("Applying throughput optimization...")
        self._append_output("\n=== Applying throughput optimization preset ===")

        commands = [
            (["int", "tcp", "set", "global", "autotuninglevel=normal"],
             "Set TCP receive window auto‑tuning to 'normal'"),
            (["int", "tcp", "set", "global", "rss=enabled"],
             "Enable Receive‑Side Scaling (RSS)"),
            (["int", "tcp", "set", "global", "rsc=enabled"],
             "Enable Receive Segment Coalescing (RSC)"),
            (["int", "tcp", "set", "global", "ecncapability=disabled"],
             "Disable Explicit Congestion Notification (ECN)"),
        ]

        if self.ctcp_enabled_var.get():
            commands.append(
                (["int", "tcp", "set", "global", "congestionprovider=ctcp"],
                 "Enable CTCP congestion control (if supported)"),
            )

        for args, description in commands:
            self._append_output(f"\n> {description}")
            code, out, err = run_netsh(args)
            if code == 0:
                self._append_output("  Result: OK")
                if out:
                    self._append_output(out)
            else:
                self._append_output(f"  Result: FAILED (exit code {code})")
                if out:
                    self._append_output(out)
                if err:
                    self._append_output(err)

        self._set_status("Optimization commands executed. A reboot may be required.")
        messagebox.showinfo(
            "Optimization Complete",
            "Throughput optimization commands have been executed.\n\n"
            "For changes to fully take effect, you may need to restart Windows.",
        )
        self._refresh_settings()

    def _show_help(self) -> None:
        messagebox.showinfo(
            "NetSpeed Booster Help",
            (
                "NetSpeed Booster is a simple wrapper around Windows 'netsh' TCP commands.\n\n"
                "• 'Refresh Current Settings' reads your current TCP global and heuristics parameters.\n"
                "• 'Export Settings Snapshot' saves the current values to a text file.\n"
                "• 'Apply Throughput Optimization' applies a preset aimed at maximizing throughput.\n\n"
                "Changes affect system‑wide TCP/IP behavior and require administrator rights.\n"
                "You use this tool at your own risk. Always export a snapshot before making changes."
            ),
        )


def main() -> None:
    if os.name != "nt":
        messagebox.showerror(
            "Unsupported Platform",
            "This tool is designed for Windows and uses 'netsh', which is not available on this system.",
        )
        sys.exit(1)

    app = NetSpeedBoosterApp()
    app.mainloop()


if __name__ == "__main__":
    main()

