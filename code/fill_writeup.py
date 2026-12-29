#!/usr/bin/env python3
"""Put the output of cert_summary.py between the <!--CERT--> markers of WRITEUP.md."""
import subprocess, os, re
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = subprocess.run(['python3', f'{D}/code/cert_summary.py'], capture_output=True, text=True, check=True).stdout
s = open(f'{D}/WRITEUP.md').read()
s = re.sub(r'<!--CERT-->.*?<!--/CERT-->', lambda m: '<!--CERT-->\n' + t + '<!--/CERT-->', s, flags=re.S)
open(f'{D}/WRITEUP.md', 'w').write(s)
