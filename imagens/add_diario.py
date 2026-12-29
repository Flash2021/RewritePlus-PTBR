import sys, ast
add = ast.literal_eval(sys.stdin.buffer.read().decode('utf-8'))
s = open('textos_diario.py', encoding='utf-8').read().rstrip().rstrip('}')
s += ''.join(" %r: %r,\n" % kv for kv in add.items()) + '}\n'
open('textos_diario.py', 'w', encoding='utf-8').write(s)
import importlib; sys.path.insert(0, '.'); import textos_diario; print(len(textos_diario.D))
