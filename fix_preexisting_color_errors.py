"""
fix_preexisting_color_errors.py
---------------------------------
The error "Undefined color `PrimaryMid '" (with trailing space) occurs in
xepersian when a color like PrimaryMid!50 appears in an RTL context (because
the bidi driver shifts tokens). The fix is to pre-define PrimaryMid!50, etc.
as explicit named colors, OR to wrap the draw command in \beginL ... \endL.

This script finds lines like:
   \draw[..., PrimaryMid!50]
and replaces them with the specific hex color directly, which avoids the
xepersian parsing issue.

We need to know the color values:
  PrimaryMid = #2C5F8A
  PrimaryMid!50 = mix(PrimaryMid, white, 50%) = approximately #96AFC4

Approach: Add \colorlet definitions to preamble.tex for all mixed colors used.
"""

import os
import re

# Mixed colors found in the project that cause errors
MIXED_COLORS = {
    'PrimaryMid!50': 'PrimaryMidHalf',
    'PrimaryMid!70': 'PrimaryMidSeventy',
    'PrimaryMid!30': 'PrimaryMidThirty',
    'AccentGold!80': 'AccentGoldEighty',
    'AccentGold!20': 'AccentGoldTwenty',
    'AccentGold!15': 'AccentGoldFifteen',
    'AccentGold!10': 'AccentGoldTen',
    'PrimaryDark!10': 'PrimaryDarkTen',
    'PrimaryLight!15': 'PrimaryLightFifteen',
    'black!20': 'BlackTwenty',
    'black!10': 'BlackTen',
}

# Find all mixed colors in .tex files that would cause issues
found = {}
for filename in sorted(os.listdir('.')):
    if not filename.endswith('.tex'):
        continue
    with open(filename, encoding='utf-8') as f:
        content = f.read()
    for mixed in MIXED_COLORS:
        if mixed in content:
            found[mixed] = MIXED_COLORS[mixed]
            
print('Mixed colors found that may need colorlet:')
for k, v in sorted(found.items()):
    print(f'  {k} -> {v}')

# Generate colorlet commands for preamble
print('\nAdd these to preamble.tex before xepersian:')
for k, v in sorted(found.items()):
    print(f'\\colorlet{{{v}}}{{{k}}}')
