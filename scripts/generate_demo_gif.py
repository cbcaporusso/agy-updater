#!/usr/bin/env python3
"""
Generates an illustrative terminal demo GIF for agy-updater.
Styled in the aesthetic of modern developer tools (Charm, Starship, Astral).
"""

import os
import shutil
import tempfile
import subprocess
from PIL import Image, ImageDraw, ImageFont

# Dimensions
WIDTH = 800
HEIGHT = 540

# Color Palette (Tokyo Night / Modern GitHub Dark)
BG_CANVAS = (13, 17, 23, 255)       # GitHub native dark canvas
WIN_BG = (18, 20, 29, 255)          # Terminal background
WIN_BORDER = (48, 54, 76, 255)      # Terminal outline
TITLEBAR_BG = (26, 29, 42, 255)     # Title bar
TITLEBAR_LINE = (42, 47, 66, 255)   # Title bar separator

# Window controls
BTN_RED = (255, 95, 86, 255)
BTN_YELLOW = (255, 189, 46, 255)
BTN_GREEN = (39, 201, 63, 255)

# Typography Colors
C_TITLE = (130, 138, 165, 255)
C_PROMPT_USER = (115, 218, 202, 255) # Mint / Cyan
C_PROMPT_PATH = (122, 162, 247, 255) # Soft Blue
C_TEXT = (216, 222, 233, 255)        # Main light text
C_DIM = (108, 115, 140, 255)         # Dim / punctuation
C_BLUE = (122, 162, 247, 255)        # Info / Banner
C_BANNER_BG = (24, 34, 56, 255)      # Banner pill background
C_GREEN = (158, 206, 106, 255)       # Success
C_YELLOW = (224, 175, 104, 255)      # Warning / Notice
C_CYAN = (125, 207, 255, 255)        # Version numbers / Highlights
C_WHITE = (240, 246, 252, 255)       # Commands typed
C_CURSOR = (122, 162, 247, 255)      # Block cursor

# Load fonts
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

font = ImageFont.truetype(FONT_PATH, 12)
font_bold = ImageFont.truetype(FONT_BOLD_PATH, 12)
font_title = ImageFont.truetype(FONT_PATH, 11)

def draw_window_frame(draw):
    win_rect = [(14, 14), (WIDTH - 15, HEIGHT - 15)]
    
    # Outer glow / shadow layer
    draw.rounded_rectangle([(12, 12), (WIDTH - 13, HEIGHT - 13)], radius=12, fill=(20, 24, 34, 255))
    # Window body
    draw.rounded_rectangle(win_rect, radius=10, fill=WIN_BG, outline=WIN_BORDER, width=1)
    
    # Titlebar
    draw.rounded_rectangle([(15, 15), (WIDTH - 16, 48)], radius=10, fill=TITLEBAR_BG)
    draw.rectangle([(15, 36), (WIDTH - 16, 48)], fill=TITLEBAR_BG)
    draw.line([(15, 48), (WIDTH - 16, 48)], fill=TITLEBAR_LINE, width=1)
    
    # Traffic light buttons
    draw.ellipse([(28, 26), (38, 36)], fill=BTN_RED)
    draw.ellipse([(46, 26), (56, 36)], fill=BTN_YELLOW)
    draw.ellipse([(64, 26), (74, 36)], fill=BTN_GREEN)
    
    # Window title
    draw.text((WIDTH // 2, 31), "cbcaporusso@workstation: ~/agy-updater", font=font_title, fill=C_TITLE, anchor="mm")

def render_scene(lines_data):
    img = Image.new("RGBA", (WIDTH, HEIGHT), BG_CANVAS)
    draw = ImageDraw.Draw(img)
    draw_window_frame(draw)
    
    y = 60
    line_height = 18
    
    for item in lines_data:
        if item is None or len(item) == 0:
            y += line_height
            continue
            
        # Banner box
        if isinstance(item, dict) and item.get("type") == "banner":
            title = item.get("title", "")
            bx, by = 30, y
            bw = 540
            bh = 30
            draw.rounded_rectangle([(bx, by), (bx + bw, by + bh)], radius=5, fill=C_BANNER_BG, outline=C_BLUE, width=1)
            draw.text((bx + bw // 2, by + bh // 2), title, font=font_bold, fill=C_BLUE, anchor="mm")
            y += bh + 8
            continue
            
        # Progress bar
        if isinstance(item, dict) and item.get("type") == "progress":
            text = item.get("text", "")
            pct = item.get("pct", 0)
            x = 30.0
            draw.text((x, y), text, font=font, fill=C_PROMPT_USER)
            txt_len = draw.textlength(text, font=font)
            
            bx = x + txt_len + 8
            by = y + 4
            bw = 170
            bh = 9
            # Track
            draw.rounded_rectangle([(bx, by), (bx + bw, by + bh)], radius=3, fill=(35, 40, 58, 255))
            # Fill
            fill_w = max(4, int(bw * (pct / 100.0)))
            draw.rounded_rectangle([(bx, by), (bx + fill_w, by + bh)], radius=3, fill=C_PROMPT_USER)
            y += line_height
            continue
            
        x = 30.0
        for segment in item:
            text = segment[0]
            color = segment[1]
            bold = segment[2] if len(segment) > 2 else False
            f = font_bold if bold else font
            draw.text((x, y), text, font=f, fill=color)
            x += draw.textlength(text, font=f)
        y += line_height
        
    return img

def build_scenes():
    scenes = []
    
    prompt_tokens = [
        ("cbcaporusso@workstation", C_PROMPT_USER, True),
        (":", C_DIM, False),
        ("~/agy-updater", C_PROMPT_PATH, True),
        ("$ ", C_DIM, False),
    ]
    
    # Frame 0: idle prompt with cursor
    s0 = [prompt_tokens + [("█", C_CURSOR, False)]]
    scenes.append((s0, 0.6))
    
    # Frame 1: typing sudo
    s1 = [prompt_tokens + [("sudo ", C_WHITE, True), ("█", C_CURSOR, False)]]
    scenes.append((s1, 0.15))
    
    # Frame 2: typing agy-
    s2 = [prompt_tokens + [("sudo agy-", C_WHITE, True), ("█", C_CURSOR, False)]]
    scenes.append((s2, 0.15))
    
    # Frame 3: command complete with cursor
    s3 = [prompt_tokens + [("sudo agy-updater", C_WHITE, True), ("█", C_CURSOR, False)]]
    scenes.append((s3, 0.25))
    
    # Frame 4: enter pressed
    cmd_done = prompt_tokens + [("sudo agy-updater", C_WHITE, True)]
    s4 = [cmd_done]
    scenes.append((s4, 0.15))
    
    # Frame 5: banner appears
    banner_item = {"type": "banner", "title": "agy-updater v1.0.0 - Google Antigravity Linux Manager"}
    s5 = [cmd_done, banner_item]
    scenes.append((s5, 0.35))
    
    # Frame 6: checking IDE
    l_chk_ide = [("[*] ", C_BLUE, True), ("Checking for Antigravity IDE updates...", C_TEXT, False)]
    s6 = [cmd_done, banner_item, l_chk_ide]
    scenes.append((s6, 0.3))
    
    # Frame 7: IDE update available
    l_ide_avail = [
        ("[!] ", C_YELLOW, True),
        ("Antigravity IDE: ", C_TEXT, False),
        ("2.5.4", C_DIM, False),
        (" -> ", C_YELLOW, True),
        ("2.5.5-4923483625488384 ", C_CYAN, True),
        ("(Update Available)", C_YELLOW, True)
    ]
    s7 = [cmd_done, banner_item, l_chk_ide, l_ide_avail]
    scenes.append((s7, 0.45))
    
    # Frame 8: checking x86
    l_chk_x86 = [("[*] ", C_BLUE, True), ("Checking for Antigravity x86 updates...", C_TEXT, False)]
    s8 = [cmd_done, banner_item, l_chk_ide, l_ide_avail, l_chk_x86]
    scenes.append((s8, 0.3))
    
    # Frame 9: x86 up to date
    l_x86_ok = [
        ("[✓] ", C_GREEN, True),
        ("Antigravity x86: ", C_TEXT, False),
        ("2.14.0 ", C_CYAN, False),
        ("(Up to Date)", C_GREEN, False)
    ]
    s9 = [cmd_done, banner_item, l_chk_ide, l_ide_avail, l_chk_x86, l_x86_ok]
    scenes.append((s9, 0.4))
    
    # Frame 10: interactive confirmation prompt
    l_prompt_q = [("Would you like to install the available updates? [y/N]: ", C_YELLOW, True), ("█", C_CURSOR, False)]
    s10 = [cmd_done, banner_item, l_chk_ide, l_ide_avail, l_chk_x86, l_x86_ok, [], l_prompt_q]
    scenes.append((s10, 0.5))
    
    # Frame 11: user enters y
    l_prompt_y = [("Would you like to install the available updates? [y/N]: ", C_YELLOW, True), ("y", C_WHITE, True)]
    s11 = [cmd_done, banner_item, l_chk_ide, l_ide_avail, l_chk_x86, l_x86_ok, [], l_prompt_y]
    scenes.append((s11, 0.3))
    
    # Frame 12: downloading
    base_install = [cmd_done, banner_item, l_chk_ide, l_ide_avail, l_chk_x86, l_x86_ok, [], l_prompt_y, []]
    l_dl_start = [("[*] ", C_BLUE, True), ("Downloading Antigravity IDE (256MB)...", C_TEXT, False)]
    s12 = base_install + [l_dl_start]
    scenes.append((s12, 0.25))
    
    # Frame 13: progress 28%
    p28_item = {"type": "progress", "text": "Progress:  28% ( 72MB / 256MB) ", "pct": 28}
    s13 = base_install + [l_dl_start, p28_item]
    scenes.append((s13, 0.25))
    
    # Frame 14: progress 64%
    p64_item = {"type": "progress", "text": "Progress:  64% (164MB / 256MB) ", "pct": 64}
    s14 = base_install + [l_dl_start, p64_item]
    scenes.append((s14, 0.25))
    
    # Frame 15: progress 100%
    p100_item = {"type": "progress", "text": "Progress: 100% (256MB / 256MB) ", "pct": 100}
    s15 = base_install + [l_dl_start, p100_item]
    scenes.append((s15, 0.25))
    
    # Frame 16: download finished
    l_dl_done = [("Download finished.", C_DIM, False)]
    s16 = base_install + [l_dl_start, p100_item, l_dl_done]
    scenes.append((s16, 0.25))
    
    # Frame 17: extracting & installing
    l_extract = [("[*] ", C_BLUE, True), ("Extracting files and installing to /opt/antigravity-ide...", C_TEXT, False)]
    s17 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract]
    scenes.append((s17, 0.35))
    
    # Frame 18: chrome sandbox
    l_sandbox = [("[✓] ", C_GREEN, True), ("Set correct setuid permissions for chrome-sandbox", C_TEXT, False)]
    s18 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox]
    scenes.append((s18, 0.25))
    
    # Frame 19: product.json override
    l_ver_override = [("[✓] ", C_GREEN, True), ("Overrode ideVersion in product.json to match release", C_TEXT, False)]
    s19 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override]
    scenes.append((s19, 0.25))
    
    # Frame 20: updated IDE
    l_ide_updated = [("[✓] ", C_GREEN, True), ("Updated Antigravity IDE to 2.5.5-4923483625488384", C_GREEN, True)]
    s20 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated]
    scenes.append((s20, 0.35))
    
    # Frame 21: shortcuts start
    l_sc_start = [("[*] ", C_BLUE, True), ("Installing system-wide shortcuts and icons...", C_TEXT, False)]
    s21 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start]
    scenes.append((s21, 0.25))
    
    # Frame 22: desktop & icons copied
    l_sc_copy = [("[✓] ", C_GREEN, True), ("Copied desktop entries to /usr/share/applications", C_TEXT, False)]
    s22 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy]
    scenes.append((s22, 0.2))
    
    # Frame 23: symlinks
    l_sc_sym = [("[✓] ", C_GREEN, True), ("Created symlink /usr/local/bin/antigravity-ide", C_TEXT, False)]
    s23 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym]
    scenes.append((s23, 0.2))
    
    # Frame 24: GPU patch
    l_sc_patch = [("[✓] ", C_GREEN, True), ("Patched launcher script for GPU/Nvidia stability", C_TEXT, False)]
    s24 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch]
    scenes.append((s24, 0.25))
    
    # Frame 25: finish message
    l_finish = [("[✓] ", C_GREEN, True), ("Update process finished successfully!", C_GREEN, True)]
    s25 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish]
    scenes.append((s25, 0.5))
    
    # Frame 26: back to prompt with cursor
    l_prompt_ready = prompt_tokens + [("█", C_CURSOR, False)]
    s26 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish, [], l_prompt_ready]
    scenes.append((s26, 0.35))
    
    # Frame 27: typing antigravity-
    l_type1 = prompt_tokens + [("antigravity-", C_WHITE, True), ("█", C_CURSOR, False)]
    s27 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish, [], l_type1]
    scenes.append((s27, 0.15))
    
    # Frame 28: typing antigravity-ide --version
    l_cmd_check = prompt_tokens + [("antigravity-ide --version", C_WHITE, True)]
    s28 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish, [], l_cmd_check]
    scenes.append((s28, 0.2))
    
    # Frame 29: output version
    l_ver_out = [("2.5.5", C_CYAN, True)]
    l_final_cursor = prompt_tokens + [("█", C_CURSOR, False)]
    s29 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish, [], l_cmd_check, l_ver_out, l_final_cursor]
    scenes.append((s29, 0.5))
    
    # Frame 30: cursor blink off
    l_final_idle = prompt_tokens
    s30 = base_install + [l_dl_start, p100_item, l_dl_done, l_extract, l_sandbox, l_ver_override, l_ide_updated, l_sc_start, l_sc_copy, l_sc_sym, l_sc_patch, l_finish, [], l_cmd_check, l_ver_out, l_final_idle]
    scenes.append((s30, 0.45))
    
    # Frame 31: final pause on complete screen
    scenes.append((s29, 3.8))
    
    return scenes

def main():
    repo_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_gif = os.path.join(repo_dir, "assets", "demo.gif")
    
    temp_dir = tempfile.mkdtemp(prefix="agy_gif_")
    print(f"Generating frames in {temp_dir}...")
    
    try:
        scenes = build_scenes()
        concat_lines = []
        
        for idx, (lines_data, duration) in enumerate(scenes):
            frame_path = os.path.join(temp_dir, f"frame_{idx:03d}.png")
            img = render_scene(lines_data)
            img.save(frame_path)
            concat_lines.append(f"file '{frame_path}'\nduration {duration:.2f}")
            
        # Concat demuxer requires repeating the last file
        concat_lines.append(f"file '{frame_path}'\n")
        
        list_file = os.path.join(temp_dir, "frames.txt")
        with open(list_file, "w") as f:
            f.write("\n".join(concat_lines))
            
        print("Compiling GIF with ffmpeg palettegen / paletteuse...")
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", list_file,
            "-filter_complex",
            "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5",
            "-loop", "0",
            output_gif
        ]
        subprocess.run(cmd, check=True)
        
        gif_size = os.path.getsize(output_gif)
        print(f"✓ Successfully generated {output_gif} ({gif_size / 1024:.1f} KB)")
        
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
