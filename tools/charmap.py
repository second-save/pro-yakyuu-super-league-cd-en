"""Font text: byte < 0x30 starts a 2-byte code into the shared 16x16 font (332 glyphs, same in STEFC/BASEBALL/EDEFC);
0x30-0xFE = one 8x16 half-width glyph (code - 0x30); 0xFF = end. 0x023 = full-width space."""
FULL = ('左右両投打守備率本塁点今日の成績'
        '凡三振四死安犠ニエラー球ホムンデ'
        'モ亀山　野茂達川瀬戸森島高正田小'
        '早村銚子原江藤崎町西音前石橋佐々'
        '岡口上与北別府長富津端紀貫大矢中'
        '種立浪仁落合宇酒井嶋彦又南牟礼豊'
        '郭古君波池苫篠角広沢杉浦土柳飯荒'
        '秦加内宮盈林久保相塚駒元木緒方熊'
        '吉桑斉槙香水谷繁秋清堀進里鴻屋鋪'
        '白幡門辺明盛松遠脇和慈平八金真弓'
        '猪俣湯舟葛込仲伊東條辻毛鈴健奈良'
        '康竹部渡智工横哲潮鹿取下光新根阿'
        '赤福越永勝呂嶺敦沖星隆義一住幸実'
        '柴武浜名之倉岸若青初芝愛甲渕兼園'
        '河牛荘沼舗浩狙い発待てバト盗代走'
        '選手順位決定敬者警戒速負体力温存'
        'リフ交置肩捕外タ試席巧対得回責奪'
        '防御Ｓ変化制術性復現在傑数ペナレ'
        'スシズキビジョウ鑑切れセパグ敗表'
        '利ブ分失ゲ差ドベイガネルツ庄優ー'
        'ポをりける必要があます。')
HALF = 'アンダーソライルブウ レハエモスビ゛ケリシツノオマパチョックデトヘネュャタカィ゜フテ'
assert len(FULL) == 332, len(FULL)
assert len(HALF) == 42, len(HALF)


def decode(b, i=0, maxlen=80):
    """-> (text, end offset after 0xFF) or None if not a valid string"""
    out = []
    while i < len(b) and len(out) <= maxlen:
        c = b[i]
        if c == 0xff: return ''.join(out), i + 1
        if c < 0x30:
            if i + 1 >= len(b): return None
            k = c << 8 | b[i + 1]
            if k >= len(FULL): return None
            out.append(FULL[k]); i += 2
        elif c - 0x30 < len(HALF):
            out.append(HALF[c - 0x30]); i += 1
        else:
            return None
    return None
