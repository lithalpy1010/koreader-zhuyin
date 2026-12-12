#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build zh_zhuyin_data.lua for the KOReader Zhuyin keyboard.

Full dictionary (needs `pip install pypinyin`, runs on your computer):
    python3 build_zhuyin_data.py

Character set (default: traditional only):
    python3 build_zhuyin_data.py --charset big5      # traditional (Taiwan)
    python3 build_zhuyin_data.py --charset gb2312    # simplified
    python3 build_zhuyin_data.py --charset both      # both in one table

Both scripts, switchable on the keyboard (recommended):
    python3 build_zhuyin_data.py --split
    -> zh_zhuyin_data.lua (traditional) + zh_zhuyin_data_simp.lua (simplified)
    Add --starter to build tiny test versions of both without pypinyin.

Optional: put your own frequency list (most common character first, one per
line or space separated) in a text file and pass it with --freq:
    python3 build_zhuyin_data.py --freq my_freq.txt

Tiny built-in starter table (no extra packages), for testing the keyboard:
    python3 build_zhuyin_data.py --starter

Output: zh_zhuyin_data.lua  ->  copy to koreader/frontend/ui/data/keyboardlayouts/

Which characters are included: every hanzi that exists in Big5 (about 13,000,
the traditional-Chinese set used in Taiwan). Candidate order: characters in the
frequency list first (built-in list of common characters, or your --freq file),
then the rest in Big5 order (frequent characters before rare ones).

Readings come from pypinyin and follow mainland dictionaries in a few places.
Add your own corrections to EXTRA below.
"""
import argparse
import os
import re
import sys

BOPOMOFO_RE = re.compile(r"^[\u3105-\u312f\u02c7\u02ca\u02cb\u02d9]+$")

# Most common traditional characters, roughly most frequent first.
COMMON = (
    "的一是不了人我在有他這中大來上國個到說們為子和你地出道也時年得就那要下以生會自著去之過家學對可她裡後小麼心多天而能好都然沒日於起還發成事只作當想看文無開手十用主行方又如前所本見經頭面公同三已老從動兩長知民樣現分將外但身些與高意進把法此實回二理美點月明其種聲全工己話兒者向情部正名定女問力機給等幾很業最間新什打便位因重被走電四第門相次東政海口使教西再平真聽世氣信北少關並內加化由卻代軍產入先山五太水萬市眼體別處總才場師書比住員九笑性通目華報立馬命張活難神數件安表原車白應路期叫死常提感財球結量解題六七八十百千跟吃喝睡玩愛恨怕哭"
    "你妳您他她它牠祢誰哪裏這那些每各另其別每"
    "男孩朋友同事老師學生先生小姐太太爸爸媽媽哥姐弟妹爺奶爹娘兄叔伯姨舅姑嫂婆"
    "早午晚夜昨今明前後週星期禮拜春夏秋冬東南西北左右上下裡外內中間旁邊"
    "吃喝買賣給拿放帶送收找做坐站走跑跳飛游唱讀寫畫聽看說講問答叫喊笑哭愛恨怕喜歡討厭想念記忘知道懂會能可以應該必須需要"
    "紅黃藍綠黑白灰紫橙金銀"
    "車船飛機站路街橋房屋樓店市場校園醫院銀行公司工廠"
    "水火土木山河海湖江風雨雪雲霧雷電光影花草樹林鳥魚貓狗牛羊馬豬雞"
    "書報紙筆墨字詞句章節篇文章故事歌曲電影戲劇音樂畫"
    "頭髮臉眼耳鼻口嘴牙舌手腳腿腰背胸肚心肝肺骨血肉皮"
    "米麵飯菜湯茶酒奶蛋肉魚蝦果糖鹽油醋醬"
    "新舊大小多少長短高低遠近快慢輕重冷熱冰涼溫暖乾濕"
    "一二三四五六七八九十百千萬億零半雙"
    "國家政府社會經濟歷史文化科學技術教育法律"
    "台灣臺北南中東高雄桃園新竹苗栗彰化雲林嘉義屏東宜蘭花蓮基隆澎湖金門馬祖"
    "日本韓美英法德俄中華香港澳門"
)

# Most common simplified characters, roughly most frequent first.
COMMON_SIMP = (
    "的一是不了人我在有他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可她里后小么心多天而能好都然没日于起还发成事只作当想看文无开手十用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市眼体别处总才场师书比住员九笑性通目华报立马命张活难神数件安表原车白应路期叫死常提感财球结量解题六七八十百千跟吃喝睡玩爱恨怕哭"
    "你您他她它谁哪这那些每各另其别"
    "男孩朋友同事老师学生先生小姐太太爸妈哥姐弟妹爷奶叔伯姨舅姑嫂婆"
    "早午晚夜昨今明前后周星期礼拜春夏秋冬东南西北左右上下里外内中间旁边"
    "买卖给拿放带送收找做坐站走跑跳飞游唱读写画听看说讲问答叫喊笑哭爱恨怕喜欢讨厌想念记忘知道懂会能可以应该必须需要"
    "红黄蓝绿黑白灰紫橙金银"
    "车船飞机站路街桥房屋楼店市场校园医院银行公司工厂"
    "水火土木山河海湖江风雨雪云雾雷电光影花草树林鸟鱼猫狗牛羊马猪鸡"
    "书报纸笔墨字词句章节篇文章故事歌曲电影戏剧音乐画"
    "头发脸眼耳鼻口嘴牙舌手脚腿腰背胸肚心肝肺骨血肉皮"
    "米面饭菜汤茶酒奶蛋肉鱼虾果糖盐油醋酱"
    "新旧大小多少长短高低远近快慢轻重冷热冰凉温暖干湿"
    "国家政府社会经济历史文化科学技术教育法律"
    "台湾北京上海广州深圳香港澳门"
)

# Taiwan readings you want to force (char -> list of zhuyin readings).
EXTRA = {
    "血": ["ㄒㄧㄝˇ"],
    "垃": ["ㄌㄜˋ"],
    "圾": ["ㄙㄜˋ"],
}

# Tiny starter table: <char><reading>[/<reading>...], separated by spaces.
STARTER = """
你ㄋㄧˇ 妳ㄋㄧˇ 您ㄋㄧㄣˊ 好ㄏㄠˇ/ㄏㄠˋ 我ㄨㄛˇ 們ㄇㄣ˙ 是ㄕˋ 的ㄉㄜ˙/ㄉㄧˊ/ㄉㄧˋ 了ㄌㄜ˙/ㄌㄧㄠˇ 不ㄅㄨˋ
在ㄗㄞˋ 有ㄧㄡˇ 人ㄖㄣˊ 這ㄓㄜˋ 中ㄓㄨㄥ/ㄓㄨㄥˋ 大ㄉㄚˋ 來ㄌㄞˊ 上ㄕㄤˋ 國ㄍㄨㄛˊ 個ㄍㄜˋ
到ㄉㄠˋ 說ㄕㄨㄛ 他ㄊㄚ 她ㄊㄚ 它ㄊㄚ 為ㄨㄟˊ/ㄨㄟˋ 子ㄗˇ/ㄗ˙ 和ㄏㄜˊ/ㄏㄢˋ 地ㄉㄧˋ/ㄉㄜ˙ 出ㄔㄨ
也ㄧㄝˇ 時ㄕˊ 年ㄋㄧㄢˊ 得ㄉㄜˊ/ㄉㄜ˙/ㄉㄟˇ 就ㄐㄧㄡˋ 那ㄋㄚˋ 要ㄧㄠˋ 下ㄒㄧㄚˋ 以ㄧˇ 生ㄕㄥ
會ㄏㄨㄟˋ 自ㄗˋ 著ㄓㄜ˙/ㄓㄨㄛˊ/ㄓㄠ 去ㄑㄩˋ 之ㄓ 過ㄍㄨㄛˋ 家ㄐㄧㄚ 學ㄒㄩㄝˊ 對ㄉㄨㄟˋ 可ㄎㄜˇ
裡ㄌㄧˇ 後ㄏㄡˋ 小ㄒㄧㄠˇ 麼ㄇㄜ˙ 心ㄒㄧㄣ 多ㄉㄨㄛ 天ㄊㄧㄢ 而ㄦˊ 能ㄋㄥˊ 都ㄉㄡ
然ㄖㄢˊ 沒ㄇㄟˊ 日ㄖˋ 於ㄩˊ 起ㄑㄧˇ 還ㄏㄞˊ/ㄏㄨㄢˊ 發ㄈㄚ 成ㄔㄥˊ 事ㄕˋ 只ㄓˇ
作ㄗㄨㄛˋ 當ㄉㄤ 想ㄒㄧㄤˇ 看ㄎㄢˋ 文ㄨㄣˊ 無ㄨˊ 開ㄎㄞ 手ㄕㄡˇ 用ㄩㄥˋ 主ㄓㄨˇ
行ㄒㄧㄥˊ/ㄏㄤˊ 方ㄈㄤ 又ㄧㄡˋ 如ㄖㄨˊ 前ㄑㄧㄢˊ 所ㄙㄨㄛˇ 本ㄅㄣˇ 見ㄐㄧㄢˋ 經ㄐㄧㄥ 頭ㄊㄡˊ
面ㄇㄧㄢˋ 公ㄍㄨㄥ 同ㄊㄨㄥˊ 三ㄙㄢ 已ㄧˇ 老ㄌㄠˇ 從ㄘㄨㄥˊ 動ㄉㄨㄥˋ 兩ㄌㄧㄤˇ 長ㄔㄤˊ/ㄓㄤˇ
知ㄓ 民ㄇㄧㄣˊ 樣ㄧㄤˋ 現ㄒㄧㄢˋ 分ㄈㄣ/ㄈㄣˋ 將ㄐㄧㄤ 外ㄨㄞˋ 但ㄉㄢˋ 身ㄕㄣ 些ㄒㄧㄝ
與ㄩˇ/ㄩˋ 高ㄍㄠ 意ㄧˋ 進ㄐㄧㄣˋ 把ㄅㄚˇ 法ㄈㄚˇ 此ㄘˇ 實ㄕˊ 回ㄏㄨㄟˊ 二ㄦˋ
理ㄌㄧˇ 美ㄇㄟˇ 點ㄉㄧㄢˇ 月ㄩㄝˋ 明ㄇㄧㄥˊ 其ㄑㄧˊ 種ㄓㄨㄥˇ/ㄓㄨㄥˋ 聲ㄕㄥ 全ㄑㄩㄢˊ 工ㄍㄨㄥ
己ㄐㄧˇ 話ㄏㄨㄚˋ 兒ㄦˊ 者ㄓㄜˇ 向ㄒㄧㄤˋ 情ㄑㄧㄥˊ 部ㄅㄨˋ 正ㄓㄥˋ/ㄓㄥ 名ㄇㄧㄥˊ 定ㄉㄧㄥˋ
女ㄋㄩˇ 問ㄨㄣˋ 力ㄌㄧˋ 機ㄐㄧ 給ㄍㄟˇ/ㄐㄧˇ 等ㄉㄥˇ 幾ㄐㄧˇ/ㄐㄧ 很ㄏㄣˇ 業ㄧㄝˋ 最ㄗㄨㄟˋ
間ㄐㄧㄢ/ㄐㄧㄢˋ 新ㄒㄧㄣ 什ㄕㄣˊ 打ㄉㄚˇ 便ㄅㄧㄢˋ/ㄆㄧㄢˊ 位ㄨㄟˋ 因ㄧㄣ 重ㄓㄨㄥˋ/ㄔㄨㄥˊ
被ㄅㄟˋ 走ㄗㄡˇ 電ㄉㄧㄢˋ 四ㄙˋ 第ㄉㄧˋ 門ㄇㄣˊ 相ㄒㄧㄤ/ㄒㄧㄤˋ 次ㄘˋ 東ㄉㄨㄥ 政ㄓㄥˋ
海ㄏㄞˇ 口ㄎㄡˇ 使ㄕˇ 教ㄐㄧㄠˋ/ㄐㄧㄠ 西ㄒㄧ 再ㄗㄞˋ 平ㄆㄧㄥˊ 真ㄓㄣ 聽ㄊㄧㄥ 世ㄕˋ
氣ㄑㄧˋ 信ㄒㄧㄣˋ 北ㄅㄟˇ 少ㄕㄠˇ/ㄕㄠˋ 關ㄍㄨㄢ 並ㄅㄧㄥˋ 內ㄋㄟˋ 加ㄐㄧㄚ 化ㄏㄨㄚˋ 由ㄧㄡˊ
卻ㄑㄩㄝˋ 代ㄉㄞˋ 軍ㄐㄩㄣ 產ㄔㄢˇ 入ㄖㄨˋ 先ㄒㄧㄢ 山ㄕㄢ 五ㄨˇ 太ㄊㄞˋ 水ㄕㄨㄟˇ
萬ㄨㄢˋ 市ㄕˋ 眼ㄧㄢˇ 體ㄊㄧˇ 別ㄅㄧㄝˊ 處ㄔㄨˋ/ㄔㄨˇ 總ㄗㄨㄥˇ 才ㄘㄞˊ 場ㄔㄤˇ/ㄔㄤˊ 師ㄕ
書ㄕㄨ 比ㄅㄧˇ 住ㄓㄨˋ 員ㄩㄢˊ 九ㄐㄧㄡˇ 笑ㄒㄧㄠˋ 性ㄒㄧㄥˋ 通ㄊㄨㄥ 目ㄇㄨˋ 華ㄏㄨㄚˊ
報ㄅㄠˋ 立ㄌㄧˋ 馬ㄇㄚˇ 命ㄇㄧㄥˋ 張ㄓㄤ 活ㄏㄨㄛˊ 難ㄋㄢˊ/ㄋㄢˋ 神ㄕㄣˊ 數ㄕㄨˋ/ㄕㄨˇ 件ㄐㄧㄢˋ
安ㄢ 表ㄅㄧㄠˇ 原ㄩㄢˊ 車ㄔㄜ 白ㄅㄞˊ 應ㄧㄥ/ㄧㄥˋ 路ㄌㄨˋ 期ㄑㄧˊ 叫ㄐㄧㄠˋ 死ㄙˇ
常ㄔㄤˊ 提ㄊㄧˊ 感ㄍㄢˇ 球ㄑㄧㄡˊ 結ㄐㄧㄝˊ 量ㄌㄧㄤˊ/ㄌㄧㄤˋ 解ㄐㄧㄝˇ 題ㄊㄧˊ 六ㄌㄧㄡˋ 七ㄑㄧ
八ㄅㄚ 十ㄕˊ 百ㄅㄞˇ 千ㄑㄧㄢ 零ㄌㄧㄥˊ 跟ㄍㄣ 吃ㄔ 喝ㄏㄜ 睡ㄕㄨㄟˋ 玩ㄨㄢˊ
愛ㄞˋ 怕ㄆㄚˋ 哭ㄎㄨ 買ㄇㄞˇ 賣ㄇㄞˋ 拿ㄋㄚˊ 放ㄈㄤˋ 帶ㄉㄞˋ 送ㄙㄨㄥˋ 找ㄓㄠˇ
做ㄗㄨㄛˋ 坐ㄗㄨㄛˋ 站ㄓㄢˋ 跑ㄆㄠˇ 飛ㄈㄟ 唱ㄔㄤˋ 讀ㄉㄨˊ 寫ㄒㄧㄝˇ 畫ㄏㄨㄚˋ 講ㄐㄧㄤˇ
答ㄉㄚˊ/ㄉㄚ 喊ㄏㄢˇ 喜ㄒㄧˇ 歡ㄏㄨㄢ 討ㄊㄠˇ 厭ㄧㄢˋ 記ㄐㄧˋ 忘ㄨㄤˋ 道ㄉㄠˋ 懂ㄉㄨㄥˇ
能ㄋㄥˊ 需ㄒㄩ 謝ㄒㄧㄝˋ 請ㄑㄧㄥˇ 對ㄉㄨㄟˋ 抱ㄅㄠˋ 歉ㄑㄧㄢˋ 早ㄗㄠˇ 午ㄨˇ 晚ㄨㄢˇ
安ㄢ 吧ㄅㄚ˙ 呢ㄋㄜ˙ 嗎ㄇㄚ˙ 啊ㄚ˙ 啦ㄌㄚ˙ 哦ㄛˊ/ㄜˊ 喔ㄛ 嗯ㄣ 哈ㄏㄚ
書ㄕㄨ 本ㄅㄣˇ 日ㄖˋ 文ㄨㄣˊ 漢ㄏㄢˋ 字ㄗˋ 詞ㄘˊ 句ㄐㄩˋ 台ㄊㄞˊ 臺ㄊㄞˊ 灣ㄨㄢ
北ㄅㄟˇ 南ㄋㄢˊ 新ㄒㄧㄣ 竹ㄓㄨˊ 高ㄍㄠ 雄ㄒㄩㄥˊ 桃ㄊㄠˊ 園ㄩㄢˊ 紅ㄏㄨㄥˊ 黃ㄏㄨㄤˊ
藍ㄌㄢˊ 綠ㄌㄩˋ 黑ㄏㄟ 花ㄏㄨㄚ 草ㄘㄠˇ 樹ㄕㄨˋ 鳥ㄋㄧㄠˇ 魚ㄩˊ 貓ㄇㄠ 狗ㄍㄡˇ
風ㄈㄥ 雨ㄩˇ 雪ㄒㄩㄝˇ 雲ㄩㄣˊ 光ㄍㄨㄤ 火ㄏㄨㄛˇ 土ㄊㄨˇ 木ㄇㄨˋ 米ㄇㄧˇ 飯ㄈㄢˋ
茶ㄔㄚˊ 水ㄕㄨㄟˇ 酒ㄐㄧㄡˇ 肉ㄖㄡˋ 菜ㄘㄞˋ 果ㄍㄨㄛˇ 店ㄉㄧㄢˋ 校ㄒㄧㄠˋ 醫ㄧ 院ㄩㄢˋ
銀ㄧㄣˊ 房ㄈㄤˊ 屋ㄨ 樓ㄌㄡˊ 橋ㄑㄧㄠˊ 街ㄐㄧㄝ 站ㄓㄢˋ 船ㄔㄨㄢˊ 爸ㄅㄚˋ 媽ㄇㄚ
哥ㄍㄜ 姐ㄐㄧㄝˇ 弟ㄉㄧˋ 妹ㄇㄟˋ 朋ㄆㄥˊ 友ㄧㄡˇ 先ㄒㄧㄢ 誰ㄕㄨㄟˊ 哪ㄋㄚˇ 嗎ㄇㄚ˙
"""


# Traditional -> simplified, only for the characters used in STARTER.
TRAD2SIMP = dict(zip(
    "們這國個說為時會著過學對裡後麼還發當無開見經頭動兩長樣現將與進實點聲話兒問機給幾業間電門東關產軍萬體別處總場師書員華報馬張難數應結題買賣帶飛讀寫畫講記謝請愛臺灣園藍綠魚貓風雲飯醫銀樓橋媽誰漢詞鳥樹紅黃聽氣來從種嗎歡厭決義",
    "们这国个说为时会着过学对里后么还发当无开见经头动两长样现将与进实点声话儿问机给几业间电门东关产军万体别处总场师书员华报马张难数应结题买卖带飞读写画讲记谢请爱台湾园蓝绿鱼猫风云饭医银楼桥妈谁汉词鸟树红黄听气来从种吗欢厌决义",
))


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def variants(reading):
    """Neutral tone mark can be typed before or after the syllable."""
    if "˙" in reading:
        base = reading.replace("˙", "")
        return [base + "˙", "˙" + base]
    return [reading]


def big5_chars():
    out = []
    lows = list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF))
    for hi in range(0xA4, 0xFA):
        for lo in lows:
            try:
                ch = bytes([hi, lo]).decode("big5")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and "\u4e00" <= ch <= "\u9fff":
                out.append(ch)
    return out


def gb2312_chars():
    out = []
    for hi in range(0xB0, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                ch = bytes([hi, lo]).decode("gb2312")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and "\u4e00" <= ch <= "\u9fff":
                out.append(ch)
    return out


def load_freq(path):
    text = open(path, encoding="utf-8").read()
    return "".join(c for c in text if "\u4e00" <= c <= "\u9fff")


def collect_starter(charset="big5"):
    table = {}
    order = 0
    for token in STARTER.split():
        ch, readings = token[0], token[1:]
        if charset == "gb2312":
            ch = TRAD2SIMP.get(ch, ch)
        for reading in readings.split("/"):
            if not BOPOMOFO_RE.match(reading):
                print("skip bad reading:", token, file=sys.stderr)
                continue
            for code in variants(reading):
                table.setdefault(code, [])
                if ch not in [c for _, c in table[code]]:
                    table[code].append((order, ch))
                    order += 1
    return table


def collect_full(freq_path, charset):
    try:
        from pypinyin import pinyin, Style
    except ImportError:
        sys.exit("pypinyin is not installed. Run:  pip install pypinyin")

    # character sets, in the order their characters are listed
    chars = []
    if charset in ("big5", "both"):
        chars += big5_chars()
    if charset in ("gb2312", "both"):
        seen = set(chars)
        chars += [c for c in gb2312_chars() if c not in seen]

    # frequency ranking: each list is ranked on its own, so a traditional
    # character and its simplified form with equal frequency tie.
    if freq_path:
        lists = [load_freq(freq_path)]
    elif charset == "big5":
        lists = [COMMON]
    elif charset == "gb2312":
        lists = [COMMON_SIMP]
    else:
        lists = [COMMON, COMMON_SIMP]
    rank = {}
    for lst in lists:
        for i, ch in enumerate(lst):
            if ch not in rank or i < rank[ch]:
                rank[ch] = i
    base = max(len(x) for x in lists)

    table = {}
    skipped = 0
    for idx, ch in enumerate(chars):
        r = rank.get(ch, base + idx)
        if ch in EXTRA:
            readings = EXTRA[ch]
        else:
            readings = pinyin(ch, style=Style.BOPOMOFO, heteronym=True)[0]
        good = [x for x in readings if BOPOMOFO_RE.match(x)]
        if not good:
            skipped += 1
            continue
        for reading in good:
            for code in variants(reading):
                lst = table.setdefault(code, [])
                if ch not in [c for _, c in lst]:
                    lst.append((r, ch))
    print("characters:", len(chars), "without reading:", skipped, file=sys.stderr)
    return table


def write_lua(table, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("-- Zhuyin code table for zh_keyboard.lua (generated by build_zhuyin_data.py)\n")
        f.write("-- code = bopomofo syllable with tone mark (first tone: no mark)\n")
        f.write("return {\n")
        for code in sorted(table):
            cands = [c for _, c in sorted(table[code], key=lambda t: t[0])]
            if len(cands) == 1:
                f.write("    [%s] = %s,\n" % (lua_str(code), lua_str(cands[0])))
            else:
                f.write("    [%s] = { %s },\n" % (lua_str(code), ", ".join(lua_str(c) for c in cands)))
        f.write("}\n")
    print("codes:", len(table), "->", path, file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--starter", action="store_true", help="tiny built-in table, no pypinyin needed")
    ap.add_argument("--freq", help="text file with characters, most frequent first")
    ap.add_argument("--charset", choices=["big5", "gb2312", "both"], default="big5",
                    help="big5 = traditional (default), gb2312 = simplified, both = union")
    ap.add_argument("--split", action="store_true",
                    help="write two files: traditional + simplified (for the keyboard's script switch)")
    ap.add_argument("--outdir", default=".", help="folder for --split output")
    ap.add_argument("-o", "--output", default="zh_zhuyin_data.lua")
    args = ap.parse_args()

    if args.split:
        for charset, name in (("big5", "zh_zhuyin_data.lua"), ("gb2312", "zh_zhuyin_data_simp.lua")):
            table = collect_starter(charset) if args.starter else collect_full(args.freq, charset)
            write_lua(table, os.path.join(args.outdir, name))
        return

    table = collect_starter(args.charset) if args.starter else collect_full(args.freq, args.charset)
    write_lua(table, args.output)


if __name__ == "__main__":
    main()
