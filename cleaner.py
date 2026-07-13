#!/usr/bin/env python3
"""Mac-Disk-Cleaner - visual disk space analyzer & cleaner."""

import os
import sys
import json
import shutil
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime

HOME = str(Path.home())

SCAN_GROUPS = [
    {
        "name": "🧪 Rust / Cargo 编译产物",
        "paths": [
            f"{HOME}/Desktop/AIXBOX/AIX32D/32Dreamer/target",
            f"{HOME}/.rustup",
            f"{HOME}/.cargo/registry",
        ],
        "info": "cargo clean 可释放，可重建",
    },
    {
        "name": "📱 Xcode 缓存 (iOS DeviceSupport / DerivedData)",
        "paths": [
            f"{HOME}/Library/Developer/Xcode/iOS DeviceSupport",
            f"{HOME}/Library/Developer/Xcode/DerivedData",
            f"{HOME}/Library/Developer/Xcode/DocumentationCache",
            f"{HOME}/Library/Developer/CoreSimulator",
        ],
        "info": "不连设备/不频繁编译可删",
    },
    {
        "name": "📦 克隆的 GitHub 仓库 (obsidian/github)",
        "paths": [
            f"{HOME}/Desktop/obsidian/tomxyl-notes/github",
        ],
        "info": "本地 git 克隆，可清理或 git gc 瘦身",
    },
    {
        "name": "🎵 音乐缓存 (SodaMusic)",
        "paths": [
            f"{HOME}/Library/Application Support/SodaMusic/LunaCacheV2",
        ],
        "info": "播放缓存，可安全删除",
    },
    {
        "name": "🌐 浏览器缓存 (Chrome)",
        "paths": [
            f"{HOME}/Library/Caches/Google",
            f"{HOME}/Library/Application Support/Google/Chrome",
        ],
        "info": "Chrome 缓存 + 用户数据",
    },
    {
        "name": "💬 微信缓存",
        "paths": [
            f"{HOME}/Library/Containers/com.tencent.xinWeChat",
        ],
        "info": "微信 App 容器数据",
    },
    {
        "name": "🤖 Ollama AI 模型",
        "paths": [
            f"{HOME}/.ollama",
        ],
        "info": "AI 模型文件（含 20GB 下载残片）",
    },
    {
        "name": "📦 Hermes Agent 状态",
        "paths": [
            f"{HOME}/.hermes",
        ],
        "info": "Hermes agent 会话/配置数据",
    },
    {
        "name": "📦 Bun / npm / pnpm 缓存",
        "paths": [
            f"{HOME}/.bun",
            f"{HOME}/.npm",
            f"{HOME}/Library/pnpm",
        ],
        "info": "Node.js 包管理器缓存",
    },
    {
        "name": "📦 Gradle / NuGet / DotNet 缓存",
        "paths": [
            f"{HOME}/.gradle/caches",
            f"{HOME}/.nuget",
            f"{HOME}/.dotnet",
        ],
        "info": "构建工具缓存",
    },
    {
        "name": "🎮 Unreal Engine 引擎 (Shared/Epic Games)",
        "paths": [
            "/Users/Shared/Epic Games/UE_5.8",
            "/Users/Shared/Epic Games/Twinmotion2026.1",
        ],
        "info": "Unreal Engine + Twinmotion（不用 UE 开发可删）",
    },
    {
        "name": "📦 .lingma / .trae IDE 缓存",
        "paths": [
            f"{HOME}/.lingma",
            f"{HOME}/.trae",
        ],
        "info": "灵码 / Trae IDE 插件数据",
    },
    {
        "name": "🧹 .cache 系统缓存",
        "paths": [
            f"{HOME}/.cache",
        ],
        "info": "通用系统缓存（安全可清）",
    },
    {
        "name": "📦 Homebrew / Anaconda (系统级)",
        "paths": [
            "/opt/homebrew/Library/Caches/Homebrew",
            f"{HOME}/Library/Caches/Homebrew",
        ],
        "info": "Homebrew 下载缓存（不删 brew 本身）",
    },
    {
        "name": "🗑️ Lima / Colima VM 残留",
        "paths": [
            f"{HOME}/.lima",
            f"{HOME}/.colima",
            f"{HOME}/.cache/lima",
            f"{HOME}/Library/Caches/lima",
            f"{HOME}/Library/Caches/colima",
        ],
        "info": "容器运行时 VM 数据（已删除实例的残留）",
    },
    {
        "name": "🎮 Genymotion / Epic / 其他应用缓存",
        "paths": [
            f"{HOME}/.Genymobile",
            f"{HOME}/Library/Application Support/Epic",
            f"{HOME}/Library/Caches/com.epicgames.TwinmotionCookedEditor",
        ],
        "info": "模拟器和游戏平台数据",
    },
    {
        "name": "🧹 系统缓存 (Library/Caches)",
        "paths": [
            f"{HOME}/Library/Caches",
        ],
        "info": "macOS 应用缓存（谨慎）",
    },
    {
        "name": "📝 Claude Code 缓存",
        "paths": [
            f"{HOME}/.claude/context-mode/content",
        ],
        "info": "Claude Code 会话缓存",
    },
]


def get_size(path):
    """Get total size of a path in bytes."""
    path = str(path)
    if not os.path.exists(path):
        return 0
    try:
        if os.path.isfile(path) or os.path.islink(path):
            return os.path.getsize(path)
        total = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    if os.path.islink(fp):
                        continue
                    total += os.path.getsize(fp)
                except (OSError, PermissionError):
                    pass
            # Limit how many directories we walk for very large trees
            if total > 50 * 1024**3:  # 50GB cap per path
                break
        return total
    except (OSError, PermissionError):
        return 0


def format_size(bytes_val):
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024**2:
        return f"{bytes_val / 1024:.1f} KB"
    elif bytes_val < 1024**3:
        return f"{bytes_val / 1024**2:.1f} MB"
    else:
        return f"{bytes_val / 1024**3:.1f} GB"


def format_size_precise(bytes_val):
    if bytes_val < 1024:
        return f"{bytes_val} B"
    elif bytes_val < 1024**2:
        return f"{bytes_val / 1024:.1f} KB"
    elif bytes_val < 1024**3:
        return f"{bytes_val / 1024**2:.1f} MB"
    else:
        gb = bytes_val / 1024**3
        return f"{gb:.2f} GB"


def human_time(seconds):
    if seconds < 60:
        return f"{seconds:.0f}s"
    return f"{seconds / 60:.0f}m {seconds % 60:.0f}s"


class DiskCleanerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Mac Disk Cleaner")
        self.root.geometry("900x700")
        self.root.minsize(700, 500)

        try:
            self.root.iconname("🧹")
        except:
            pass

        self.results = []
        self.selected_vars = {}
        self.scanning = False

        self.setup_ui()
        self.update_disk_bar()

    def setup_ui(self):
        # Header
        header = ttk.Frame(self.root, padding=12)
        header.pack(fill="x")

        ttk.Label(header, text="🧹 Mac Disk Cleaner", font=("", 18, "bold")).pack(
            side="left"
        )
        self.scan_btn = ttk.Button(header, text="🔍 扫描", command=self.start_scan)
        self.scan_btn.pack(side="right", padx=4)
        self.clean_btn = ttk.Button(
            header,
            text="🗑️ 清理选中",
            command=self.confirm_clean,
            state="disabled",
        )
        self.clean_btn.pack(side="right", padx=4)
        self.select_all_btn = ttk.Button(
            header, text="全选", command=self.toggle_select_all
        )
        self.select_all_btn.pack(side="right", padx=4)

        # Disk space bar
        self.disk_frame = ttk.Frame(self.root, padding=(12, 0))
        self.disk_frame.pack(fill="x")
        self.disk_label = ttk.Label(self.disk_frame, text="")
        self.disk_label.pack(fill="x")
        self.disk_canvas = tk.Canvas(self.disk_frame, height=24, highlightthickness=0)
        self.disk_canvas.pack(fill="x", pady=(2, 8))

        # Main content: tree
        tree_frame = ttk.Frame(self.root, padding=12)
        tree_frame.pack(fill="both", expand=True)

        columns = ("select", "category", "size", "details")
        self.tree = ttk.Treeview(
            tree_frame, columns=columns, show="tree headings", height=20
        )
        self.tree.heading("select", text="☐")
        self.tree.heading("category", text="分类")
        self.tree.heading("size", text="大小")
        self.tree.heading("details", text="说明")

        self.tree.column("select", width=40, anchor="center")
        self.tree.column("category", width=280)
        self.tree.column("size", width=120, anchor="e")
        self.tree.column("details", width=400)

        self.tree.tag_configure("scannable", foreground="#1a73e8")
        self.tree.tag_configure("nofile", foreground="#999")
        self.tree.tag_configure("total", font=("", 10, "bold"))

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)

        # Status bar
        self.status_bar = ttk.Frame(self.root, padding=(12, 4))
        self.status_bar.pack(fill="x")
        self.status_label = ttk.Label(self.status_bar, text="就绪")
        self.status_label.pack(side="left")
        self.progress = ttk.Progressbar(
            self.status_bar, mode="indeterminate", length=120
        )

    def update_disk_bar(self):
        try:
            result = subprocess.run(
                ["df", "-h", "/System/Volumes/Data"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            parts = result.stdout.strip().split("\n")[1].split()
            total_str, used_str, avail_str, pct_str = parts[1:5]
            pct = int(pct_str.replace("%", ""))
            used_num = float(used_str.replace("Gi", "").replace("Ti", ""))
            total_num = float(total_str.replace("Gi", "").replace("Ti", ""))

            self.disk_label.config(
                text=f"Data 卷: {used_str} / {total_str} 已用 ({pct_str}), 可用 {avail_str}"
            )
            self.disk_canvas.delete("all")
            w = self.disk_canvas.winfo_width() or 800
            bar_w = max(w - 4, 100)

            colors = ["#34a853", "#fbbc04", "#ea4335"]
            color = colors[0] if pct < 70 else colors[1] if pct < 90 else colors[2]

            fill = pct / 100.0
            self.disk_canvas.create_rectangle(
                2, 2, 2 + bar_w * fill, 22, fill=color, outline="", tags="fill"
            )
            self.disk_canvas.create_text(
                bar_w / 2 + 2,
                12,
                text=f"{pct}%",
                fill="white" if pct > 50 else "black",
                font=("", 10, "bold"),
            )
            self.disk_canvas.create_rectangle(
                2, 2, bar_w + 2, 22, outline="#ccc", tags="border"
            )
        except Exception:
            self.disk_label.config(text="无法读取磁盘信息")

    def start_scan(self):
        if self.scanning:
            return
        self.scanning = True
        self.scan_btn.config(state="disabled")
        self.clean_btn.config(state="disabled")
        self.status_label.config(text="扫描中...")
        self.progress.pack(side="right")
        self.progress.start()
        self.tree.delete(*self.tree.get_children())
        self.results = []
        self.selected_vars = {}

        threading.Thread(target=self._scan_thread, daemon=True).start()

    def _scan_thread(self):
        self.results = []
        total_groups = len(SCAN_GROUPS)

        for i, group in enumerate(SCAN_GROUPS):
            if not self.scanning:
                break

            total_size = 0
            item_paths = []
            for p in group["paths"]:
                size = get_size(p)
                total_size += size
                item_paths.append({"path": p, "size": size})

            self.results.append(
                {
                    "name": group["name"],
                    "info": group["info"],
                    "total_size": total_size,
                    "items": item_paths,
                }
            )

            self.root.after(0, self._update_tree_item, i, self.results[-1])

        self.root.after(0, self._scan_done)

    def _update_tree_item(self, idx, result):
        var = tk.BooleanVar(value=True)
        self.selected_vars[idx] = var

        tag = "nofile" if result["total_size"] == 0 else "scannable"
        iid = f"group_{idx}"
        self.tree.insert(
            "",
            "end",
            iid=iid,
            values=(
                "☑" if var.get() else "☐",
                result["name"],
                format_size(result["total_size"]),
                result["info"],
            ),
            tags=(tag,),
        )
        # Sub-items
        for item in result["items"]:
            p = item["path"]
            short = p.replace(HOME, "~")
            self.tree.insert(
                iid,
                "end",
                values=("", f"  {short}", format_size(item["size"]), ""),
                tags=("sub",),
            )

    def _scan_done(self):
        self.scanning = False
        self.progress.stop()
        self.progress.pack_forget()
        self.scan_btn.config(state="normal")

        total_cleanable = sum(r["total_size"] for r in self.results)
        self.status_label.config(
            text=f"扫描完成 - 共发现 {len(self.results)} 类，"
            f"可清理空间约 {format_size(total_cleanable)}"
        )

        # Add total row
        self.tree.insert(
            "",
            "end",
            values=(
                "",
                "合计可清理",
                format_size(total_cleanable),
                "",
            ),
            tags=("total",),
        )

        self.update_disk_bar()
        self._update_clean_btn()

    def on_tree_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region == "heading":
            col = self.tree.identify_column(event.x)
            if col == "#0" or col == "#1":
                pass  # Could toggle all from header
        item = self.tree.identify_row(event.y)
        if item and item.startswith("group_"):
            idx = int(item.split("_")[1])
            if idx in self.selected_vars:
                var = self.selected_vars[idx]
                var.set(not var.get())
                self.tree.set(item, "select", "☑" if var.get() else "☐")
                self._update_clean_btn()

    def toggle_select_all(self):
        if not self.selected_vars:
            return
        any_checked = any(v.get() for v in self.selected_vars.values())
        new_val = not any_checked
        for idx, var in self.selected_vars.items():
            var.set(new_val)
            self.tree.set(f"group_{idx}", "select", "☑" if new_val else "☐")
        self._update_clean_btn()

    def _update_clean_btn(self):
        selected = [
            r
            for i, r in enumerate(self.results)
            if i in self.selected_vars and self.selected_vars[i].get()
        ]
        total = sum(r["total_size"] for r in selected)
        has_real = any(r["total_size"] > 0 for r in selected)
        if selected and has_real:
            self.clean_btn.config(
                state="normal",
                text=f"🗑️ 清理选中 ({format_size(total)})",
            )
        else:
            self.clean_btn.config(state="disabled", text="🗑️ 清理选中")

    def confirm_clean(self):
        selected = [
            r
            for i, r in enumerate(self.results)
            if i in self.selected_vars and self.selected_vars[i].get()
        ]
        if not selected:
            return

        details = []
        total = 0
        for r in selected:
            s = r["total_size"]
            if s > 0:
                details.append(f"  • {r['name']}: {format_size(s)}")
                total += s

        if not details:
            messagebox.showinfo("提示", "选中的项目没有可清理的文件")
            return

        msg = (
            f"确定删除以下 {len(details)} 项（共 {format_size(total)}）？\n\n"
            + "\n".join(details)
            + "\n\n⚠️ 此操作不可撤销！"
        )

        if messagebox.askyesno("确认清理", msg, icon="warning"):
            self.execute_clean(selected)

    def execute_clean(self, selected):
        self.clean_btn.config(state="disabled")
        self.scan_btn.config(state="disabled")
        self.status_label.config(text="清理中...")
        self.progress.pack(side="right")
        self.progress.start()

        threading.Thread(
            target=self._clean_thread, args=(selected,), daemon=True
        ).start()

    def _clean_thread(self, selected):
        freed = 0
        logs = []

        for r in selected:
            for item in r["items"]:
                p = item["path"]
                size = item["size"]
                if size == 0 or not os.path.exists(p):
                    continue
                try:
                    if os.path.isfile(p) or os.path.islink(p):
                        os.remove(p)
                    else:
                        shutil.rmtree(p, ignore_errors=True)
                    freed += size
                    logs.append(f"✓ {p.replace(HOME, '~')} ({format_size(size)})")
                except Exception as e:
                    logs.append(f"✗ {p.replace(HOME, '~')}: {e}")

        self.root.after(0, self._clean_done, freed, logs)

    def _clean_done(self, freed, logs):
        self.scanning = False
        self.progress.stop()
        self.progress.pack_forget()
        self.scan_btn.config(state="normal")
        self.update_disk_bar()

        self.status_label.config(text=f"清理完成！释放 {format_size(freed)}")

        # Show result dialog
        summary = "\n".join(logs[-20:])  # last 20
        log_path = f"{HOME}/Desktop/Mac-Disk-Cleaner/clean_log.txt"
        with open(log_path, "w") as f:
            f.write(f"Mac Disk Cleaner - {datetime.now()}\n")
            f.write(f"Freed: {format_size_precise(freed)}\n\n")
            f.write("\n".join(logs))

        result_msg = f"✅ 释放空间: {format_size(freed)}\n\n{summary[:1500]}"
        if len(summary) > 1500:
            result_msg += "\n...(完整日志见桌面 clean_log.txt)"

        messagebox.showinfo("清理完成", result_msg)

        # Rescan
        self.tree.delete(*self.tree.get_children())
        self.results = []
        self.selected_vars = {}
        self.start_scan()

    def run(self):
        self.root.after(500, self.start_scan)
        self.root.mainloop()


if __name__ == "__main__":
    app = DiskCleanerApp()
    app.run()
