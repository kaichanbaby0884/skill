# 今日のストア(Infernal が Mythic で入った版)に、天使の Seraph(Mythic)のカードを Infernal のとなりへ足した画面を作る。
# 元の HTML: save_live.js で保存した bloxd.io/store(renders/store_today.html)。使い方: mythic-preview で python3 build_seraph.py
import os, re
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_wild.py'), encoding='utf-8').read().split('# ---------------- ストアのバンドル欄')[0])
s = open(os.path.join(R, 'store_today.html'), encoding='utf-8').read()
st = s.rfind('<div class="StoreCharacterCard', 0, s.index('data-store-item="infernalCharacter"'))
card = s[st:block(s, st)]
c = card.replace('infernalCharacter', 'mythicAngel').replace('/store/infernalcharacter', '/store/mythicangel')
c, n = re.subn(r'background-image: url\(&quot;[^&]*&quot;\);', 'background-image: url(&quot;%s&quot;);' % figure('ch_angel', aspect=0.8), c, count=1)
assert n == 1
c, n = re.subn(r'(<div class="StoreCharacterName">)Infernal', r'\g<1>Seraph', c)
assert n == 1
s = s[:st + len(card)] + c + s[st + len(card):]
for sid in ('winter2026Snowman', 'winter2026Jolly'):      # 冬のキャラは今日の新作ではないので NEW を外す
    i = s.index('data-store-item="%s"' % sid)
    j = s.index('<span class="StoreCharacterNew"><span class="NewBadge">NEW</span></span>', i)
    s = s[:j] + s[j + len('<span class="StoreCharacterNew"><span class="NewBadge">NEW</span></span>'):]
s = wallet(s)
s = s.replace('</body>', '<script>var h=[...document.querySelectorAll(".StoreSectionDividerTitle")].find(function(x){return x.textContent==="Characters"}),e=document.querySelector(".Store");if(h&&e)e.scrollTop+=h.getBoundingClientRect().top-e.getBoundingClientRect().top-60;</script></body>', 1)
open(os.path.join(HERE, 'store_seraph.html'), 'w', encoding='utf-8').write(s)
shot('store_seraph.html', 'store_seraph.png')
