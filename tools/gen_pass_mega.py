# MegaPass(Block Pass 画面の二次創作・イースター × 赤)。UltraPass と同じ作り方(gen_pass.py)で、中身・色・名前だけ Mega にする。
# 先に gen_fx_mega.py(効果画像・エモートのサムネ)を実行しておく。出力: megapass_fanmade.html / megapass_p2_fanmade.html(→ export_pass.py --mega で PNG)
import os
import gen_pass as G

HERE = G.HERE
MEGA_R = os.path.join(HERE, '..', 'megarank-preview', 'renders')
G.HUE = 135 / 360                    # 青(約220°)→ 赤(約355°)
G.RANK, G.EMOJI, G.TITLE, G.XPMAX = 'Mega', '🥚', ['Block Pass · 🥚', 'Easter Egg'], '2000'
G.RAYC = '255,150,160'
G.TITLE_TXT = 'MegaPass 画面(二次創作・非公式・実在しません)'
G.LOGO = G.b64(os.path.join(MEGA_R, 'mega_logo.svg'), 'image/svg+xml')
for k, f in (('ears', 'thumb_ears'), ('egg', 'thumb_egg'), ('outfit', 'thumb_outfit'), ('pet', 'thumb_pet')):
    G.IMG[k] = G.b64(os.path.join(MEGA_R, f + '.png'), 'image/png')
for n in ('fx_aura_egg', 'fx_confetti', 'fx_blossom', 'fx_rose', 'fx_clover', 'fx_pastel', 'fx_dew', 'fx_sunrise', 'fx_mist', 'fx_butterfly', 'th_em_hop', 'th_em_toss', 'th_em_wob'):
    G.IMG[n] = G.b64(os.path.join(G.R, n + '.png'), 'image/png')
G.FIT = {k: 'cover' for k in G.IMG if k.startswith('fx_')}
G.UP = {
    1: ('img', 'ears', 'Easter Egg 1/3: Ears'), 2: ('xp', 8), 3: ('img', 'fx_aura_egg', 'Egg Confetti Aura'),
    4: ('gem', '+1,200 bonus on 3,000 SuperGems'), 5: ('img', 'egg', 'Easter Egg 2/3: Egg Backpack'), 6: ('xp', 8),
    7: ('img', 'th_em_hop', 'Bunny Hop Emote'), 8: ('coinP', '5,000 Pirates Gold'), 9: ('img', 'outfit', 'Easter Egg 3/3: Outfit'),
    10: ('xp', 8), 11: ('img', 'th_em_toss', 'Egg Toss Emote'), 12: ('tick', '60 SMP Lottery Tickets'),
    13: ('img', 'fx_blossom', 'Spring Blossom Profile Effect'), 14: ('xp', 8), 15: ('coinG', '150,000 Greenville Gold'),
    16: ('img', 'fx_confetti', 'Egg Confetti Profile Effect'), 17: ('gem2', '+4,500 bonus on 7,500 SuperGems'), 18: ('xp', 8),
    19: ('coinP', '12,000 Pirates Gold'), 20: ('img', 'pet', 'Easter Bunny Pet'),
}
G.FREE = {
    1: ('fx_clover', 'Clover Profile Effect'), 4: ('fx_pastel', 'Pastel Sky Profile Effect'), 7: ('fx_dew', 'Dew Drop Profile Effect'),
    10: ('th_em_wob', 'Egg Wobble Emote'), 13: ('fx_sunrise', 'Sunrise Profile Effect'), 15: ('fx_mist', 'Mist Profile Effect'),
    20: ('fx_butterfly', 'Butterfly Profile Effect'),
}
if __name__ == '__main__':
    G.build('pass_s0.json', 'megapass_fanmade.html')
    G.build('pass_s1.json', 'megapass_p2_fanmade.html')
