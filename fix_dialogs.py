#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

with open('app_qt.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find all StyledMessageBox blocks and replace them
pattern = r'msg = StyledMessageBox\(self\)\s*\n\s*msg\.setIcon\(.*?\)\s*\n\s*msg\.setWindowTitle\("(.+?)"\)\s*\n\s*msg\.setText\("(.+?)"\)\s*\n\s*msg\.exec_\(\)'

def replace_func(match):
    title = match.group(1)
    message = match.group(2)
    # Escape quotes in message
    message = message.replace('"', '\\"')
    return f'CustomDialog.show_dialog(self, "{title}", "{message}")'

content = re.sub(pattern, replace_func, content, flags=re.MULTILINE | re.DOTALL)

with open('app_qt.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✓ All StyledMessageBox instances replaced with CustomDialog')
