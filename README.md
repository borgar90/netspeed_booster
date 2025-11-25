# NetSpeed Booster – TCP/IP Optimizer (Windows)

NetSpeed Booster is a small desktop GUI for Windows 10/11 that helps you inspect and tweak system‑wide TCP/IP settings aimed at improving network throughput.  
It wraps the built‑in `netsh` command; it does **not** install drivers or third‑party services.

> ⚠️ Use at your own risk.  
> TCP/IP changes affect the whole system and may help or hurt performance depending on your hardware, drivers, and network. Always export a snapshot before applying changes.

---

## What the tool does

The app reads and changes a few Windows TCP parameters that are commonly tuned for throughput:

- Shows current TCP global parameters (`netsh int tcp show global`)
- Shows TCP heuristics (`netsh int tcp show heuristics`)
- Lets you export a text snapshot of these settings
- Applies a single “Throughput optimization” preset via `netsh`

### Throughput optimization preset

When you click **“Apply Throughput Optimization”**, the app runs these `netsh` commands:

- `autotuninglevel=normal`  
  - Enables dynamic receive window auto‑tuning (normal level), which helps better utilize high‑bandwidth, high‑latency connections.
- `rss=enabled`  
  - Enables Receive‑Side Scaling so multiple CPU cores can process network traffic in parallel, improving throughput on multi‑core systems.
- `rsc=enabled`  
  - Enables Receive Segment Coalescing, allowing the network stack to merge incoming packets and reduce CPU overhead.
- `ecncapability=disabled`  
  - Disables Explicit Congestion Notification. ECN can help in some environments but sometimes causes interoperability issues; disabling it is a conservative choice for compatibility.
- Optional: `congestionprovider=ctcp` (if you tick the CTCP checkbox)  
  - Tries to enable Compound TCP (CTCP) congestion control, which is more aggressive in filling available bandwidth. If your Windows version or drivers don’t support CTCP, the command will fail harmlessly.

All commands and their results are shown in the log area at the bottom of the window.

---

## Requirements

- Windows 10 or Windows 11
- Python 3.8+ installed and available in `PATH`
- Ability to run as Administrator (for applying changes)

The app uses only the Python standard library (`tkinter`, `subprocess`, etc.) plus the built‑in `netsh` tool.

---

## How to run

1. Open a terminal in this folder (e.g. `c:\Users\borga\Desktop\Dev\NetBoost`).
2. Start the app:

   ```bash
   python netspeed_booster.py
   ```

3. For **read‑only** use (viewing/exporting settings), normal user rights are enough.  
4. To **apply** the throughput preset you must run as Administrator, e.g.:
   - Right‑click your terminal or a shortcut to `python.exe` and choose **Run as administrator**, then run the script; or
   - Create a shortcut to `python netspeed_booster.py` and set it to run as admin.

---

## Typical workflow

1. Click **“Refresh Current Settings”** to see your current TCP configuration.
2. Click **“Export Settings Snapshot”** and save a backup file.
3. (Optional) Tick **“Also try enabling CTCP…”** if you want to try CTCP.
4. Click **“Apply Throughput Optimization”** (requires admin).
5. Reboot Windows so all changes fully take effect.
6. Test your network (downloads, games, speed tests) and decide whether to keep the changes.

If you are unhappy with the results, you can manually restore the previous settings by re‑applying the values from your snapshot using `netsh` in an elevated command prompt.

---

## Safety and limitations

- The app only touches a small subset of TCP global settings; it does **not** modify NIC driver options, firewall rules, registry keys, or router settings.
- It does not automatically “undo” changes; restoring is a manual process based on your snapshot.
- Network performance depends on many factors (ISP, Wi‑Fi quality, server load, etc.), so this tool cannot guarantee higher speeds in every situation.

---

## Packaging as an .exe (optional)

If you want a standalone executable, you can use a tool like **PyInstaller**:

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile netspeed_booster.py
```

This will produce an `.exe` in the `dist` folder that you can run or pin to your Start menu (still requires “Run as administrator” for applying changes).

