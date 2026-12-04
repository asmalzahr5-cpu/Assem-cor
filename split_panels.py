import time
import random
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()
palette = [
    "bright_green",
    "bright_cyan",
    "bright_magenta",
    "bright_yellow",
    "bright_red",
    "green",
    "cyan",
    "yellow",
]

left_items = [
    "kernel_io", "net_sync", "buf_pool", "proc_01", "auth_mux",
    "dma_bus", "irq_line", "sock_srv", "cron_job", "sys_log",
    "cache_rw", "pipe_09", "fs_mount", "sec_ring", "time_clk",
]

cmd_rows = [
    ("F1", "scan_nodes", "active"),
    ("F2", "flush_buf", "ready"),
    ("F3", "trace_pkt", "live"),
    ("F4", "map_ports", "sync"),
    ("F5", "dump_hex", "idle"),
    ("F6", "ping_mesh", "ok"),
    ("F7", "tune_freq", "boost"),
    ("F8", "reset_cnt", "armed"),
]

def build_screen():
    root = Layout()
    root.split_row(
        Layout(name="left_col", ratio=1),
        Layout(name="right_col", ratio=2),
    )
    root["right_col"].split_column(
        Layout(name="top_right", ratio=1),
        Layout(name="bottom_right", ratio=2),
    )

    # المربع الأيسر: أعمدة وقوائم مشابهة للعمود الأيسر في الصورة
    left_tbl = Table(show_header=False, box=None, expand=True, pad_edge=False)
    left_tbl.add_column("A", style="bold green")
    left_tbl.add_column("B", style="bold cyan")
    left_tbl.add_column("C", style="bold yellow")
    for _ in range(14):
        left_tbl.add_row(
            random.choice(left_items),
            f"{random.randint(10, 99)}.{random.randint(1, 9)}",
            random.choice(["ON", "RUN", "SYN", "RDY"]),
        )

    # المربع العلوي الأيمن: أرقام ومؤشرات شبيهة بالجزء العلوي الأيمن
    top_tbl = Table(show_header=False, box=None, expand=True, pad_edge=False)
    for col_idx in range(6):
        top_tbl.add_column(f"C{col_idx}", style=random.choice(palette))
    for _ in range(5):
        top_tbl.add_row(*[f"{random.randint(100, 9999)}" for _ in range(6)])

    # المربع السفلي الأيمن: قائمة أوامر وحالات متعددة الألوان
    bot_txt = Text()
    for key, act, st in cmd_rows:
        c_key = random.choice(palette)
        c_act = random.choice(palette)
        c_st = random.choice(palette)
        cur_st = random.choice(["LIVE", "SYNC", "LOCK", "OK"]) if random.random() < 0.35 else st
        bot_txt.append(f" {key:<4} ", style=f"bold {c_key}")
        bot_txt.append(f"{act:<14} ", style=f"bold {c_act}")
        bot_txt.append(f"[{cur_st.upper()}]\n", style=f"bold {c_st}")

    root["left_col"].update(
        Panel(left_tbl, border_style=random.choice(palette), padding=(0, 1))
    )
    root["top_right"].update(
        Panel(top_tbl, border_style=random.choice(palette), padding=(0, 1))
    )
    root["bottom_right"].update(
        Panel(bot_txt, border_style=random.choice(palette), padding=(0, 1))
    )
    return root

with Live(build_screen(), console=console, refresh_per_second=6, screen=True) as live:
    while True:
        time.sleep(0.25)
        live.update(build_screen())
