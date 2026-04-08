import re
with open('GD2ATP_gui.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace("font=('Arial', 9, 'bold')", "font=('Arial', 11, 'bold')")
content = content.replace("font=('Arial', 9, 'normal')", "font=('Arial', 11, 'normal')")
with open('GD2ATP_gui.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Font sizes updated from 9 to 11')
