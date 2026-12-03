"""Fail if a relative link in a Markdown file points to a path that does not exist."""
import os
import re
import sys

broken = 0
checked = 0
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in files:
        if not name.endswith(".md"):
            continue
        path = os.path.join(root, name)
        text = re.sub(r"```.*?```", "", open(path, encoding="utf-8").read(), flags=re.S)
        for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", text):
            url = m.group(1)
            if re.match(r"^(https?:|mailto:|#)", url):
                continue
            target = url.split("#")[0]
            if not target:
                continue
            checked += 1
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), target))):
                print(f"broken link in {path}: {url}")
                broken += 1
print(f"{checked} relative links checked, {broken} broken")
sys.exit(1 if broken else 0)
