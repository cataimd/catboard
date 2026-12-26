#!/usr/bin/env python3
"""Add Ai (8) and Scan (9) toolbar items."""
import pathlib, re
APP = pathlib.Path('/home/hatch/workspace/catboard/app/smali')

def esc(t):
    return ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in t)

# a8 enum
p = APP/'ca/a8.smali'; s = p.read_text()
if '"Ai"' not in s:
    block = '''
    new-instance v13, Lca/a8;

    const-string v15, "bulb"

    const-string v6, "%s"

    const-string v4, "Ai"

    const/16 v17, 0x8

    invoke-direct {v13, v4, v17, v15, v6}, Lca/a8;-><init>(Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;)V

    new-instance v15, Lca/a8;

    const-string v6, "clipboard"

    const-string v4, "%s"

    const-string v17, "Scan"

    const/16 v18, 0x9

    invoke-direct/range {v15 .. v18}, Lca/a8;-><init>(Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;)V

''' % (esc('AI 处理'), esc('扫描文字'))
    # invoke-direct/range needs contiguous: v15 instance, v16 name, v17 ordinal, v18 icon, v19 label -- fix below
    block = '''
    new-instance v13, Lca/a8;

    const-string v15, "bulb"

    const-string v6, "%s"

    const-string v4, "Ai"

    const/16 v17, 0x8

    invoke-direct {v13, v4, v17, v15, v6}, Lca/a8;-><init>(Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;)V

    new-instance v15, Lca/a8;

    const-string v4, "Scan"

    const/16 v17, 0x9

    const-string v6, "clipboard"

    const-string v18, "%s"

    invoke-direct {v15, v4, v17, v6, v18}, Lca/a8;-><init>(Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;)V

''' % (esc('AI 处理'), esc('扫描文字'))
    anchor = '    const/16 v4, 0x8\n\n    .line 107\n    \n    .line 108\n    \n    .line 109\n    new-array v4, v4, [Lca/a8;'
    # find actual anchor loosely
    m = re.search(r'    const/16 v4, 0x8\n.*?new-array v4, v4, \[Lca/a8;', s, re.S)
    assert m, 'a8 anchor'
    seg = m.group(0).replace('const/16 v4, 0x8', 'const/16 v4, 0xa')
    s = s[:m.start()] + block + seg + s[m.end():]
    # aput after Hide aput: v11 index v6 -- but v6 reused; Hide ordinal was in v6 before block, now overwritten.
    # Fix: change Hide aput index to literal via const before aput
    old_aput = '    aput-object v11, v4, v6'
    assert old_aput in s
    s = s.replace(old_aput, '    const/4 v6, 0x7\n\n    aput-object v11, v4, v6\n\n    const/16 v6, 0x8\n\n    aput-object v13, v4, v6\n\n    const/16 v6, 0x9\n\n    aput-object v15, v4, v6', 1)
    p.write_text(s); print('a8 ok')

# e2 B (icon) and E (label): two identical tables, add branches + entries
p = APP/'aa/e2.smali'; s = p.read_text()
if 'pswitch_8' not in s:
    # B branches
    s = s.replace('''    :pswitch_7
    const-string p0, "globe"''', '''    :pswitch_8
    const-string p0, "bulb"

    return-object p0

    :pswitch_9
    const-string p0, "clipboard"

    return-object p0

    :pswitch_7
    const-string p0, "globe"''', 1)
    # E branches
    s = s.replace('''    :pswitch_7
    const-string p0, "\\u5207\\u6362\\u8bed\\u8a00"''', '''    :pswitch_8
    const-string p0, "%s"

    return-object p0

    :pswitch_9
    const-string p0, "%s"

    return-object p0

    :pswitch_7
    const-string p0, "\\u5207\\u6362\\u8bed\\u8a00"''' % (esc('AI 处理'), esc('扫描文字')), 1)
    table = '''    .packed-switch 0x0
        :pswitch_7
        :pswitch_6
        :pswitch_5
        :pswitch_4
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
    .end packed-switch'''
    new_table = '''    .packed-switch 0x0
        :pswitch_7
        :pswitch_6
        :pswitch_5
        :pswitch_4
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
        :pswitch_8
        :pswitch_9
    .end packed-switch'''
    assert s.count(table) == 2, s.count(table)
    s = s.replace(table, new_table)
    p.write_text(s); print('e2 ok')

# k7 tables
p = APP/'ca/k7.smali'; s = p.read_text()
t1 = '''    .packed-switch 0x0
        :pswitch_0
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
        :pswitch_4
        :pswitch_4
        :pswitch_4
    .end packed-switch'''
if t1 in s:
    s = s.replace(t1, t1.replace('    .end packed-switch', '        :pswitch_4\n        :pswitch_4\n    .end packed-switch'), 1)
    print('k7 t1 ok')
t2 = '''    .packed-switch 0x0
        :pswitch_6
        :pswitch_5
        :pswitch_4
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
    .end packed-switch'''
if t2 in s:
    s = s.replace(t2, t2.replace('    .end packed-switch', '        :pswitch_0\n        :pswitch_0\n        :pswitch_0\n    .end packed-switch'), 1)
    print('k7 t2 ok')
p.write_text(s)

# i6 click dispatch: two tables
p = APP/'ca/i6.smali'; s = p.read_text()
if 'pswitch_ai' not in s:
    bodies = '''
    :pswitch_ai
    const-string v1, "\\u2728AI\\u6574\\u7406"

    invoke-static {v0, v1}, Laa/em;->d(Ljava/lang/Object;Ljava/lang/String;)Z

    goto :goto_0

    :pswitch_scan
    invoke-static {v0}, Laa/em;->e(Ljava/lang/Object;)Z

    goto :goto_0

    :pswitch_ai2
    const-string v1, "\\u2728AI\\u6574\\u7406"

    invoke-static {v0, v1}, Laa/em;->d(Ljava/lang/Object;Ljava/lang/String;)Z

    goto :goto_1

    :pswitch_scan2
    invoke-static {v0}, Laa/em;->e(Ljava/lang/Object;)Z

    goto :goto_1

'''
    # insert before first table data label
    s = s.replace('    :pswitch_data_0', bodies + '    :pswitch_data_0', 1)
    t1 = '''    :pswitch_data_1
    .packed-switch 0x0
        :pswitch_7
        :pswitch_6
        :pswitch_5
        :pswitch_4
        :pswitch_3
        :pswitch_2
        :pswitch_1
        :pswitch_0
    .end packed-switch'''
    assert t1 in s
    s = s.replace(t1, t1.replace('    .end packed-switch', '        :pswitch_ai\n        :pswitch_scan\n    .end packed-switch'), 1)
    t2 = '''    :pswitch_data_2
    .packed-switch 0x0
        :pswitch_10
        :pswitch_f
        :pswitch_e
        :pswitch_d
        :pswitch_c
        :pswitch_b
        :pswitch_a
        :pswitch_9
    .end packed-switch'''
    assert t2 in s
    s = s.replace(t2, t2.replace('    .end packed-switch', '        :pswitch_ai2\n        :pswitch_scan2\n    .end packed-switch'), 1)
    p.write_text(s); print('i6 ok')
