from __future__ import annotations

import argparse
import json
import os
import socket
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PREVIEW_DATA = ROOT / "outputs" / "preview" / "preview_data.json"
SITE_DIR = ROOT / "site"
SITE_DATA_DIR = SITE_DIR / "data"
SITE_AUDIO_DIR = SITE_DIR / "audio"

DEFAULT_TTS_MODEL = "gpt-4o-mini-tts"
DEFAULT_AUDIO_FORMAT = "mp3"
DEFAULT_VOICE = "marin"
PRODUCTION_VOICES = ("marin", "cedar", "nova")
ENGLISH_VOICE = "marin"
DEFAULT_AUDITION_VOICES = ("marin", "cedar", "coral", "nova")
VOICE_LAB_SAMPLE_IDS = ("L01S01", "L01S03")

LESSON_TWENTY_BREAKDOWNS = {
    "好久不见": [
        ("好久", "a long time"),
        ("不", "not"),
        ("见", "see / meet"),
        ("好久不见", "long time no see"),
    ],
    "怎么样了": [
        ("怎么样", "how is it?"),
        ("了", "now / changed"),
        ("怎么样了", "how has it been?"),
    ],
    "还不错": [
        ("还", "still"),
        ("不错", "not bad"),
        ("还不错", "still pretty good"),
    ],
    "老样子": [
        ("老", "old"),
        ("样子", "pattern / way"),
        ("老样子", "same as usual"),
    ],
    "有空的话": [
        ("有空", "have free time"),
        ("的话", "if / in that case"),
        ("有空的话", "if you’re free"),
    ],
    "一起吃饭": [
        ("一起", "together"),
        ("吃饭", "eat a meal"),
        ("一起吃饭", "eat together"),
    ],
    "点菜": [
        ("点", "order / point to"),
        ("菜", "dishes / food"),
        ("点菜", "order food"),
    ],
    "都可以": [
        ("都", "all / both"),
        ("可以", "can / okay"),
        ("都可以", "anything is fine"),
    ],
    "我请客": [
        ("我", "I / me"),
        ("请客", "treat guests"),
        ("我请客", "my treat"),
    ],
    "下次": [
        ("下", "next"),
        ("次", "time / occurrence"),
        ("下次", "next time"),
    ],
    "认识一下": [
        ("认识", "know / meet"),
        ("一下", "for a moment"),
        ("认识一下", "get to know / meet briefly"),
    ],
    "怪不得": [
        ("怪", "blame / find strange"),
        ("不得", "cannot"),
        ("怪不得", "no wonder"),
    ],
    "开玩笑": [
        ("开", "start / open"),
        ("玩笑", "joke"),
        ("开玩笑", "joke / kid around"),
    ],
    "真的啊": [
        ("真的", "really"),
        ("啊", "reaction particle"),
        ("真的啊", "really?"),
    ],
    "太好了": [
        ("太", "too / very"),
        ("好", "good"),
        ("了", "now / changed"),
        ("太好了", "great / that’s great"),
    ],
    "别客气": [
        ("别", "don’t"),
        ("客气", "be polite / formal"),
        ("别客气", "don’t be so polite / don’t mention it"),
    ],
    "慢慢来": [
        ("慢慢", "slowly"),
        ("来", "come / do it"),
        ("慢慢来", "take your time"),
    ],
    "差不多了": [
        ("差不多", "almost / about right"),
        ("了", "now / changed"),
        ("差不多了", "almost done / about right now"),
    ],
    "回头见": [
        ("回头", "later / turn back"),
        ("见", "see / meet"),
        ("回头见", "see you later"),
    ],
}

LESSON_TWENTY_ONE_BREAKDOWNS = {
    "办公室": [
        ("办公", "handle office work"),
        ("室", "room"),
        ("办公室", "office"),
    ],
    "会议": [
        ("会", "meet"),
        ("议", "discuss"),
        ("会议", "meeting"),
    ],
    "开会": [
        ("开", "hold / start"),
        ("会", "meeting"),
        ("开会", "have a meeting"),
    ],
    "项目": [
        ("项", "item"),
        ("目", "category / item"),
        ("项目", "project"),
    ],
    "任务": [
        ("任", "assign"),
        ("务", "duty / work"),
        ("任务", "task"),
    ],
    "文件": [
        ("文", "written"),
        ("件", "item"),
        ("文件", "document / file"),
    ],
    "邮件": [
        ("邮", "mail"),
        ("件", "item"),
        ("邮件", "email"),
    ],
    "客户": [
        ("客", "guest / customer"),
        ("户", "household / account"),
        ("客户", "client / customer"),
    ],
    "经理": [
        ("经", "manage"),
        ("理", "organize / oversee"),
        ("经理", "manager"),
    ],
    "团队": [
        ("团", "group"),
        ("队", "team"),
        ("团队", "team"),
    ],
    "报告": [
        ("报", "report"),
        ("告", "tell"),
        ("报告", "report"),
    ],
    "讨论": [
        ("讨", "discuss / examine"),
        ("论", "discuss / opinion"),
        ("讨论", "discuss"),
    ],
    "完成": [
        ("完", "finish"),
        ("成", "become / complete"),
        ("完成", "complete / finish"),
    ],
    "部门": [
        ("部", "section"),
        ("门", "branch / department"),
        ("部门", "department"),
    ],
    "截止日期": [
        ("截止", "cut off / end"),
        ("日期", "date"),
        ("截止日期", "deadline"),
    ],
    "资料": [
        ("资", "resources"),
        ("料", "material"),
        ("资料", "materials / information"),
    ],
    "回复": [
        ("回", "return"),
        ("复", "reply / repeat"),
        ("回复", "reply"),
    ],
    "处理": [
        ("处", "deal with"),
        ("理", "manage / organize"),
        ("处理", "handle / deal with"),
    ],
    "进度": [
        ("进", "advance"),
        ("度", "degree / extent"),
        ("进度", "progress"),
    ],
    "加班": [
        ("加", "add"),
        ("班", "work shift"),
        ("加班", "work overtime"),
    ],
    "请假": [
        ("请", "request"),
        ("假", "leave / time off"),
        ("请假", "ask for leave"),
    ],
    "面试": [
        ("面", "face / in person"),
        ("试", "test"),
        ("面试", "interview"),
    ],
    "实习": [
        ("实", "practical / real"),
        ("习", "learn / practise"),
        ("实习", "intern / internship"),
    ],
    "代码": [
        ("代", "stand for"),
        ("码", "code / symbol"),
        ("代码", "code"),
    ],
    "正在": [
        ("正", "right now"),
        ("在", "be in / ongoing"),
        ("正在", "currently / in the middle of"),
    ],
}

LESSON_TWENTY_TWO_BREAKDOWNS = {
    "床": [("床", "bed")],
    "客厅": [("客", "guest"), ("厅", "hall / room"), ("客厅", "living room")],
    "卧室": [("卧", "lie down / sleep"), ("室", "room"), ("卧室", "bedroom")],
    "阳台": [("阳", "sun"), ("台", "platform"), ("阳台", "balcony")],
    "窗户": [("窗", "window"), ("户", "opening / household"), ("窗户", "window")],
    "沙发": [("沙发", "sofa; a sound-based loanword")],
    "书架": [("书", "book"), ("架", "rack / shelf"), ("书架", "bookshelf")],
    "衣柜": [("衣", "clothes"), ("柜", "cabinet"), ("衣柜", "wardrobe")],
    "柜子": [("柜", "cabinet"), ("子", "noun ending"), ("柜子", "cabinet")],
    "抽屉": [("抽", "pull out"), ("屉", "drawer tray"), ("抽屉", "drawer")],
    "冰箱": [("冰", "ice / cold"), ("箱", "box"), ("冰箱", "fridge")],
    "洗衣机": [("洗衣", "wash clothes"), ("机", "machine"), ("洗衣机", "washing machine")],
    "灯": [("灯", "lamp / light")],
    "墙": [("墙", "wall")],
    "地板": [("地", "ground"), ("板", "board"), ("地板", "floor")],
    "楼上": [("楼", "building / floor"), ("上", "above"), ("楼上", "upstairs")],
    "楼下": [("楼", "building / floor"), ("下", "below"), ("楼下", "downstairs")],
    "旁边": [("旁", "side"), ("边", "edge / side"), ("旁边", "beside / next to")],
    "上面": [("上", "above / on"), ("面", "side / surface"), ("上面", "on / above")],
    "下面": [("下", "below / under"), ("面", "side / surface"), ("下面", "under / below")],
    "角落": [("角", "corner"), ("落", "place / fall"), ("角落", "corner")],
    "枕头": [("枕", "pillow"), ("头", "head / noun ending"), ("枕头", "pillow")],
    "被子": [("被", "cover / quilt"), ("子", "noun ending"), ("被子", "quilt / blanket")],
    "东西": [("东", "east"), ("西", "west"), ("东西", "thing / things")],
    "收拾": [("收", "collect"), ("拾", "pick up"), ("收拾", "tidy up / put in order")],
}

LESSON_TWENTY_THREE_BREAKDOWNS = {
    "手": [("手", "hand")],
    "胳膊": [("胳膊", "arm")],
    "腿": [("腿", "leg")],
    "脚": [("脚", "foot")],
    "眼睛": [("眼", "eye"), ("睛", "eye / vision"), ("眼睛", "eyes")],
    "鼻子": [("鼻", "nose"), ("子", "noun ending"), ("鼻子", "nose")],
    "高": [("高", "high")],
    "喉咙": [("喉", "throat"), ("咙", "throat"), ("喉咙", "throat")],
    "肚子": [("肚", "belly"), ("子", "noun ending"), ("肚子", "stomach / belly")],
    "牙": [("牙", "tooth / teeth")],
    "发烧": [("发", "develop"), ("烧", "fever / burn"), ("发烧", "have a fever")],
    "咳嗽": [("咳嗽", "cough")],
    "感冒": [("感", "feel / catch"), ("冒", "come down with"), ("感冒", "have a cold")],
    "量体温": [("量", "measure"), ("体温", "body temperature"), ("量体温", "take one’s temperature")],
    "体温": [("体", "body"), ("温", "warmth / temperature"), ("体温", "body temperature")],
    "吃药": [("吃", "eat / take"), ("药", "medicine"), ("吃药", "take medicine")],
    "看医生": [("看", "see"), ("医生", "doctor"), ("看医生", "see a doctor")],
    "医院": [("医", "medical"), ("院", "institution"), ("医院", "hospital")],
    "症状": [("症", "illness / symptom"), ("状", "condition"), ("症状", "symptom")],
    "严重": [("严", "severe"), ("重", "heavy"), ("严重", "serious / severe")],
    "好一点": [("好", "better"), ("一点", "a little"), ("好一点", "a little better")],
    "哪里不舒服": [("哪里", "where"), ("不舒服", "unwell / uncomfortable"), ("哪里不舒服", "where do you feel unwell?")],
    "怎么了": [("怎么", "how / what"), ("了", "change particle"), ("怎么了", "what’s wrong?")],
    "过敏": [("过", "over / excessively"), ("敏", "sensitive"), ("过敏", "allergic / allergy")],
    "多喝水": [("多", "more / plenty"), ("喝水", "drink water"), ("多喝水", "drink plenty of water")],
}

LESSON_TWENTY_FOUR_BREAKDOWNS = {
    "天气": [("天", "sky / day"), ("气", "air"), ("天气", "weather")],
    "晴天": [("晴", "clear / sunny"), ("天", "day / sky"), ("晴天", "sunny day")],
    "阴天": [("阴", "cloudy / overcast"), ("天", "day / sky"), ("阴天", "cloudy day")],
    "下雨": [("下", "fall"), ("雨", "rain"), ("下雨", "rain / be raining")],
    "下雪": [("下", "fall"), ("雪", "snow"), ("下雪", "snow / be snowing")],
    "刮风": [("刮", "blow"), ("风", "wind"), ("刮风", "be windy")],
    "风": [("风", "wind")],
    "雨": [("雨", "rain")],
    "春天": [("春", "spring"), ("天", "season / day"), ("春天", "spring")],
    "夏天": [("夏", "summer"), ("天", "season / day"), ("夏天", "summer")],
    "秋天": [("秋", "autumn"), ("天", "season / day"), ("秋天", "autumn")],
    "冬天": [("冬", "winter"), ("天", "season / day"), ("冬天", "winter")],
    "毛衣": [("毛", "wool / hair"), ("衣", "clothing"), ("毛衣", "jumper / sweater")],
    "裤子": [("裤", "trousers"), ("子", "noun ending"), ("裤子", "trousers / pants")],
    "裙子": [("裙", "skirt"), ("子", "noun ending"), ("裙子", "skirt / dress")],
    "鞋子": [("鞋", "shoe"), ("子", "noun ending"), ("鞋子", "shoes")],
    "帽子": [("帽", "hat"), ("子", "noun ending"), ("帽子", "hat")],
    "雨伞": [("雨", "rain"), ("伞", "umbrella"), ("雨伞", "umbrella")],
    "穿": [("穿", "wear / put on")],
    "脱": [("脱", "take off")],
    "带伞": [("带", "bring / take"), ("伞", "umbrella"), ("带伞", "take an umbrella")],
    "天气预报": [("天气", "weather"), ("预报", "forecast"), ("天气预报", "weather forecast")],
    "暖和": [("暖", "warm"), ("和", "soft / mild"), ("暖和", "warm")],
    "凉快": [("凉", "cool"), ("快", "pleasant / brisk"), ("凉快", "pleasantly cool")],
    "温度": [("温", "warmth / temperature"), ("度", "degree"), ("温度", "temperature")],
}

LESSON_TWENTY_FIVE_BREAKDOWNS = {
    "比": [("比", "compare with / than")],
    "没有": [("没", "not / not have"), ("有", "have"), ("没有", "not have / there isn’t")],
    "那么": [("那", "that"), ("么", "suffix"), ("那么", "so / that / as…as")],
    "一样": [("一", "one / same"), ("样", "kind / pattern"), ("一样", "the same")],
    "不一样": [("不", "not"), ("一样", "the same"), ("不一样", "different / not the same")],
    "更快": [("更", "more"), ("快", "fast"), ("更快", "faster")],
    "更慢": [("更", "more"), ("慢", "slow"), ("更慢", "slower")],
    "更好": [("更", "more"), ("好", "good"), ("更好", "better")],
    "更差": [("更", "more"), ("差", "poor / bad"), ("更差", "worse")],
    "更多": [("更", "more"), ("多", "many / much"), ("更多", "more")],
    "更少": [("更", "more"), ("少", "few / little"), ("更少", "less / fewer")],
    "价钱": [("价", "price"), ("钱", "money"), ("价钱", "price / cost")],
    "质量": [("质", "quality"), ("量", "measure"), ("质量", "quality")],
    "味道": [("味", "taste / flavour"), ("道", "way / quality"), ("味道", "taste / flavour")],
    "环境": [("环", "surrounding"), ("境", "condition / setting"), ("环境", "environment / surroundings")],
    "服务": [("服", "serve"), ("务", "work / duty"), ("服务", "service")],
    "速度": [("速", "speed / fast"), ("度", "degree"), ("速度", "speed")],
    "距离": [("距", "distance"), ("离", "separate"), ("距离", "distance")],
    "优点": [("优", "good / excellent"), ("点", "point"), ("优点", "advantage / strong point")],
    "缺点": [("缺", "lack"), ("点", "point"), ("缺点", "disadvantage / weak point")],
    "推荐": [("推", "push"), ("荐", "recommend / present"), ("推荐", "recommend")],
    "划算": [("划", "calculate"), ("算", "reckon"), ("划算", "good value / worth it")],
    "热闹": [("热", "hot / lively"), ("闹", "bustling / noisy"), ("热闹", "lively / bustling")],
    "新鲜": [("新", "new"), ("鲜", "fresh"), ("新鲜", "fresh")],
    "分量": [("分", "portion"), ("量", "amount"), ("分量", "portion size")],
}

LESSON_TWENTY_SIX_BREAKDOWNS = {
    "麻烦你": [("麻烦", "trouble / inconvenience"), ("你", "you"), ("麻烦你", "could you please…")],
    "帮我": [("帮", "help"), ("我", "me"), ("帮我", "help me")],
    "给我": [("给", "give / for"), ("我", "me"), ("给我", "give me / for me")],
    "拿给我": [("拿", "take / hold"), ("给我", "give me"), ("拿给我", "hand it to me")],
    "带过来": [("带", "bring"), ("过来", "come over here"), ("带过来", "bring it over")],
    "等一下": [("等", "wait"), ("一下", "a moment"), ("等一下", "wait a moment")],
    "稍等": [("稍", "slightly / briefly"), ("等", "wait"), ("稍等", "just a moment")],
    "递给我": [("递", "pass / hand"), ("给我", "to me"), ("递给我", "pass it to me")],
    "试": [("试", "try / try on")],
    "试一下": [("试", "try"), ("一下", "briefly"), ("试一下", "try it / try it on")],
    "换": [("换", "change / exchange")],
    "换一个": [("换", "exchange"), ("一个", "one / another one"), ("换一个", "exchange it for another one")],
    "找一下": [("找", "look for"), ("一下", "briefly"), ("找一下", "have a look for it")],
    "店员": [("店", "shop"), ("员", "staff member"), ("店员", "shop assistant")],
    "衣服": [("衣", "clothing"), ("服", "garment"), ("衣服", "clothes / clothing")],
    "袋子": [("袋", "bag"), ("子", "noun suffix"), ("袋子", "bag")],
    "纸袋": [("纸", "paper"), ("袋", "bag"), ("纸袋", "paper bag")],
    "塑料袋": [("塑料", "plastic"), ("袋", "bag"), ("塑料袋", "plastic bag")],
    "收据": [("收", "receive"), ("据", "proof / evidence"), ("收据", "receipt")],
    "尺码": [("尺", "measure"), ("码", "code / size"), ("尺码", "clothing size")],
    "大号": [("大", "large"), ("号", "size / number"), ("大号", "large / size L")],
    "中号": [("中", "middle"), ("号", "size / number"), ("中号", "medium / size M")],
    "小号": [("小", "small"), ("号", "size / number"), ("小号", "small / size S")],
    "包起来": [("包", "wrap"), ("起来", "up"), ("包起来", "wrap it up")],
    "签字": [("签", "sign"), ("字", "written character"), ("签字", "sign / signature")],
}

LESSON_TWENTY_SEVEN_BREAKDOWNS = {
    "听懂": [("听", "listen / hear"), ("懂", "understand"), ("听懂", "understand what you hear")],
    "没听懂": [("没", "did not"), ("听懂", "understand what was heard"), ("没听懂", "didn’t understand what was said")],
    "明白了": [("明白", "understand"), ("了", "now / change marker"), ("明白了", "I understand now / got it")],
    "不明白": [("不", "not"), ("明白", "understand"), ("不明白", "not understand")],
    "意思": [("意", "idea / intention"), ("思", "thought"), ("意思", "meaning")],
    "什么意思": [("什么", "what"), ("意思", "meaning"), ("什么意思", "what does it mean?")],
    "你的意思是": [("你的", "your"), ("意思", "meaning"), ("是", "is"), ("你的意思是", "you mean…")],
    "我的意思是": [("我的", "my"), ("意思", "meaning"), ("是", "is"), ("我的意思是", "what I mean is…")],
    "我不是这个意思": [("我", "I"), ("不是", "am not"), ("这个意思", "this meaning"), ("我不是这个意思", "that’s not what I mean")],
    "你是说": [("你", "you"), ("是说", "are saying"), ("你是说", "are you saying…? / you mean…")],
    "对吗": [("对", "correct"), ("吗", "question marker"), ("对吗", "is that right?")],
    "再说一遍": [("再", "again"), ("说", "say"), ("一遍", "one complete time"), ("再说一遍", "say it again")],
    "请再说一遍": [("请", "please"), ("再说一遍", "say it again"), ("请再说一遍", "please say that again")],
    "说慢一点": [("说", "speak"), ("慢一点", "a little more slowly"), ("说慢一点", "speak a little more slowly")],
    "请说慢一点": [("请", "please"), ("说慢一点", "speak more slowly"), ("请说慢一点", "please speak a little more slowly")],
    "慢慢说": [("慢慢", "slowly"), ("说", "speak"), ("慢慢说", "speak slowly / take your time")],
    "听清楚": [("听", "hear"), ("清楚", "clearly"), ("听清楚", "hear clearly")],
    "没听清楚": [("没", "did not"), ("听清楚", "hear clearly"), ("没听清楚", "didn’t hear clearly")],
    "说清楚": [("说", "say"), ("清楚", "clearly"), ("说清楚", "make it clear")],
    "解释": [("解", "untangle / explain"), ("释", "clarify"), ("解释", "explain")],
    "解释一下": [("解释", "explain"), ("一下", "briefly"), ("解释一下", "explain it briefly")],
    "重复": [("重", "again"), ("复", "repeat / return"), ("重复", "repeat")],
    "重复一下": [("重复", "repeat"), ("一下", "briefly"), ("重复一下", "repeat it")],
    "再来一次": [("再来", "come again / do again"), ("一次", "one time"), ("再来一次", "one more time")],
    "原来是这样": [("原来", "so that’s how it is"), ("是", "is"), ("这样", "this way"), ("原来是这样", "oh, so that’s what you mean")],
}

LESSON_TWENTY_EIGHT_BREAKDOWNS = {
    "更喜欢": [("更", "more"), ("喜欢", "like"), ("更喜欢", "prefer / like more")],
    "比较喜欢": [("比较", "comparatively"), ("喜欢", "like"), ("比较喜欢", "quite like / prefer")],
    "最喜欢": [("最", "most"), ("喜欢", "like"), ("最喜欢", "like best / favourite")],
    "不太喜欢": [("不太", "not particularly"), ("喜欢", "like"), ("不太喜欢", "don’t particularly like")],
    "不怎么喜欢": [("不怎么", "not really"), ("喜欢", "like"), ("不怎么喜欢", "don’t really like")],
    "没那么喜欢": [("没那么", "not that much"), ("喜欢", "like"), ("没那么喜欢", "not that keen on")],
    "还可以": [("还", "still / fairly"), ("可以", "can / okay"), ("还可以", "it’s okay / acceptable")],
    "普通": [("普", "general"), ("通", "common"), ("普通", "ordinary / average")],
    "可以接受": [("可以", "can"), ("接受", "accept"), ("可以接受", "acceptable / can live with it")],
    "不能接受": [("不能", "cannot"), ("接受", "accept"), ("不能接受", "unacceptable / can’t accept it")],
    "哪个都可以": [("哪个", "which one"), ("都", "all / either"), ("可以", "works"), ("哪个都可以", "either one is fine")],
    "都行": [("都", "all / either"), ("行", "works"), ("都行", "either is fine")],
    "看你": [("看", "look / depend"), ("你", "you"), ("看你", "up to you")],
    "听你的": [("听", "listen to"), ("你的", "yours"), ("听你的", "I’ll go with your choice")],
    "更想": [("更", "more"), ("想", "want"), ("更想", "would rather")],
    "不太想": [("不太", "not particularly"), ("想", "want"), ("不太想", "don’t really feel like")],
    "想吃": [("想", "want / feel like"), ("吃", "eat"), ("想吃", "feel like eating")],
    "不想吃": [("不", "not"), ("想吃", "feel like eating"), ("不想吃", "don’t want to eat")],
    "换一家": [("换", "change"), ("一家", "one establishment"), ("换一家", "try another place")],
    "换个地方": [("换", "change"), ("个地方", "a place"), ("换个地方", "go somewhere else")],
    "另一个": [("另", "other"), ("一个", "one"), ("另一个", "another one / the other one")],
    "算了": [("算", "reckon / count"), ("了", "finished / change"), ("算了", "forget it / never mind")],
    "不挑": [("不", "not"), ("挑", "choose fussily"), ("不挑", "not picky")],
    "口味": [("口", "mouth"), ("味", "flavour"), ("口味", "taste / flavour preference")],
    "清淡": [("清", "light / clear"), ("淡", "mild"), ("清淡", "light / mild in flavour")],
}

LESSON_TWENTY_NINE_BREAKDOWNS = {
    "爱": [("爱", "love")],
    "爱你": [("爱", "love"), ("你", "you"), ("爱你", "love you")],
    "喜欢你": [("喜欢", "like"), ("你", "you"), ("喜欢你", "like you")],
    "想你": [("想", "think of"), ("你", "you"), ("想你", "miss you")],
    "很想你": [("很", "very"), ("想你", "miss you"), ("很想你", "miss you a lot")],
    "担心你": [("担心", "worry about"), ("你", "you"), ("担心你", "worry about you")],
    "为你担心": [("为你", "for you"), ("担心", "worry"), ("为你担心", "be worried about you")],
    "别担心": [("别", "don’t"), ("担心", "worry"), ("别担心", "don’t worry")],
    "不放心": [("不", "not"), ("放心", "feel relieved"), ("不放心", "feel uneasy / be worried")],
    "放心吧": [("放心", "feel relieved"), ("吧", "soft suggestion"), ("放心吧", "don’t worry / you can relax")],
    "安全": [("安", "peaceful"), ("全", "whole"), ("安全", "safe / safety")],
    "很安全": [("很", "very"), ("安全", "safe"), ("很安全", "very safe")],
    "有安全感": [("有", "have"), ("安全感", "sense of security"), ("有安全感", "feel safe / have security")],
    "没有安全感": [("没有", "not have"), ("安全感", "sense of security"), ("没有安全感", "not feel safe / lack security")],
    "生气": [("生", "give rise to"), ("气", "anger"), ("生气", "angry / get angry")],
    "别生气": [("别", "don’t"), ("生气", "get angry"), ("别生气", "don’t be angry")],
    "心里": [("心", "heart"), ("里", "inside"), ("心里", "in one’s heart / emotionally")],
    "心里难受": [("心里", "emotionally"), ("难受", "feel bad"), ("心里难受", "feel upset inside")],
    "感动": [("感", "feel"), ("动", "move"), ("感动", "moved / touched")],
    "关心": [("关", "concern"), ("心", "heart"), ("关心", "care about / show concern")],
    "陪我": [("陪", "accompany"), ("我", "me"), ("陪我", "stay with me / keep me company")],
    "让我觉得": [("让", "make / let"), ("我", "me"), ("觉得", "feel"), ("让我觉得", "makes me feel…")],
    "让我放心": [("让", "make / let"), ("我", "me"), ("放心", "feel relieved"), ("让我放心", "puts my mind at ease")],
    "对我来说": [("对我", "to me"), ("来说", "speaking of"), ("对我来说", "to me / as far as I’m concerned")],
    "对你来说": [("对你", "to you"), ("来说", "speaking of"), ("对你来说", "to you / as far as you’re concerned")],
}

LESSON_THIRTY_BREAKDOWNS = {
    "见家长": [("见", "meet"), ("家长", "parents / family elders"), ("见家长", "meet a partner’s parents")],
    "第一次见面": [("第一次", "first time"), ("见面", "meet"), ("第一次见面", "meet for the first time")],
    "有点紧张": [("有点", "a little"), ("紧张", "nervous"), ("有点紧张", "feel a little nervous")],
    "不用紧张": [("不用", "no need to"), ("紧张", "be nervous"), ("不用紧张", "no need to be nervous")],
    "给你介绍一下": [("给你", "to you"), ("介绍一下", "introduce briefly"), ("给你介绍一下", "let me introduce you")],
    "这是我男朋友": [("这是", "this is"), ("我", "my"), ("男朋友", "boyfriend"), ("这是我男朋友", "this is my boyfriend")],
    "这是我女朋友": [("这是", "this is"), ("我", "my"), ("女朋友", "girlfriend"), ("这是我女朋友", "this is my girlfriend")],
    "欢迎你来": [("欢迎", "welcome"), ("你来", "you coming"), ("欢迎你来", "welcome / glad you came")],
    "请进": [("请", "please"), ("进", "enter"), ("请进", "please come in")],
    "快进来": [("快", "quickly"), ("进来", "come in"), ("快进来", "come in quickly")],
    "别站着": [("别", "don’t"), ("站着", "stand there"), ("别站着", "don’t stand there")],
    "当自己家一样": [("当", "treat as"), ("自己家", "your own home"), ("一样", "the same"), ("当自己家一样", "make yourself at home")],
    "叔叔阿姨": [("叔叔", "uncle"), ("阿姨", "auntie"), ("叔叔阿姨", "uncle and auntie / polite terms for parents")],
    "饭做好了": [("饭", "meal"), ("做好了", "is ready"), ("饭做好了", "the food is ready")],
    "开饭吧": [("开饭", "start eating"), ("吧", "suggestion"), ("开饭吧", "let’s eat")],
    "多吃一点": [("多吃", "eat more"), ("一点", "a little"), ("多吃一点", "have some more")],
    "尝一尝": [("尝", "taste"), ("一尝", "one try"), ("尝一尝", "have a taste / try some")],
    "合你口味吗": [("合", "suit"), ("你口味", "your taste"), ("吗", "question"), ("合你口味吗", "is it to your taste?")],
    "特别好吃": [("特别", "especially"), ("好吃", "delicious"), ("特别好吃", "especially delicious")],
    "您太客气了": [("您", "you, polite"), ("太客气了", "too kind / polite"), ("您太客气了", "you’re too kind")],
    "说实话": [("说", "speak"), ("实话", "the truth"), ("说实话", "to be honest")],
    "虽然": [("虽然", "although / even though")],
    "不但": [("不但", "not only")],
    "而且": [("而且", "and also / moreover")],
    "一边": [("一边", "while doing / at the same time")],
}

LESSON_THIRTY_ONE_BREAKDOWNS = {
    "有一次": [("有", "have"), ("一次", "one time"), ("有一次", "once / one time")],
    "那时候": [("那", "that"), ("时候", "time"), ("那时候", "at that time / back then")],
    "我记得": [("我", "I"), ("记得", "remember"), ("我记得", "I remember")],
    "记不清了": [("记", "remember"), ("不清", "not clearly"), ("了", "now / changed"), ("记不清了", "can’t remember clearly now")],
    "还记得吗": [("还", "still"), ("记得", "remember"), ("吗", "question"), ("还记得吗", "do you still remember?")],
    "发生了什么": [("发生", "happen"), ("了", "completed"), ("什么", "what"), ("发生了什么", "what happened?")],
    "刚开始": [("刚", "just"), ("开始", "begin"), ("刚开始", "at first")],
    "过了一会儿": [("过了", "passed"), ("一会儿", "a short while"), ("过了一会儿", "after a little while")],
    "突然": [("突", "sudden"), ("然", "so / like that"), ("突然", "suddenly")],
    "没想到": [("没", "did not"), ("想到", "think of / expect"), ("没想到", "unexpectedly / didn’t expect")],
    "结果": [("结", "conclude"), ("果", "result"), ("结果", "as a result / it turned out")],
    "最后才知道": [("最后", "in the end"), ("才", "only then"), ("知道", "know"), ("最后才知道", "only found out in the end")],
    "原来如此": [("原来", "so it turns out"), ("如此", "like this"), ("原来如此", "oh, so that’s what happened")],
    "从那以后": [("从", "from"), ("那以后", "after that"), ("从那以后", "from then on")],
    "回想起来": [("回想", "think back"), ("起来", "begin / rise"), ("回想起来", "thinking back on it")],
    "印象很深": [("印象", "impression"), ("很深", "very deep"), ("印象很深", "leave a strong impression")],
    "忘不了": [("忘", "forget"), ("不了", "cannot"), ("忘不了", "can’t forget")],
    "讲个故事": [("讲", "tell"), ("个故事", "a story"), ("讲个故事", "tell a story")],
    "给你讲一下": [("给你", "to you"), ("讲一下", "tell briefly"), ("给你讲一下", "let me tell you about it")],
    "故事": [("故", "event / cause"), ("事", "matter"), ("故事", "story")],
    "那天早上": [("那天", "that day"), ("早上", "morning"), ("那天早上", "that morning")],
    "在路上": [("在", "at"), ("路上", "on the road"), ("在路上", "on the way / along the road")],
    "迷路了": [("迷路", "get lost"), ("了", "completed / now"), ("迷路了", "got lost")],
    "找不到路": [("找不到", "cannot find"), ("路", "way / road"), ("找不到路", "can’t find the way")],
    "问路": [("问", "ask"), ("路", "way / road"), ("问路", "ask for directions")],
}

VOCABULARY_BREAKDOWNS = {
    20: LESSON_TWENTY_BREAKDOWNS,
    21: LESSON_TWENTY_ONE_BREAKDOWNS,
    22: LESSON_TWENTY_TWO_BREAKDOWNS,
    23: LESSON_TWENTY_THREE_BREAKDOWNS,
    24: LESSON_TWENTY_FOUR_BREAKDOWNS,
    25: LESSON_TWENTY_FIVE_BREAKDOWNS,
    26: LESSON_TWENTY_SIX_BREAKDOWNS,
    27: LESSON_TWENTY_SEVEN_BREAKDOWNS,
    28: LESSON_TWENTY_EIGHT_BREAKDOWNS,
    29: LESSON_TWENTY_NINE_BREAKDOWNS,
    30: LESSON_THIRTY_BREAKDOWNS,
    31: LESSON_THIRTY_ONE_BREAKDOWNS,
}


def _load_env() -> None:
    for filename in (".env", ".env.local"):
        path = ROOT / filename
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'\"")
            os.environ.setdefault(key, value)


def _load_payload() -> dict[str, Any]:
    if not PREVIEW_DATA.exists():
        raise FileNotFoundError(
            f"Missing {PREVIEW_DATA}. Run `PYTHONPATH=src python3 -m mandarin_workbook.cli preview` first."
        )
    return json.loads(PREVIEW_DATA.read_text(encoding="utf-8"))


def _tts_modes(payload: dict[str, Any]) -> dict[str, str]:
    return {mode["mode"]: mode["instruction"] for mode in payload["tts_modes"]}


def _audio_relative_path(lesson: int, section: str, item_id: str, *, voice: str | None = None) -> str:
    suffix = f"-{voice}" if voice else ""
    return f"audio/lesson-{lesson:02d}/{section}/{item_id}{suffix}.{DEFAULT_AUDIO_FORMAT}"


def _voice_audio_relative_path(voice: str, lesson: int, section: str, item_id: str) -> str:
    return f"audio/{voice}/lesson-{lesson:02d}/{section}/{item_id}.{DEFAULT_AUDIO_FORMAT}"


def _english_audio_relative_path(lesson: int, section: str, item_id: str) -> str:
    return f"audio/english/{ENGLISH_VOICE}/lesson-{lesson:02d}/{section}/{item_id}.{DEFAULT_AUDIO_FORMAT}"


def _slug(value: str) -> str:
    return "".join(character if character.isalnum() else "-" for character in value.lower()).strip("-")


def _site_line(line: dict[str, Any], lesson: int, section: str, index: int) -> dict[str, Any]:
    audio_id = line["id"].lower()
    return {
        "index": index,
        "id": line["id"],
        "chinese": line["chinese"],
        "pinyin": line["pinyin"],
        "pronunciationGuide": line["pronunciation_guide"],
        "literalEnglish": line["literal_english"],
        "naturalEnglish": line["natural_english"],
        "grammarNote": line.get("grammar_note", ""),
        "communicativeFunction": line.get("communicative_function", ""),
        "speaker": line.get("speaker"),
        "audio": _voice_audio_relative_path(DEFAULT_VOICE, lesson, section, audio_id),
        "audioByVoice": {
            voice: _voice_audio_relative_path(voice, lesson, section, audio_id)
            for voice in PRODUCTION_VOICES
        },
        "englishAudio": _english_audio_relative_path(lesson, section, audio_id),
    }


def _vocabulary_breakdown(
    lesson_number: int,
    chinese: str,
    literal_english: str,
    natural_english: str,
) -> list[dict[str, str]]:
    curated = VOCABULARY_BREAKDOWNS.get(lesson_number, {}).get(chinese)
    if curated:
        return [{"chinese": part, "english": meaning} for part, meaning in curated]
    if lesson_number < 22:
        return []

    # Permanent fallback for future lessons: show a literal construction line and
    # the natural meaning even before a hand-tuned morpheme breakdown is authored.
    rows = [{"chinese": chinese, "english": literal_english}]
    if natural_english != literal_english:
        rows.append({"chinese": chinese, "english": natural_english})
    return rows


def build_site_data(payload: dict[str, Any] | None = None, *, lessons: set[int] | None = None) -> dict[str, Any]:
    payload = payload or _load_payload()
    lessons = lessons or {1, 2, 3}
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    lesson_rows = []
    for lesson in payload["lessons"]:
        lesson_number = lesson["number"]
        if lesson_number not in lessons:
            continue
        lesson_rows.append(
            {
                "number": lesson_number,
                "title": lesson["title"],
                "communicativeGoal": lesson["communicative_goal"],
                "vocabularyFocus": lesson["vocabulary_focus"],
                "grammarFocus": lesson["grammar_focus"],
                "pronunciationFocus": lesson["pronunciation_focus"],
                "sections": {
                    "words": [
                        {
                            "index": index,
                            "id": item["id"],
                            "chinese": item["chinese"],
                            "pinyin": item["pinyin"],
                            "pronunciationGuide": item["pronunciation_guide"],
                            "literalEnglish": item["literal_english"],
                            "naturalEnglish": item["natural_english"],
                            "breakdown": _vocabulary_breakdown(
                                lesson_number,
                                item["chinese"],
                                item["literal_english"],
                                item["natural_english"],
                            ),
                            "notes": item["notes"],
                            "communicativeFunction": item["communicative_function"],
                            "audio": _voice_audio_relative_path(
                                DEFAULT_VOICE, lesson_number, "vocabulary", item["id"].lower()
                            ),
                            "audioByVoice": {
                                voice: _voice_audio_relative_path(
                                    voice, lesson_number, "vocabulary", item["id"].lower()
                                )
                                for voice in PRODUCTION_VOICES
                            },
                            "englishAudio": _english_audio_relative_path(
                                lesson_number, "vocabulary", item["id"].lower()
                            ),
                        }
                        for index, item in enumerate(lesson["vocabulary"], start=1)
                    ],
                    "sentences": [
                        _site_line(line, lesson_number, "sentences", index)
                        for index, line in enumerate(lesson["sentences"], start=1)
                    ],
                    "stories": [
                        _site_line(line, lesson_number, "stories", index)
                        for index, line in enumerate((lesson.get("story") or {}).get("lines", ()), start=1)
                    ],
                    "dialogues": [
                        _site_line(line, lesson_number, "dialogues", index)
                        for index, line in enumerate(lesson.get("dialogue", ()), start=1)
                    ],
                },
            }
        )
    generated_lessons = [lesson["number"] for lesson in lesson_rows]
    if not generated_lessons:
        requested = ", ".join(str(number) for number in sorted(lessons))
        raise RuntimeError(f"No generated lesson data found for requested lessons: {requested}.")
    site_payload = {
        "metadata": {
            **payload["metadata"],
            "scope": f"manual-review Lessons {min(generated_lessons)}–{max(generated_lessons)}",
            "generated_lessons": generated_lessons,
            "review_gate": f"STOP_AFTER_LESSON_{max(generated_lessons)}",
            "production_voices": list(PRODUCTION_VOICES),
            "english_voice": ENGLISH_VOICE,
        },
        "lessons": lesson_rows,
        "voiceLab": build_voice_lab_data(payload),
    }
    (SITE_DATA_DIR / "course.json").write_text(
        json.dumps(site_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return site_payload


def build_voice_lab_data(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or _load_payload()
    modes = payload["tts_modes"]
    lesson_one = next(lesson for lesson in payload["lessons"] if lesson["number"] == 1)
    sample_lines = [line for line in lesson_one["sentences"] if line["id"] in VOICE_LAB_SAMPLE_IDS]
    samples = []
    for line in sample_lines:
        variants = []
        for mode in modes:
            mode_name = mode["mode"]
            for voice in DEFAULT_AUDITION_VOICES:
                variants.append(
                    {
                        "voice": voice,
                        "mode": mode_name,
                        "purpose": mode["purpose"],
                        "instruction": mode["instruction"],
                        "audio": _audio_relative_path(
                            1,
                            "voice-lab",
                            f"{line['id'].lower()}-{_slug(mode_name)}",
                            voice=voice,
                        ),
                    }
                )
        samples.append(
            {
                "id": line["id"],
                "chinese": line["chinese"],
                "pinyin": line["pinyin"],
                "naturalEnglish": line["natural_english"],
                "variants": variants,
            }
        )
    return {
        "lesson": 1,
        "voices": list(DEFAULT_AUDITION_VOICES),
        "modes": modes,
        "samples": samples,
    }


def export_site_data(args: argparse.Namespace) -> None:
    lesson_numbers = set(args.lessons or [1, 2, 3])
    site_payload = build_site_data(lessons=lesson_numbers)
    generated = ", ".join(str(number) for number in site_payload["metadata"]["generated_lessons"])
    print(f"Exported site/data/course.json for lessons {generated}.")


def _speech_request(*, api_key: str, model: str, voice: str, instructions: str, text: str) -> bytes:
    body = json.dumps(
        {
            "model": model,
            "voice": voice,
            "input": text,
            "instructions": instructions,
            "response_format": DEFAULT_AUDIO_FORMAT,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/audio/speech",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            retryable = error.code in {408, 409, 429, 500, 502, 503, 504}
            if not retryable or attempt == 2:
                detail = error.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"OpenAI TTS request failed with HTTP {error.code}: {detail}") from error
        except (TimeoutError, socket.timeout, urllib.error.URLError):
            if attempt == 2:
                raise
        time.sleep(2**attempt)
    raise RuntimeError("OpenAI TTS request failed after retries.")


def _write_audio(
    *,
    api_key: str,
    model: str,
    voice: str,
    instructions: str,
    text: str,
    output_path: Path,
    force: bool,
) -> bool:
    if output_path.exists() and not force:
        return False
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio = _speech_request(api_key=api_key, model=model, voice=voice, instructions=instructions, text=text)
    tmp_path = output_path.with_suffix(f".tmp.{DEFAULT_AUDIO_FORMAT}")
    tmp_path.write_bytes(audio)
    tmp_path.replace(output_path)
    return True


def _append_line_audio_tasks(
    tasks: list[dict[str, str | int]],
    line: dict[str, Any],
    *,
    lesson_number: int,
    section: str,
    instructions: str,
    voices: tuple[str, ...],
    include_english: bool,
) -> None:
    line_id = line["id"].lower()
    for voice in voices:
        tasks.append(
            {
                "lesson": lesson_number,
                "section": section,
                "id": line_id,
                "text": line["chinese"],
                "instructions": instructions,
                "voice": voice,
                "language": "mandarin",
                "path": _voice_audio_relative_path(voice, lesson_number, section, line_id),
            }
        )
    if include_english:
        tasks.append(
            {
                "lesson": lesson_number,
                "section": section,
                "id": line_id,
                "text": line["natural_english"],
                "instructions": "Say this English translation naturally and briefly. Use a warm, clear voice. Do not add extra words.",
                "voice": ENGLISH_VOICE,
                "language": "english",
                "path": _english_audio_relative_path(lesson_number, section, line_id),
            }
        )


def _audio_tasks(
    payload: dict[str, Any],
    *,
    lessons: set[int],
    sections: set[str] | None = None,
    voices: tuple[str, ...] | list[str] | None = None,
    include_english: bool = False,
) -> list[dict[str, str | int]]:
    modes = _tts_modes(payload)
    sections = sections or {"vocabulary", "sentences", "stories", "dialogues"}
    voices = tuple(voices or (os.environ.get("OPENAI_TTS_NARRATOR_VOICE", DEFAULT_VOICE),))
    tasks: list[dict[str, str | int]] = []
    for lesson in payload["lessons"]:
        lesson_number = lesson["number"]
        if lesson_number not in lessons:
            continue
        if "vocabulary" in sections:
            for item in lesson["vocabulary"]:
                for voice in voices:
                    tasks.append(
                        {
                            "lesson": lesson_number,
                            "section": "vocabulary",
                            "id": item["id"].lower(),
                            "text": item["chinese"],
                            "instructions": modes["vocabulary_audio"],
                            "voice": voice,
                            "language": "mandarin",
                            "path": _voice_audio_relative_path(voice, lesson_number, "vocabulary", item["id"].lower()),
                        }
                    )
                if include_english:
                    tasks.append(
                        {
                            "lesson": lesson_number,
                            "section": "vocabulary",
                            "id": item["id"].lower(),
                            "text": item["natural_english"],
                            "instructions": "Say this English meaning naturally and briefly. Use a warm, clear voice. Do not add extra words.",
                            "voice": ENGLISH_VOICE,
                            "language": "english",
                            "path": _english_audio_relative_path(lesson_number, "vocabulary", item["id"].lower()),
                        }
                    )
        if "sentences" in sections:
            for line in lesson["sentences"]:
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="sentences",
                    instructions=modes["sentence_audio"],
                    voices=voices,
                    include_english=include_english,
                )
        if "stories" in sections and lesson.get("story"):
            for line in lesson["story"]["lines"]:
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="stories",
                    instructions=modes["story_narrator"],
                    voices=voices,
                    include_english=include_english,
                )
        if "dialogues" in sections:
            for line in lesson.get("dialogue", ()):
                _append_line_audio_tasks(
                    tasks,
                    line,
                    lesson_number=lesson_number,
                    section="dialogues",
                    instructions=modes["dialogue_two_speaker"],
                    voices=voices,
                    include_english=include_english,
                )
    return tasks


def generate_lesson_audio(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    available_lesson_numbers = {lesson["number"] for lesson in payload["lessons"]}
    lesson_numbers = set(args.lessons) if args.lessons else available_lesson_numbers
    # Audio generation may target only one lesson, but the player should continue
    # to expose the complete generated course rather than that temporary subset.
    build_site_data(payload, lessons=available_lesson_numbers)
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    sections = set(args.sections or ["vocabulary", "sentences", "stories", "dialogues"])
    voices = tuple(args.voices or PRODUCTION_VOICES)
    tasks = _audio_tasks(
        payload,
        lessons=lesson_numbers,
        sections=sections,
        voices=voices,
        include_english=args.english,
    )
    if args.limit:
        tasks = tasks[: args.limit]
    created = 0
    skipped = 0
    for index, task in enumerate(tasks, start=1):
        relative = str(task["path"])
        output_path = SITE_DIR / relative
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=str(task["voice"]),
            instructions=str(task["instructions"]),
            text=str(task["text"]),
            output_path=output_path,
            force=args.force,
        )
        if wrote:
            created += 1
            print(f"[{index}/{len(tasks)}] wrote {relative}", flush=True)
        else:
            skipped += 1
            print(f"[{index}/{len(tasks)}] kept {relative}", flush=True)
    print(f"Audio complete: {created} written, {skipped} skipped.", flush=True)


def generate_auditions(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    modes = _tts_modes(payload)
    sample_texts = [
        payload["lessons"][0]["vocabulary"][0]["chinese"],
        payload["lessons"][0]["sentences"][0]["chinese"],
        payload["lessons"][1]["sentences"][8]["chinese"],
        payload["lessons"][2]["sentences"][15]["chinese"],
    ]
    voices = tuple(args.voices or DEFAULT_AUDITION_VOICES)
    for voice in voices:
        combined_text = "\n".join(sample_texts)
        relative = _audio_relative_path(0, "auditions", "mandarin-sample", voice=voice)
        output_path = SITE_DIR / relative
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=voice,
            instructions=modes["sentence_audio"],
            text=combined_text,
            output_path=output_path,
            force=args.force,
        )
        status = "wrote" if wrote else "kept"
        print(f"{status} {relative}")


def generate_voice_lab(args: argparse.Namespace) -> None:
    _load_env()
    payload = _load_payload()
    build_site_data(payload, lessons={1, 2, 3})
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in the environment, .env, or .env.local.")
    model = os.environ.get("OPENAI_TTS_MODEL", DEFAULT_TTS_MODEL)
    lab = build_voice_lab_data(payload)
    tasks = []
    for sample in lab["samples"]:
        for variant in sample["variants"]:
            tasks.append(
                {
                    "text": sample["chinese"],
                    "voice": variant["voice"],
                    "instructions": variant["instruction"],
                    "audio": variant["audio"],
                }
            )
    if args.limit:
        tasks = tasks[: args.limit]
    created = 0
    skipped = 0
    for index, task in enumerate(tasks, start=1):
        output_path = SITE_DIR / task["audio"]
        wrote = _write_audio(
            api_key=api_key,
            model=model,
            voice=task["voice"],
            instructions=task["instructions"],
            text=task["text"],
            output_path=output_path,
            force=args.force,
        )
        if wrote:
            created += 1
            print(f"[{index}/{len(tasks)}] wrote {task['audio']}", flush=True)
        else:
            skipped += 1
            print(f"[{index}/{len(tasks)}] kept {task['audio']}", flush=True)
    print(f"Voice lab complete: {created} written, {skipped} skipped.", flush=True)


def add_audio_subcommands(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    site_data = subparsers.add_parser("site-data", help="Export static JSON data for the GitHub Pages player")
    site_data.add_argument("--lessons", nargs="+", type=int, help="Lesson numbers to export; defaults to 1 2 3")
    site_data.set_defaults(handler=export_site_data)

    audio = subparsers.add_parser("audio", help="Generate OpenAI TTS audio for generated preview lessons")
    audio.add_argument("--lessons", nargs="+", type=int, help="Lesson numbers to generate; defaults to generated preview lessons")
    audio.add_argument(
        "--sections",
        nargs="+",
        choices=("vocabulary", "sentences", "stories", "dialogues"),
        help="Sections to generate; defaults to all course sections",
    )
    audio.add_argument("--voices", nargs="+", help="Mandarin voices to generate; defaults to marin cedar nova")
    audio.add_argument("--english", action="store_true", help="Also generate English translation clips with the English voice")
    audio.add_argument("--limit", type=int, help="Generate only the first N clips for testing")
    audio.add_argument("--force", action="store_true", help="Regenerate audio files that already exist")
    audio.set_defaults(handler=generate_lesson_audio)

    audition = subparsers.add_parser("audition-voices", help="Generate a small Mandarin voice audition set")
    audition.add_argument("--voices", nargs="+", help="Voice names to audition")
    audition.add_argument("--force", action="store_true", help="Regenerate audition files that already exist")
    audition.set_defaults(handler=generate_auditions)

    voice_lab = subparsers.add_parser("voice-lab", help="Generate Lesson 1 voice/prompt comparison audio")
    voice_lab.add_argument("--limit", type=int, help="Generate only the first N lab clips for testing")
    voice_lab.add_argument("--force", action="store_true", help="Regenerate lab audio files that already exist")
    voice_lab.set_defaults(handler=generate_voice_lab)
