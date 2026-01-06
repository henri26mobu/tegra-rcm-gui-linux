#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

with open('app_qt.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Cas 1: CustomDialog.show_dialog(self, "titre", "message")
content = re.sub(
    r'CustomDialog\.show_dialog\(self, "([^"]+)", "([^"]+)"\)',
    r'CustomDialog.show_dialog(self, "\1", "\2", self.dark_mode)',
    content
)

# Cas 2: CustomDialog.show_dialog(self, "titre", str(e))
content = re.sub(
    r'CustomDialog\.show_dialog\(self, "([^"]+)", str\(e\)\)',
    r'CustomDialog.show_dialog(self, "\1", str(e), self.dark_mode)',
    content
)

# Cas 3: CustomDialog.show_dialog(
#                    self,
#                    "titre",
#                    f"message"
#                )
content = re.sub(
    r'CustomDialog\.show_dialog\(\s*self,\s*"([^"]+)",\s*f"([^"]+)"\s*\)',
    r'CustomDialog.show_dialog(\n                    self,\n                    "\1",\n                    f"\2",\n                    self.dark_mode\n                )',
    content,
    flags=re.MULTILINE | re.DOTALL
)

with open('app_qt.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✓ Tous les appels CustomDialog.show_dialog() mis à jour avec dark_mode')
