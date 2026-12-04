# GomiPass(Block Pass 画面の二次創作・GomiRank 版。ぜんぶ損する報酬)。gen_pass.py の変数を差し替えて作る。
# 先に gen_fx_gomi.py。出力: gomipass_fanmade.html / gomipass_p2_fanmade.html(→ export_pass.py で PNG)
import os
import gen_pass as G

HERE = G.HERE
G.HUE = 215 / 360                    # 青(約220°)→ くすんだ黄緑(約75°)
G.RANK, G.EMOJI, G.TITLE, G.XPMAX = 'Gomi', '💩', ['Block Pass · 💩', 'Gomi'], '99,999'
G.RAYC = '200,210,100'
G.TITLE_TXT = 'GomiPass 画面(二次創作・非公式・実在しません)'
G.LOGO = G.b64(os.path.join(G.R, 'lose_logo.svg'), 'image/svg+xml')
for k, f in (('ears', 'thumb_ears'), ('egg', 'thumb_egg'), ('outfit', 'thumb_outfit'), ('pet', 'thumb_pet')):
    G.IMG[k] = G.b64(os.path.join(G.R, f + '.png'), 'image/png')
for n in ('fx_g_aura', 'fx_g_fly', 'fx_g_sewage', 'fx_g_mold', 'fx_g_puddle', 'fx_g_slime', 'fx_g_rotten', 'fx_g_fog', 'fx_g_peel', 'th_em_squat', 'th_em_fan', 'th_em_faint'):
    G.IMG[n] = G.b64(os.path.join(G.R, n + '.png'), 'image/png')
G.FIT = {k: 'cover' for k in G.IMG if k.startswith('fx_')}
G.UP = {
    1: ('img', 'ears', 'Gomi 1/3: Drool Crown'), 2: ('xp', 'ー'), 3: ('img', 'fx_g_aura', 'Stink Aura'),
    4: ('gem', '+0 bonus on 1 SuperGems'), 5: ('img', 'egg', 'Gomi 2/3: Trash Bag'), 6: ('xp', 'ー'),
    7: ('img', 'th_em_squat', 'Squat Pose Emote'), 8: ('coinP', '-3,000 Pirates Gold'), 9: ('img', 'outfit', 'Gomi 3/3: Rags'),
    10: ('xp', 'ー'), 11: ('img', 'th_em_fan', 'Smell Fan Emote'), 12: ('tick', '-36 SMP Lottery Tickets'),
    13: ('img', 'fx_g_fly', 'Fly Swarm Profile Effect'), 14: ('xp', 'ー'), 15: ('coinG', '-90,000 Greenville Gold'),
    16: ('img', 'fx_g_sewage', 'Sewage Profile Effect'), 17: ('gem2', '-2,600 bonus on 5 SuperGems'), 18: ('xp', 'ー'),
    19: ('coinP', '-8,000 Pirates Gold'), 20: ('img', 'pet', 'Poop Pet'),
}
G.FREE = {
    1: ('fx_g_mold', 'Mold Profile Effect'), 4: ('fx_g_puddle', 'Puddle Profile Effect'), 7: ('fx_g_slime', 'Slime Profile Effect'),
    10: ('th_em_faint', 'Faint Flop Emote'), 13: ('fx_g_rotten', 'Rotten Profile Effect'), 15: ('fx_g_fog', 'Fog Profile Effect'),
    20: ('fx_g_peel', 'Banana Peel Profile Effect'),
}
if __name__ == '__main__':
    G.build('pass_s0.json', 'gomipass_fanmade.html')
    G.build('pass_s1.json', 'gomipass_p2_fanmade.html')
