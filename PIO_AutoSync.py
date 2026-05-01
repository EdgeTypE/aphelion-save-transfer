import os
import struct
import shutil
import re
from datetime import datetime

# --- SETTINGS ---
LOCAL_APP_DATA = os.environ.get('LOCALAPPDATA')
XBOX_WGS_ROOT = os.path.join(LOCAL_APP_DATA, r'Packages\DONTNODEntertainment.Pioneer-P10_1t8sv8k1cftdw\SystemAppData\wgs')
STEAM_PATH = os.path.join(LOCAL_APP_DATA, r'PIO\Saved\SaveGames')

def get_xbox_mapping():
    """Ultra-resilient keyword-to-GUID proximity mapping."""
    if not os.path.exists(XBOX_WGS_ROOT): return {}
    dirs = [d for d in os.listdir(XBOX_WGS_ROOT) if len(d) > 10 and os.path.isdir(os.path.join(XBOX_WGS_ROOT, d))]
    if not dirs: return {}
    wgs_dir = os.path.join(XBOX_WGS_ROOT, dirs[0])
    index_path = os.path.join(wgs_dir, 'containers.index')
    if not os.path.exists(index_path): return {}
    
    mapping = {}
    try:
        with open(index_path, 'rb') as f:
            data = f.read()

        # Find all UTF-16 strings that look like our slot names
        keywords = [b'P\x00I\x00O\x00A\x00S\x00', b'U\x00s\x00e\x00r\x00', b'M\x00a\x00c\x00h\x00', b'P\x00I\x00O\x00C\x00o\x00', b'P\x00I\x00O\x00A\x00c\x00']
        
        for keyword in keywords:
            for m in re.finditer(keyword, data):
                # Extract the full name
                start = m.start()
                # Find length of string (4 bytes before string start usually)
                try:
                    # Search forward for the first GUID-looking block after this name
                    # GUIDs in index are usually 16 bytes after some metadata
                    search_area = data[start:start+256]
                    
                    # Get the string name first
                    name_bytes = bytearray()
                    for i in range(start, len(data), 2):
                        if data[i] == 0 and (i+1 >= len(data) or data[i+1] == 0): break
                        name_bytes.append(data[i]); name_bytes.append(data[i+1])
                    name = name_bytes.decode('utf-16le', errors='ignore').strip()

                    # Now scan all folders to see if their GUID matches anything in this search area
                    for folder in os.listdir(wgs_dir):
                        if len(folder) != 32: continue
                        d1, d2, d3 = int(folder[0:8], 16), int(folder[8:12], 16), int(folder[12:16], 16)
                        d4 = bytes.fromhex(folder[16:32])
                        guid_bin = struct.pack('<IHH', d1, d2, d3) + d4
                        
                        if guid_bin in search_area:
                            f_path = os.path.join(wgs_dir, folder)
                            dfiles = [df for df in os.listdir(f_path) if not df.startswith('container')]
                            if dfiles:
                                mapping[name] = os.path.join(f_path, dfiles[0])
                except: continue
    except: pass
    return mapping

def sync():
    print("="*60)
    print(" PIO / APHELION XBOX -> STEAM SYNC TOOL (V7.0 - ULTIMATE)")
    print("="*60)

    mapping = get_xbox_mapping()
    if not mapping:
        print("[-] Error: Mapping failed. Check Xbox save folder.")
        return

    if not os.path.exists(STEAM_PATH): os.makedirs(STEAM_PATH, exist_ok=True)
    
    # Steam Target
    target_pioas = "PIOAS00000011777469162.sav"
    existing = [f for f in os.listdir(STEAM_PATH) if f.startswith('PIOAS') and f.endswith('.sav')]
    if existing: target_pioas = existing[0]

    # Process Transfers (Exclude Achievements from Main Save)
    pioas_list = [{'n': n, 'p': p, 't': os.path.getmtime(p)} for n, p in mapping.items() if n.startswith('PIOAS') and 'Achievement' not in n]
    pioas_list.sort(key=lambda x: x['t'], reverse=True)
    main_save = pioas_list[0] if pioas_list else None

    sync_list = [
        (main_save, target_pioas),
        ({'n': 'UserSettings', 'p': mapping.get('UserSettings')}, "UserSettings.sav"),
        ({'n': 'MachineSettings', 'p': mapping.get('MachineSettings')}, "MachineSettings.sav"),
        ({'n': 'PIOCollectibles', 'p': mapping.get('PIOCollectibles')}, "PIOCollectibles.sav")
    ]

    print("\n--- Synchronizing ---")
    count = 0
    for src, target in sync_list:
        path = src['p'] if isinstance(src, dict) else src
        name = src['n'] if isinstance(src, dict) else target
        if path and os.path.exists(path):
            shutil.copy2(path, os.path.join(STEAM_PATH, target))
            print(f"[OK] {name:25} -> {target}")
            count += 1
        else:
            print(f"[ ] Not Found: {target}")

    if count > 0:
        print(f"\n[SUCCESS] Sync completed. Enjoy!")
    else:
        print("\n[-] Error: No relevant files found.")
    print("="*60)

if __name__ == "__main__":
    sync()
