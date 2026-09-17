#!/usr/bin/env python3
import os
import sys
import re
import base64

DEFAULT_SVG_PATH = "/opt/antigravity-ide/resources/app/out/vs/platform/browserOnboarding/static/antigravity.svg"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
DEFAULT_OUTPUT_PATH = os.path.join(REPO_DIR, "assets", "icons", "antigravity_logo.png")

def extract_logo(svg_path=DEFAULT_SVG_PATH, output_path=DEFAULT_OUTPUT_PATH):
    if not os.path.exists(svg_path):
        print(f"Error: SVG file not found at {svg_path}", file=sys.stderr)
        return False

    try:
        with open(svg_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Find xlink:href="data:image/png;base64,..."
        match = re.search(r'xlink:href="data:image/png;base64,([^"]+)"', content)
        if match:
            base64_data = match.group(1)
            img_data = base64.b64decode(base64_data)
            with open(output_path, "wb") as out_f:
                out_f.write(img_data)
            print(f"Logo extracted successfully to {output_path}!")
            return True
        else:
            print("Base64 image not found in SVG.", file=sys.stderr)
            return False
    except Exception as e:
        print(f"Failed to extract logo: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT_PATH
    svg = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_SVG_PATH
    success = extract_logo(svg, out)
    sys.exit(0 if success else 1)
