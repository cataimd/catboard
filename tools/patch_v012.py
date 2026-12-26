#!/usr/bin/env python3
"""Catboard 0.1.2: more cloud ASR providers + remove visible Mochi traces."""
import pathlib
APP = pathlib.Path('/home/hatch/workspace/catboard/app/smali/aa')

def esc(t):
    return ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in t)

# --- n1: add providers ---
p = APP / 'n1.smali'; s = p.read_text()
if 'SiliconFlowIntl' not in s:
    providers = [
        ('SiliconFlowIntl', 'siliconflow-intl', '硅基流动国际站（SenseVoice）',
         'https://api.siliconflow.com/v1', 'FunAudioLLM/SenseVoiceSmall', '国际站账号使用'),
        ('Together', 'together', 'Together AI（Whisper Large v3）',
         'https://api.together.ai/v1', 'openai/whisper-large-v3', '多语种 Whisper 转写'),
        ('Mistral', 'mistral', 'Mistral（Voxtral）',
         'https://api.mistral.ai/v1', 'voxtral-mini-latest', 'Voxtral 语音转写'),
        ('DeepInfra', 'deepinfra', 'DeepInfra（Whisper Large v3）',
         'https://api.deepinfra.com/v1/openai', 'openai/whisper-large-v3', '价格低的 Whisper 转写'),
        ('Ai302', '302ai', '302.AI（Whisper）',
         'https://api.302.ai/v1', 'whisper-1', '聚合接口，国内可用'),
        ('OpenRouter', 'openrouter', 'OpenRouter（Whisper）',
         'https://openrouter.ai/api/v1', 'openai/whisper-large-v3-turbo', '聚合接口'),
    ]
    lines = []
    retained = []
    for i, (name, pid, label, url, model, desc) in enumerate(providers):
        ordinal = 4 + i
        keep = 'v%d' % (11 + i)
        retained.append(keep)
        lines += [
            '    new-instance v17, Laa/n1;',
            '    const-string v18, "%s"' % name,
            '    const/16 v19, 0x%x' % ordinal,
            '    const-string v20, "%s"' % pid,
            '    const-string v21, "%s"' % esc(label),
            '    const-string v22, "%s"' % url,
            '    const-string v23, "%s"' % model,
            '    const-string v24, "%s"' % esc(desc),
            '    invoke-direct/range {v17 .. v24}, Laa/n1;-><init>(Ljava/lang/String;ILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V',
            '    move-object/16 %s, v17' % keep,
        ]
    insert = '\n\n'.join(lines) + '\n\n'
    anchor = '    const/4 v4, 0x4\n\n    .line 78\n    new-array v4, v4, [Laa/n1;'
    assert anchor in s, 'n1 anchor missing'
    s = s.replace(anchor, insert + '    const/16 v4, 0xa\n\n    .line 78\n    new-array v4, v4, [Laa/n1;', 1)
    old_last = '    aput-object v3, v4, v0'
    assert old_last in s
    extra = []
    for i, keep in enumerate(retained):
        extra += ['    const/16 v0, 0x%x' % (4 + i), '    aput-object %s, v4, v0' % keep]
    s = s.replace(old_last, old_last + '\n\n' + '\n\n'.join(extra), 1)
    s = s.replace('.method static constructor <clinit>()V\n    .locals 11',
                  '.method static constructor <clinit>()V\n    .locals 25', 1)
    p.write_text(s); print('n1 providers added')

# --- visible Mochi traces ---
for fname, pairs in {
    'y7.smali': [('Mochi \\u8f93\\u5165\\u6cd5', 'Catboard')],
    'r3.smali': [('"Mochi"', '"Catboard"')],
    'd2.smali': [('----MochiVoice', '----CatboardVoice')],
    'n8.smali': [('"MochiVoice"', '"CatboardVoice"')],
    'r6.smali': [('"MochiVoice"', '"CatboardVoice"')],
    'u6.smali': [('"MochiVoice"', '"CatboardVoice"')],
    'k3.smali': [('"MochiIME"', '"Catboard"')],
}.items():
    p = APP / fname
    if p.exists():
        s = p.read_text()
        for a, b in pairs:
            s = s.replace(a, b)
        p.write_text(s)
print('mochi traces cleaned (about credit kept)')
