#!/usr/bin/env python3
"""Add X-ASR entry to aa/db model catalog in apktool smali (Mochi IME 0.1.48)."""
import pathlib, sys

path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                    '/home/hatch/workspace/catboard/app/smali/aa/db.smali')
s = path.read_text()
if 'x-asr-zh-en-480ms' in s:
    print('already patched'); raise SystemExit

BASE = 'https://hf-mirror.com/lorneluo/sherpa-onnx-x-asr-480ms-streaming-zipformer-transducer-zh-en-punct-int8-2026-06-05/resolve/main/'
BASE2 = 'https://huggingface.co/lorneluo/sherpa-onnx-x-asr-480ms-streaming-zipformer-transducer-zh-en-punct-int8-2026-06-05/resolve/main/'
FILES = [  # local name, exact bytes (verified vs sherpa-onnx release tar + HF API)
    ('encoder.int8.onnx', 155278641),
    ('decoder.onnx', 11309084),
    ('joiner.int8.onnx', 2581422),
    ('tokens.txt', 58806),
]

def esc(t):
    return ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in t)

lines = []
# build 4 x6 file specs into v6,v7,v8,v9 ; scratch v2,v3,v4
targets = ['v6', 'v7', 'v8', 'v9']
for tgt, (name, size) in zip(targets, FILES):
    lines += [
        f'    new-instance {tgt}, Laa/x6;',
        f'    const-string v2, "{BASE}{name}"',
        f'    const-string v3, "{BASE2}{name}"',
        '    filled-new-array {v2, v3}, [Ljava/lang/String;',
        '    move-result-object v2',
        '    invoke-static {v2}, Lg7/l;->b([Ljava/lang/Object;)Ljava/util/List;',
        '    move-result-object v2',
        f'    const-string v3, "{name}"',
        f'    const-wide/32 v4, {hex(size)}',
        f'    invoke-direct {{{tgt}, v3, v4, v5, v2}}, Laa/x6;-><init>(Ljava/lang/String;JLjava/util/List;)V',
    ]
# NOTE v5 holds sensevoice model at insertion point in original code path?
# v5 is overwritten below as array; but x6 long occupies v4:v5 pair -> would clobber.
# Use v10:v11 for long instead.
lines = [l.replace('const-wide/32 v4,', 'const-wide/32 v10,')
          .replace('v3, v4, v5, v2', 'v3, v10, v11, v2') for l in lines]

lines += [
    '    const/4 v2, 0x4',
    '    new-array v2, v2, [Laa/x6;',
    '    aput-object v6, v2, v15',
    '    aput-object v7, v2, v0',
    '    aput-object v8, v2, v1',
    '    const/4 v3, 0x3',
    '    aput-object v9, v2, v3',
    '    invoke-static {v2}, Lg7/l;->b([Ljava/lang/Object;)Ljava/util/List;',
    '    move-result-object v24',
    '    new-instance v18, Laa/u8;',
    '    const-string v19, "x-asr-zh-en-480ms"',
    '    const-string v20, "%s"' % esc('X-ASR 中英真流式（推荐）'),
    '    const-string v21, "%s"' % esc('480ms 低延迟流式解码，中英混说自带标点与大小写，适合连续长段口述'),
    '    const-string v22, "162 MB"',
    '    sget-object v23, Laa/t8;->f:Laa/t8;',
    '    const/16 v25, 0x0',
    '    const/16 v26, 0x1',
    '    invoke-direct/range {v18 .. v26}, Laa/u8;-><init>(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Laa/t8;Ljava/util/List;ZZ)V',
]
insert = '\n\n'.join(lines) + '\n\n'

anchor = """    invoke-direct/range {v17 .. v25}, Laa/u8;-><init>(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Laa/t8;Ljava/util/List;ZZ)V

    .line 300
    .line 301
    .line 302
    new-array v2, v2, [Laa/u8;"""
assert anchor in s, 'anchor not found'
replacement = """    invoke-direct/range {v17 .. v25}, Laa/u8;-><init>(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Laa/t8;Ljava/util/List;ZZ)V

""" + insert + """    const/4 v2, 0x4

    new-array v2, v2, [Laa/u8;"""
s = s.replace(anchor, replacement, 1)

old_aput = """    aput-object v17, v2, v1

    .line 309
    .line 310"""
assert old_aput in s
s = s.replace(old_aput, """    aput-object v17, v2, v1

    const/4 v3, 0x3

    aput-object v18, v2, v3


    .line 310""", 1)

s = s.replace('.method static constructor <clinit>()V\n    .locals 26',
              '.method static constructor <clinit>()V\n    .locals 27', 1)
path.write_text(s)
print('patched', path)
