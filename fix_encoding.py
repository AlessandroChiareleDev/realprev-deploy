#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix encoding issues in frontend files"""

import os
import re

files_to_fix = [
    'frontend/src/components/Companies.js',
    'frontend/src/components/Employees.js',
    'frontend/src/MainForm.js',
    'frontend/src/components/AdminUsers.js',
    'frontend/src/components/AuditLogs.js'
]

# Mapeamento de sequências UTF-8 mal interpretadas
replacements = [
    ('Ã§Ã£o', 'ção'),
    ('Ã£o', 'ão'),
    ('Ãµes', 'ões'),
    ('Ã­', 'í'),
    ('Ã©', 'é'),
    ('Ã³', 'ó'),
    ('Ã¡', 'á'),
    ('Ãº', 'ú'),
    ('Ã§', 'ç'),
    ('Ã´', 'ô'),
    ('Ãª', 'ê'),
    ('Ã¢', 'â'),
    ('Ã', 'Á'),
]

for filepath in files_to_fix:
    if os.path.exists(filepath):
        try:
            # Try reading with different encodings
            content = None
            for enc in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    with open(filepath, 'r', encoding=enc) as f:
                        content = f.read()
                    break
                except:
                    continue
            
            if content:
                original = content
                for wrong, correct in replacements:
                    content = content.replace(wrong, correct)
                
                # Write back as UTF-8
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                if content != original:
                    print(f'Fixed: {filepath}')
                else:
                    print(f'No changes: {filepath}')
        except Exception as e:
            print(f'Error with {filepath}: {e}')
    else:
        print(f'Not found: {filepath}')

print('Done!')
