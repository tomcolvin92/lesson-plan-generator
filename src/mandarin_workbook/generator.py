from __future__ import annotations

import re
from collections.abc import Iterable

from .catalog import ASSUMED_VOCABULARY, VOCABULARY, ids_for_chinese
from .config import LessonObjective, load_lesson_objectives
from .models import Lesson, Line, Story
from .pronunciation import pronunciation_guide


EXTRA_PINYIN = {
    "李明": "Lǐ Míng",
    "王丽": "Wáng Lì",
    "小王": "Xiǎo Wáng",
    "小林": "Xiǎo Lín",
    "小李": "Xiǎo Lǐ",
    "小张": "Xiǎo Zhāng",
    "小陈": "Xiǎo Chén",
    "李": "Lǐ",
    "王": "Wáng",
    "问": "wèn",
    "对": "duì",
    "认真": "rènzhēn",
}


def _pinyin_dictionary() -> dict[str, str]:
    result = dict(EXTRA_PINYIN)
    result.update({item.chinese: item.pinyin for item in ASSUMED_VOCABULARY})
    for items in VOCABULARY.values():
        result.update({item.chinese: item.pinyin for item in items})
    return result


def to_pinyin(chinese: str) -> str:
    dictionary = _pinyin_dictionary()
    tokens = sorted(dictionary, key=len, reverse=True)
    remaining = re.sub(r"[，。？！、；：\s]", "", chinese)
    output: list[str] = []
    while remaining:
        match = next((token for token in tokens if remaining.startswith(token)), None)
        if match is None:
            raise ValueError(f"No controlled pinyin mapping for: {remaining[0]} in {chinese}")
        output.append(dictionary[match])
        remaining = remaining[len(match) :]
    return " ".join(output)


def _line(
    lesson: int,
    index: int,
    chinese: str,
    literal: str,
    natural: str,
    refs: Iterable[str],
    objective: LessonObjective,
    *,
    line_type: str = "sentence",
    speaker: str | None = None,
    conversation_move: str = "",
) -> Line:
    prefix = {"sentence": "S", "dialogue": "D", "story": "T"}[line_type]
    pinyin = to_pinyin(chinese)
    return Line(
        id=f"L{lesson:02d}{prefix}{index:02d}",
        chinese=chinese,
        pinyin=pinyin,
        pronunciation_guide=pronunciation_guide(pinyin),
        literal_english=literal,
        natural_english=natural,
        vocabulary_ids=ids_for_chinese(*refs),
        grammar_note=objective.grammar_focus,
        communicative_function=objective.communicative_goal,
        conversation_move=conversation_move,
        speaker=speaker,
    )


def _lesson_one_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("你好，我叫李明。", "hello, I am-called Li Ming", "Hello, my name is Li Ming.", ("你好", "我", "叫")),
        ("你好，我叫王丽。", "hello, I am-called Wang Li", "Hello, my name is Wang Li.", ("你好", "我", "叫")),
        ("请问，你叫什么名字？", "please-ask, you are-called what name", "Excuse me, what’s your name?", ("请问", "你", "叫", "什么", "名字")),
        ("我叫李明。", "I am-called Li Ming", "My name is Li Ming.", ("我", "叫")),
        ("她叫王丽。", "she is-called Wang Li", "Her name is Wang Li.", ("她", "叫")),
        ("他叫小王。", "he is-called Xiao Wang", "His name is Xiao Wang.", ("他", "叫")),
        ("我姓李。", "I surname Li", "My surname is Li.", ("我", "姓")),
        ("她姓王。", "she surname Wang", "Her surname is Wang.", ("她", "姓")),
        ("你姓什么？", "you surname what", "What is your surname?", ("你", "姓", "什么")),
        ("认识你。", "meet you", "Nice to meet you.", ("认识", "你")),
        ("你好，老师。", "hello, teacher", "Hello, teacher.", ("你好", "老师")),
        ("你好，学生。", "hello, student", "Hello, student.", ("你好", "学生")),
        ("再见，老师。", "goodbye, teacher", "Goodbye, teacher.", ("再见", "老师")),
        ("再见，朋友。", "goodbye, friend", "Goodbye, my friend.", ("再见", "朋友")),
        ("这位是李明。", "this-person be Li Ming", "This is Li Ming.", ("这位", "是")),
    ]
    identities = [
        ("我", "学生", "I", "a student"),
        ("你", "老师", "you", "a teacher"),
        ("他", "学生", "he", "a student"),
        ("她", "老师", "she", "a teacher"),
        ("李明", "老师", "Li Ming", "a teacher"),
        ("王丽", "学生", "Wang Li", "a student"),
        ("小王", "朋友", "Xiao Wang", "a friend"),
        ("小林", "学生", "Xiao Lin", "a student"),
    ]
    for subject, role, english_subject, english_role in identities:
        ref_subject = subject if subject in {"我", "你", "他", "她"} else "人"
        be = "am" if english_subject == "I" else "are" if english_subject == "you" else "is"
        rows.append((f"{subject}是{role}。", f"{english_subject} be {english_role}", f"{english_subject} {be} {english_role}.", (ref_subject, "是", role)))
    countries = [
        ("我", "中国", "I", "Chinese"),
        ("你", "英国", "you", "British"),
        ("他", "美国", "he", "American"),
        ("她", "中国", "she", "Chinese"),
        ("李明", "英国", "Li Ming", "British"),
        ("王丽", "美国", "Wang Li", "American"),
    ]
    country_names = {"中国": "China", "英国": "Britain", "美国": "America"}
    for subject, country, english_subject, adjective in countries:
        ref_subject = subject if subject in {"我", "你", "他", "她"} else "人"
        be = "am" if english_subject == "I" else "are" if english_subject == "you" else "is"
        rows.append((f"{subject}是{country}人。", f"{english_subject} be {country_names[country]} person", f"{english_subject} {be} {adjective}.", (ref_subject, "是", country, "人")))
    negatives = [
        ("我", "老师", "I", "a teacher"),
        ("你", "学生", "you", "a student"),
        ("他", "英国人", "he", "British"),
        ("她", "美国人", "she", "American"),
        ("李明", "学生", "Li Ming", "a student"),
        ("王丽", "老师", "Wang Li", "a teacher"),
        ("小王", "美国人", "Xiao Wang", "American"),
        ("小林", "老师", "Xiao Lin", "a teacher"),
    ]
    for subject, complement, english_subject, english_complement in negatives:
        ref_subject = subject if subject in {"我", "你", "他", "她"} else "人"
        refs = [ref_subject, "不是"]
        refs.extend(word for word in ("中国", "英国", "美国", "人", "老师", "学生") if word in complement)
        be = "am" if english_subject == "I" else "are" if english_subject == "you" else "is"
        rows.append((f"{subject}不是{complement}。", f"{english_subject} not-be {english_complement}", f"{english_subject} {be} not {english_complement}.", tuple(refs)))
    questions = [
        ("你", "学生", "you", "a student"),
        ("他", "老师", "he", "a teacher"),
        ("她", "中国人", "she", "Chinese"),
        ("你", "英国人", "you", "British"),
        ("李明", "美国人", "Li Ming", "American"),
        ("王丽", "老师", "Wang Li", "a teacher"),
        ("他", "朋友", "he", "a friend"),
        ("她", "学生", "she", "a student"),
    ]
    for subject, complement, english_subject, english_complement in questions:
        ref_subject = subject if subject in {"你", "他", "她"} else "人"
        refs = [ref_subject, "是", "吗"]
        refs.extend(word for word in ("中国", "英国", "美国", "人", "老师", "学生", "朋友") if word in complement)
        question_be = "Are" if english_subject == "you" else "Is"
        rows.append((f"{subject}是{complement}吗？", f"{english_subject} be {english_complement} question", f"{question_be} {english_subject} {english_complement}?", tuple(refs)))
    rows.extend(
        [
            ("你是哪国人？", "you be which-country person", "What nationality are you?", ("你", "是", "哪国人")),
            ("他是哪国人？", "he be which-country person", "What nationality is he?", ("他", "是", "哪国人")),
            ("她是哪国人？", "she be which-country person", "What nationality is she?", ("她", "是", "哪国人")),
            ("李明是我的朋友。", "Li Ming be my friend", "Li Ming is my friend.", ("人", "是", "我", "的", "朋友")),
            ("王丽是她的朋友。", "Wang Li be her friend", "Wang Li is her friend.", ("人", "是", "她", "的", "朋友")),
            ("你认识李明吗？", "you know Li Ming question", "Do you know Li Ming?", ("你", "认识", "吗")),
            ("他认识王丽吗？", "he know Wang Li question", "Does he know Wang Li?", ("他", "认识", "吗")),
            ("我认识这位老师。", "I know this-person teacher", "I know this teacher.", ("我", "认识", "这位", "老师")),
            ("她认识这位学生。", "she know this-person student", "She knows this student.", ("她", "认识", "这位", "学生")),
            ("请问，这位叫什么名字？", "please-ask, this-person is-called what name", "Excuse me, what is this person’s name?", ("请问", "这位", "叫", "什么", "名字")),
            ("这位是我的老师。", "this-person be my teacher", "This is my teacher.", ("这位", "是", "我", "的", "老师")),
            ("这位是她的朋友。", "this-person be her friend", "This is her friend.", ("这位", "是", "她", "的", "朋友")),
            ("我不是他的老师。", "I not-be his teacher", "I’m not his teacher.", ("我", "不是", "他", "的", "老师")),
            ("我叫小林。", "I am-called Xiao Lin", "My name is Xiao Lin.", ("我", "叫")),
            ("这位叫小王。", "this-person is-called Xiao Wang", "This person is called Xiao Wang.", ("这位", "叫")),
        ]
    )
    return rows


def _lesson_two_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("你今天怎么样？", "you today how", "How are you today?", ("你", "今天", "怎么样")),
        ("我今天很好。", "I today very good", "I’m very well today.", ("我", "今天", "很", "好")),
        ("我还好，谢谢。", "I still good, thanks", "I’m okay, thank you.", ("我", "还好", "谢谢")),
        ("我不错，你呢？", "I not-bad, you and?", "I’m pretty good. How about you?", ("我", "不错", "你", "呢")),
        ("他现在怎么样？", "he now how", "How is he now?", ("他", "现在", "怎么样")),
        ("她现在很好。", "she now very good", "She’s very well now.", ("她", "现在", "很", "好")),
        ("你忙吗？", "you busy question", "Are you busy?", ("你", "忙", "吗")),
        ("我很忙。", "I very busy", "I’m very busy.", ("我", "很", "忙")),
        ("他也很忙。", "he also very busy", "He’s also very busy.", ("他", "也", "很", "忙")),
        ("她不忙。", "she not busy", "She isn’t busy.", ("她", "不", "忙")),
    ]
    states = [
        ("累", "tired"),
        ("饿", "hungry"),
        ("渴", "thirsty"),
        ("开心", "happy"),
        ("难过", "sad"),
        ("高兴", "glad"),
    ]
    subjects = [("我", "I"), ("你", "you"), ("他", "he"), ("她", "she")]
    for state, english in states:
        subject, english_subject = subjects[(len(rows) // 2) % len(subjects)]
        be = "am" if english_subject == "I" else "are" if english_subject == "you" else "is"
        rows.append((f"{subject}很{state}。", f"{english_subject} very {english}", f"{english_subject.capitalize()} {be} very {english}.", (subject, "很", state)))
        rows.append((f"{subject}{state}吗？", f"{english_subject} {english} question", f"{be.capitalize()} {english_subject} {english}?", (subject, state, "吗")))
        rows.append((f"{subject}有一点{state}。", f"{english_subject} have a-little {english}", f"{english_subject.capitalize()} {be} a little {english}.", (subject, "有一点", state)))
    rows.extend(
        [
            ("我太累了。", "I too tired change", "I’m so tired now.", ("我", "太", "累", "了")),
            ("你太忙了。", "you too busy change", "You’re too busy now.", ("你", "太", "忙", "了")),
            ("他太饿了。", "he too hungry change", "He’s very hungry now.", ("他", "太", "饿", "了")),
            ("她太渴了。", "she too thirsty change", "She’s very thirsty now.", ("她", "太", "渴", "了")),
            ("我很累，但是很开心。", "I very tired, but very happy", "I’m tired, but I’m happy.", ("我", "很", "累", "但是", "开心")),
            ("他很忙，但是很高兴。", "he very busy, but very glad", "He’s busy, but he’s glad.", ("他", "很", "忙", "但是", "高兴")),
            ("她有一点难过，但是没事。", "she have a-little sad, but no-matter", "She’s a little sad, but she’s okay.", ("她", "有一点", "难过", "但是", "没事")),
            ("我不忙，但是有一点累。", "I not busy, but have a-little tired", "I’m not busy, but I’m a little tired.", ("我", "不", "忙", "但是", "有一点", "累")),
            ("谢谢你。", "thank you", "Thank you.", ("谢谢", "你")),
            ("没关系。", "no relation", "No problem.", ("没关系",)),
            ("我没事。", "I no-matter", "I’m okay.", ("我", "没事")),
            ("她没事。", "she no-matter", "She’s okay.", ("她", "没事")),
            ("真的很好。", "really very good", "It’s really good.", ("真的", "很", "好")),
            ("你真的不累吗？", "you really not tired question", "Are you really not tired?", ("你", "真的", "不", "累", "吗")),
            ("他真的很忙。", "he really very busy", "He really is busy.", ("他", "真的", "很", "忙")),
            ("她真的很开心。", "she really very happy", "She really is happy.", ("她", "真的", "很", "开心")),
            ("我今天不忙。", "I today not busy", "I’m not busy today.", ("我", "今天", "不", "忙")),
            ("你今天累吗？", "you today tired question", "Are you tired today?", ("你", "今天", "累", "吗")),
            ("他今天很开心。", "he today very happy", "He’s very happy today.", ("他", "今天", "很", "开心")),
            ("她今天有一点忙。", "she today have a-little busy", "She’s a little busy today.", ("她", "今天", "有一点", "忙")),
            ("我现在不饿。", "I now not hungry", "I’m not hungry now.", ("我", "现在", "不", "饿")),
            ("你现在渴吗？", "you now thirsty question", "Are you thirsty now?", ("你", "现在", "渴", "吗")),
            ("他现在有一点累。", "he now have a-little tired", "He’s a little tired now.", ("他", "现在", "有一点", "累")),
            ("她现在不错。", "she now not-bad", "She’s doing pretty well now.", ("她", "现在", "不错")),
            ("我很好，他呢？", "I very good, he and?", "I’m well. How about him?", ("我", "很", "好", "他", "呢")),
            ("他很开心，她呢？", "he very happy, she and?", "He’s happy. How about her?", ("他", "很", "开心", "她", "呢")),
            ("她还好，你呢？", "she still good, you and?", "She’s okay. How about you?", ("她", "还好", "你", "呢")),
            ("你不错，我也不错。", "you not-bad, I also not-bad", "You’re doing well, and so am I.", ("你", "不错", "我", "也")),
            ("我很高兴认识你。", "I very glad meet you", "I’m very glad to meet you.", ("我", "很", "高兴", "认识", "你")),
            ("她也很高兴认识你。", "she also very glad meet you", "She’s also very glad to meet you.", ("她", "也", "很", "高兴", "认识", "你")),
            ("你不开心吗？", "you not happy question", "Aren’t you happy?", ("你", "不", "开心", "吗")),
            ("我不难过。", "I not sad", "I’m not sad.", ("我", "不", "难过")),
        ]
    )
    return rows


def _lesson_three_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    drinks = [("水", "water"), ("茶", "tea"), ("咖啡", "coffee")]
    foods = [("米饭", "rice"), ("面条", "noodles"), ("饺子", "dumplings")]
    for subject, english_subject in (("我", "I"), ("你", "you"), ("他", "he"), ("她", "she")):
        for item, english_item in drinks:
            if len(rows) >= 12:
                break
            rows.append((f"{subject}想喝{item}。", f"{english_subject} want drink {english_item}", f"{english_subject.capitalize()} would like {english_item}.", (subject, "想", "喝", item)))
    for subject, english_subject in (("我", "I"), ("你", "you"), ("他", "he"), ("她", "she")):
        for item, english_item in foods:
            if len(rows) >= 24:
                break
            rows.append((f"{subject}想吃{item}。", f"{english_subject} want eat {english_item}", f"{english_subject.capitalize()} would like {english_item}.", (subject, "想", "吃", item)))
    rows.extend(
        [
            ("我要水。", "I want water", "I’d like some water.", ("我", "要", "水")),
            ("你要茶吗？", "you want tea question", "Would you like some tea?", ("你", "要", "茶", "吗")),
            ("他要咖啡。", "he want coffee", "He wants coffee.", ("他", "要", "咖啡")),
            ("她要饺子。", "she want dumplings", "She wants dumplings.", ("她", "要", "饺子")),
            ("我喜欢茶。", "I like tea", "I like tea.", ("我", "喜欢", "茶")),
            ("你喜欢咖啡吗？", "you like coffee question", "Do you like coffee?", ("你", "喜欢", "咖啡", "吗")),
            ("他喜欢米饭。", "he like rice", "He likes rice.", ("他", "喜欢", "米饭")),
            ("她喜欢面条。", "she like noodles", "She likes noodles.", ("她", "喜欢", "面条")),
            ("我不喜欢咖啡。", "I not-like coffee", "I don’t like coffee.", ("我", "不喜欢", "咖啡")),
            ("你不喜欢饺子吗？", "you not-like dumplings question", "Don’t you like dumplings?", ("你", "不喜欢", "饺子", "吗")),
            ("他不喜欢茶。", "he not-like tea", "He doesn’t like tea.", ("他", "不喜欢", "茶")),
            ("她不喜欢米饭。", "she not-like rice", "She doesn’t like rice.", ("她", "不喜欢", "米饭")),
            ("我喜欢这个。", "I like this-one", "I like this one.", ("我", "喜欢", "这个")),
            ("你喜欢那个吗？", "you like that-one question", "Do you like that one?", ("你", "喜欢", "那个", "吗")),
            ("他要这个。", "he want this-one", "He wants this one.", ("他", "要", "这个")),
            ("她要那个。", "she want that-one", "She wants that one.", ("她", "要", "那个")),
            ("这是我的书。", "this be my book", "This is my book.", ("这", "是", "我", "的", "书")),
            ("那是她的书。", "that be her book", "That is her book.", ("那", "是", "她", "的", "书")),
            ("我想看电影。", "I want watch movie", "I’d like to watch a film.", ("我", "想", "看", "电影")),
            ("你想看这个吗？", "you want look this-one question", "Would you like to look at this one?", ("你", "想", "看", "这个", "吗")),
            ("他想买书。", "he want buy book", "He wants to buy a book.", ("他", "想", "买", "书")),
            ("她想买那个。", "she want buy that-one", "She wants to buy that one.", ("她", "想", "买", "那个")),
            ("你要茶还是咖啡？", "you want tea or coffee", "Would you like tea or coffee?", ("你", "要", "茶", "还是", "咖啡")),
            ("他要米饭还是面条？", "he want rice or noodles", "Would he like rice or noodles?", ("他", "要", "米饭", "还是", "面条")),
            ("她喜欢这个还是那个？", "she like this-one or that-one", "Does she like this one or that one?", ("她", "喜欢", "这个", "还是", "那个")),
            ("你想吃米饭还是饺子？", "you want eat rice or dumplings", "Would you like rice or dumplings?", ("你", "想", "吃", "米饭", "还是", "饺子")),
            ("我可以喝茶吗？", "I may drink tea question", "May I have some tea?", ("我", "可以", "喝", "茶", "吗")),
            ("你可以吃饺子。", "you may eat dumplings", "You can have dumplings.", ("你", "可以", "吃", "饺子")),
            ("他不可以喝咖啡。", "he may-not drink coffee", "He cannot drink coffee.", ("他", "不可以", "喝", "咖啡")),
            ("她不可以买这个。", "she may-not buy this-one", "She cannot buy this one.", ("她", "不可以", "买", "这个")),
            ("我想一起看电影。", "I want together watch movie", "I’d like us to watch a film together.", ("我", "想", "一起", "看", "电影")),
            ("他想一起吃饺子。", "he want together eat dumplings", "He’d like us to eat dumplings together.", ("他", "想", "一起", "吃", "饺子")),
            ("你可以一起喝茶吗？", "you may together drink tea question", "Can you drink tea with us?", ("你", "可以", "一起", "喝", "茶", "吗")),
            ("她想一起看电影。", "she want together watch movie", "She’d like us to watch a film together.", ("她", "想", "一起", "看", "电影")),
            ("这个是茶，那个是咖啡。", "this-one be tea, that-one be coffee", "This one is tea, and that one is coffee.", ("这个", "是", "茶", "那个", "咖啡")),
            ("我喜欢这本书。", "I like this classifier book", "I like this book.", ("我", "喜欢", "这", "本", "书")),
        ]
    )
    return rows


def _take_sixty(rows: list[tuple[str, str, str, tuple[str, ...]]], lesson: int) -> list[tuple[str, str, str, tuple[str, ...]]]:
    seen: set[str] = set()
    unique: list[tuple[str, str, str, tuple[str, ...]]] = []
    for row in rows:
        normalized = re.sub(r"[，。？！、；：\s]", "", row[0])
        if normalized not in seen:
            seen.add(normalized)
            unique.append(row)
        if len(unique) == 60:
            return unique
    raise RuntimeError(f"Lesson {lesson} builder produced only {len(unique)} unique rows.")


def _lesson_four_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    drink_units = [("水", "water", "杯", "cup"), ("茶", "tea", "杯", "cup"), ("咖啡", "coffee", "杯", "cup"), ("牛奶", "milk", "杯", "cup")]
    food_units = [("米饭", "rice", "碗", "bowl"), ("面条", "noodles", "碗", "bowl"), ("饺子", "dumplings", "份", "portion"), ("包子", "steamed buns", "份", "portion"), ("鸡蛋", "eggs", "个", "piece")]
    for item, english_item, unit, english_unit in drink_units:
        rows.append((f"请给我一{unit}{item}。", f"please give me one {english_unit} {english_item}", f"Please give me a {english_unit} of {english_item}.", ("请", "给", "我", "一", unit, item)))
        rows.append((f"我想喝一{unit}{item}。", f"I want drink one {english_unit} {english_item}", f"I’d like to drink a {english_unit} of {english_item}.", ("我", "想", "喝", "一", unit, item)))
        rows.append((f"这{unit}{item}很好喝。", f"this {english_unit} {english_item} very nice-to-drink", f"This {english_item} tastes good.", ("这", unit, item, "很", "好喝")))
        rows.append((f"那{unit}{item}有一点甜。", f"that {english_unit} {english_item} has a little sweet", f"That {english_item} is a little sweet.", ("那", unit, item, "有一点", "甜")))
    for item, english_item, unit, english_unit in food_units:
        rows.append((f"请给我一{unit}{item}。", f"please give me one {english_unit} {english_item}", f"Please give me one {english_unit} of {english_item}.", ("请", "给", "我", "一", unit, item)))
        rows.append((f"我想吃一{unit}{item}。", f"I want eat one {english_unit} {english_item}", f"I’d like to eat one {english_unit} of {english_item}.", ("我", "想", "吃", "一", unit, item)))
        rows.append((f"这{unit}{item}很好吃。", f"this {english_unit} {english_item} very tasty", f"This {english_item} is tasty.", ("这", unit, item, "很", "好吃")))
        rows.append((f"那{unit}{item}不冷。", f"that {english_unit} {english_item} not cold", f"That {english_item} is not cold.", ("那", unit, item, "不", "冷")))
    service_rows = [
        ("服务员，请给我菜单。", "server, please give me menu", "Server, please give me the menu.", ("服务员", "请", "给", "我", "菜单")),
        ("请问，菜单可以吗？", "please ask, menu can question", "Excuse me, may I have the menu?", ("请问", "菜单", "可以", "吗")),
        ("这个菜单很好。", "this menu very good", "This menu is good.", ("这个", "菜单", "很", "好")),
        ("那个菜单不错。", "that menu not-bad", "That menu is pretty good.", ("那个", "菜单", "不错")),
        ("我还要一杯水。", "I also want one cup water", "I’d also like a glass of water.", ("我", "还", "要", "一", "杯", "水")),
        ("你还要一杯茶吗？", "you also want one cup tea question", "Would you also like a cup of tea?", ("你", "还", "要", "一", "杯", "茶", "吗")),
        ("他还想吃一个包子。", "he also wants eat one bun", "He also wants to eat a bun.", ("他", "还", "想", "吃", "一", "个", "包子")),
        ("她还想喝一杯牛奶。", "she also wants drink one cup milk", "She also wants to drink a glass of milk.", ("她", "还", "想", "喝", "一", "杯", "牛奶")),
        ("这个店很好。", "this shop very good", "This shop is good.", ("这个", "店", "很", "好")),
        ("那个店不太好。", "that shop not too good", "That shop is not very good.", ("那个", "店", "不", "太", "好")),
        ("我想坐。", "I want sit", "I’d like to sit.", ("我", "想", "坐")),
        ("你可以坐。", "you may sit", "You can sit.", ("你", "可以", "坐")),
        ("这一点不热。", "this little not hot", "This is not hot.", ("这", "一点", "不", "热")),
        ("那一点太甜了。", "that little too sweet change", "That bit is too sweet now.", ("那", "一点", "太", "甜", "了")),
        ("多少钱？", "how much money", "How much is it?", ("多少", "钱")),
        ("这杯咖啡多少钱？", "this cup coffee how much money", "How much is this cup of coffee?", ("这", "杯", "咖啡", "多少", "钱")),
        ("那碗面条多少钱？", "that bowl noodles how much money", "How much is that bowl of noodles?", ("那", "碗", "面条", "多少", "钱")),
        ("这份饺子多少钱？", "this portion dumplings how much money", "How much is this portion of dumplings?", ("这", "份", "饺子", "多少", "钱")),
        ("请来一杯热茶。", "please bring one cup hot tea", "Please bring a cup of hot tea.", ("请", "来", "一", "杯", "热", "茶")),
        ("请来一杯冷水。", "please bring one cup cold water", "Please bring a glass of cold water.", ("请", "来", "一", "杯", "冷", "水")),
        ("请来一碗热米饭。", "please bring one bowl hot rice", "Please bring a bowl of hot rice.", ("请", "来", "一", "碗", "热", "米饭")),
        ("服务员，这个很好吃。", "server, this-one very tasty", "Server, this is very tasty.", ("服务员", "这个", "很", "好吃")),
        ("服务员，那个很好喝。", "server, that-one very nice-to-drink", "Server, that tastes good.", ("服务员", "那个", "很", "好喝")),
        ("谢谢服务员。", "thank server", "Thank you to the server.", ("谢谢", "服务员")),
        ("我不想喝冷牛奶。", "I not want drink cold milk", "I don’t want to drink cold milk.", ("我", "不", "想", "喝", "冷", "牛奶")),
    ]
    rows.extend(service_rows)
    return _take_sixty(rows, 4)


def _lesson_five_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    places = [
        ("家", "home"), ("学校", "school"), ("公司", "the company"), ("商店", "the shop"),
        ("饭店", "the restaurant"), ("咖啡店", "the coffee shop"), ("公园", "the park"),
        ("图书馆", "the library"), ("车站", "the station"), ("门口", "the entrance"),
    ]
    subjects = [("我", "I"), ("你", "you"), ("他", "he"), ("她", "she")]
    for index, (place, english_place) in enumerate(places):
        subject, english_subject = subjects[index % len(subjects)]
        rows.append((f"{subject}想去{place}。", f"{english_subject} want go {english_place}", f"{english_subject.capitalize()} wants to go to {english_place}.", (subject, "想", "去", place)))
        rows.append((f"{subject}在{place}。", f"{english_subject} at {english_place}", f"{english_subject.capitalize()} is at {english_place}.", (subject, "在", place)))
        rows.append((f"{place}很近。", f"{english_place} very near", f"{english_place.capitalize()} is nearby.", (place, "很", "近")))
        rows.append((f"{place}不远。", f"{english_place} not far", f"{english_place.capitalize()} is not far.", (place, "不", "远")))
    rows.extend(
        [
            ("我在这儿等你。", "I at here wait you", "I’ll wait for you here.", ("我", "在", "这儿", "等", "你")),
            ("你在那儿等我吗？", "you at there wait me question", "Will you wait for me there?", ("你", "在", "那儿", "等", "我", "吗")),
            ("他在门口等她。", "he at entrance wait her", "He is waiting for her at the entrance.", ("他", "在", "门口", "等", "她")),
            ("她在外面等朋友。", "she at outside wait friend", "She is waiting for a friend outside.", ("她", "在", "外面", "等", "朋友")),
            ("我想回家。", "I want return home", "I want to go home.", ("我", "想", "回", "家")),
            ("你现在回公司吗？", "you now return company question", "Are you going back to the company now?", ("你", "现在", "回", "公司", "吗")),
            ("他想回学校。", "he wants return school", "He wants to go back to school.", ("他", "想", "回", "学校")),
            ("她不想回饭店。", "she not want return restaurant", "She doesn’t want to go back to the restaurant.", ("她", "不", "想", "回", "饭店")),
            ("请问，路在哪儿？", "please ask, road at where", "Excuse me, where is the way?", ("请问", "路", "在", "哪儿")),
            ("路在这儿。", "road at here", "The way is here.", ("路", "在", "这儿")),
            ("门口在那儿。", "entrance at there", "The entrance is over there.", ("门口", "在", "那儿")),
            ("学校在里面。", "school at inside", "The school is inside.", ("学校", "在", "里面")),
            ("朋友在外面。", "friend at outside", "The friend is outside.", ("朋友", "在", "外面")),
            ("我找学校。", "I look-for school", "I’m looking for the school.", ("我", "找", "学校")),
            ("你找咖啡店吗？", "you look-for coffee shop question", "Are you looking for the coffee shop?", ("你", "找", "咖啡店", "吗")),
            ("他找图书馆。", "he look-for library", "He is looking for the library.", ("他", "找", "图书馆")),
            ("她找车站。", "she look-for station", "She is looking for the station.", ("她", "找", "车站")),
            ("我走到公园。", "I walk arrive park", "I walk to the park.", ("我", "走", "到", "公园")),
            ("你走到商店吗？", "you walk arrive shop question", "Are you walking to the shop?", ("你", "走", "到", "商店", "吗")),
            ("他走到饭店。", "he walk arrive restaurant", "He walks to the restaurant.", ("他", "走", "到", "饭店")),
            ("她走到公司。", "she walk arrive company", "She walks to the company.", ("她", "走", "到", "公司")),
            ("这儿很近。", "here very near", "It’s very close here.", ("这儿", "很", "近")),
            ("那儿有一点远。", "there have a-little far", "It’s a little far there.", ("那儿", "有一点", "远")),
        ]
    )
    return _take_sixty(rows, 5)


def _lesson_six_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    times = [("早上", "in the morning"), ("上午", "in the morning"), ("中午", "at noon"), ("下午", "in the afternoon"), ("晚上", "in the evening")]
    actions = [("去学校", "go to school", ("去", "学校")), ("去公司", "go to the company", ("去", "公司")), ("回家", "go home", ("回", "家")), ("见面", "meet", ("见面",))]
    for time_word, english_time in times:
        for action_text, english_action, refs in actions:
            rows.append((f"我{time_word}{action_text}。", f"I {time_word} {english_action}", f"I {english_action} {english_time}.", ("我", time_word, *refs)))
            rows.append((f"你{time_word}{action_text}吗？", f"you {time_word} {english_action} question", f"Do you {english_action} {english_time}?", ("你", time_word, *refs, "吗")))
    rows.extend(
        [
            ("我明天有空。", "I tomorrow have free-time", "I’m free tomorrow.", ("我", "明天", "有空")),
            ("你明天有空吗？", "you tomorrow have free-time question", "Are you free tomorrow?", ("你", "明天", "有空", "吗")),
            ("他昨天没空。", "he yesterday not-free", "He wasn’t free yesterday.", ("他", "昨天", "没空")),
            ("她下午有空。", "she afternoon have free-time", "She is free in the afternoon.", ("她", "下午", "有空")),
            ("我现在没空。", "I now not-free", "I’m not free now.", ("我", "现在", "没空")),
            ("你几点有空？", "you what-time have free-time", "What time are you free?", ("你", "几点", "有空")),
            ("一会儿见面。", "in-a-moment meet", "We’ll meet in a moment.", ("一会儿", "见面")),
            ("李明和王丽下午见面。", "Li Ming and Wang Li afternoon meet", "Li Ming and Wang Li meet in the afternoon.", ("人", "和", "下午", "见面")),
            ("我先喝水，然后去学校。", "I first drink water, then go school", "I’ll drink water first, then go to school.", ("我", "先", "喝", "水", "然后", "去", "学校")),
            ("你先吃米饭，然后回家。", "you first eat rice, then return home", "You eat rice first, then go home.", ("你", "先", "吃", "米饭", "然后", "回", "家")),
            ("他马上开始吃米饭。", "he right-away start eat rice", "He starts eating rice right away.", ("他", "马上", "开始", "吃", "米饭")),
            ("她马上结束看书。", "she right-away finish read book", "She finishes reading right away.", ("她", "马上", "结束", "看", "书")),
            ("开始以后，我不喝咖啡。", "start after, I not drink coffee", "After it starts, I don’t drink coffee.", ("开始", "以后", "我", "不", "喝", "咖啡")),
            ("结束以后，他想吃面条。", "finish after, he wants eat noodles", "After it finishes, he wants to eat noodles.", ("结束", "以后", "他", "想", "吃", "面条")),
            ("以前我不忙。", "before I not busy", "Before, I wasn’t busy.", ("以前", "我", "不", "忙")),
            ("以后她有一点忙。", "later she has a-little busy", "Later, she is a little busy.", ("以后", "她", "有一点", "忙")),
            ("我早到了。", "I early arrived change", "I arrived early.", ("我", "早", "到", "了")),
            ("你晚到了吗？", "you late arrived question", "Did you arrive late?", ("你", "晚", "到", "吗")),
            ("一会儿很好。", "a moment very good", "A moment works well.", ("一会儿", "很", "好")),
            ("一小时不太晚。", "one hour not too late", "One hour is not too late.", ("一", "小时", "不", "太", "晚")),
        ]
    )
    return _take_sixty(rows, 6)


def _lesson_seven_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    family = [("妈妈", "mother"), ("爸爸", "father"), ("哥哥", "older brother"), ("姐姐", "older sister"), ("弟弟", "younger brother"), ("妹妹", "younger sister"), ("儿子", "son"), ("女儿", "daughter")]
    qualities = [("可爱", "cute"), ("漂亮", "pretty"), ("聪明", "smart"), ("年轻", "young")]
    for member, english_member in family:
        rows.append((f"这是我的{member}。", f"this be my {english_member}", f"This is my {english_member}.", ("这", "是", "我", "的", member)))
        rows.append((f"那是她的{member}吗？", f"that be her {english_member} question", f"Is that her {english_member}?", ("那", "是", "她", "的", member, "吗")))
        quality, english_quality = qualities[len(rows) % len(qualities)]
        rows.append((f"我的{member}很{quality}。", f"my {english_member} very {english_quality}", f"My {english_member} is very {english_quality}.", ("我", "的", member, "很", quality)))
        rows.append((f"她的{member}住在这儿。", f"her {english_member} live at here", f"Her {english_member} lives here.", ("她", "的", member, "住", "在", "这儿")))
    rows.extend(
        [
            ("这是我的家人。", "this be my family members", "These are my family members.", ("这", "是", "我", "的", "家人")),
            ("你的家人在哪儿？", "your family members at where", "Where is your family?", ("你", "的", "家人", "在", "哪儿")),
            ("大家也很好。", "everyone also very good", "Everyone is also well.", ("大家", "也", "很", "好")),
            ("谁是你的同事？", "who be your colleague", "Who is your colleague?", ("谁", "是", "你", "的", "同事")),
            ("谁是他的同学？", "who be his classmate", "Who is his classmate?", ("谁", "是", "他", "的", "同学")),
            ("小王是我的同事。", "Xiao Wang be my colleague", "Xiao Wang is my colleague.", ("人", "是", "我", "的", "同事")),
            ("小林是她的同学。", "Xiao Lin be her classmate", "Xiao Lin is her classmate.", ("人", "是", "她", "的", "同学")),
            ("我的女朋友在公司。", "my girlfriend at company", "My girlfriend is at the company.", ("我", "的", "女朋友", "在", "公司")),
            ("她的男朋友在学校。", "her boyfriend at school", "Her boyfriend is at school.", ("她", "的", "男朋友", "在", "学校")),
            ("他的妻子想喝茶。", "his wife wants drink tea", "His wife wants to drink tea.", ("他", "的", "妻子", "想", "喝", "茶")),
            ("她的丈夫想吃米饭。", "her husband wants eat rice", "Her husband wants to eat rice.", ("她", "的", "丈夫", "想", "吃", "米饭")),
            ("妈妈和爸爸在家。", "mother and father at home", "Mum and Dad are at home.", ("妈妈", "和", "爸爸", "在", "家")),
            ("哥哥和姐姐去公园。", "older brother and older sister go park", "Older brother and older sister go to the park.", ("哥哥", "和", "姐姐", "去", "公园")),
            ("弟弟和妹妹在学校。", "younger brother and younger sister at school", "Younger brother and younger sister are at school.", ("弟弟", "和", "妹妹", "在", "学校")),
            ("我和同事去饭店。", "I and colleague go restaurant", "My colleague and I go to the restaurant.", ("我", "和", "同事", "去", "饭店")),
            ("你和同学去图书馆吗？", "you and classmate go library question", "Are you and your classmate going to the library?", ("你", "和", "同学", "去", "图书馆", "吗")),
            ("这个照片很好。", "this photo very good", "This photo is good.", ("这个", "照片", "很", "好")),
            ("那个照片很漂亮。", "that photo very pretty", "That photo is pretty.", ("那个", "照片", "很", "漂亮")),
            ("孩子在照片里面。", "child at photo inside", "The child is in the photo.", ("孩子", "在", "照片", "里面")),
            ("大家认识王丽吗？", "everyone know Wang Li question", "Does everyone know Wang Li?", ("大家", "认识", "人", "吗")),
            ("王丽认识我的家人。", "Wang Li knows my family", "Wang Li knows my family.", ("人", "认识", "我", "的", "家人")),
            ("我的家人不住在公司。", "my family not live at company", "My family does not live at the company.", ("我", "的", "家人", "不", "住", "在", "公司")),
            ("他的朋友很年轻。", "his friend very young", "His friend is very young.", ("他", "的", "朋友", "很", "年轻")),
            ("她的朋友很聪明。", "her friend very smart", "Her friend is very smart.", ("她", "的", "朋友", "很", "聪明")),
            ("你的孩子很可爱。", "your child very cute", "Your child is very cute.", ("你", "的", "孩子", "很", "可爱")),
            ("谁住在这儿？", "who lives at here", "Who lives here?", ("谁", "住", "在", "这儿")),
            ("爸爸住在那儿。", "father lives at there", "Dad lives there.", ("爸爸", "住", "在", "那儿")),
            ("妈妈现在很忙。", "mother now very busy", "Mum is very busy now.", ("妈妈", "现在", "很", "忙")),
        ]
    )
    return _take_sixty(rows, 7)


def _lesson_eight_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    skills = [("说中文", "speak Chinese", ("说", "中文")), ("说英文", "speak English", ("说", "英文")), ("写中文", "write Chinese", ("写", "中文")), ("读英文", "read English", ("读", "英文")), ("听中文", "listen to Chinese", ("听", "中文"))]
    subjects = [("我", "I"), ("你", "you"), ("他", "he"), ("她", "she")]
    for skill_text, english_skill, refs in skills:
        for subject, english_subject in subjects:
            rows.append((f"{subject}会{skill_text}。", f"{english_subject} can {english_skill}", f"{english_subject.capitalize()} can {english_skill}.", (subject, "会", *refs)))
            rows.append((f"{subject}能{skill_text}吗？", f"{english_subject} able {english_skill} question", f"Can {english_subject} {english_skill}?", (subject, "能", *refs, "吗")))
            if len(rows) >= 40:
                break
        if len(rows) >= 40:
            break
    rows.extend(
        [
            ("请你帮忙。", "please you help-out", "Please help.", ("请你", "帮忙")),
            ("你可以帮助我吗？", "you can help me question", "Can you help me?", ("你", "可以", "帮助", "我", "吗")),
            ("他能帮助她一下。", "he can help her a-moment", "He can help her for a moment.", ("他", "能", "帮助", "她", "一下")),
            ("她会用手机。", "she can use mobile phone", "She can use a mobile phone.", ("她", "会", "用", "手机")),
            ("我不会用电脑。", "I not can use computer", "I can’t use a computer.", ("我", "不", "会", "用", "电脑")),
            ("你能用这个电脑吗？", "you able use this computer question", "Can you use this computer?", ("你", "能", "用", "这个", "电脑", "吗")),
            ("这个问题很清楚。", "this problem very clear", "This question is clear.", ("这个", "问题", "很", "清楚")),
            ("那个问题不清楚。", "that problem not clear", "That question is not clear.", ("那个", "问题", "不", "清楚")),
            ("我明白这个问题。", "I understand this question", "I understand this question.", ("我", "明白", "这个", "问题")),
            ("你不懂那个问题吗？", "you not-understand that question question", "Don’t you understand that question?", ("你", "不懂", "那个", "问题", "吗")),
            ("他懂中文。", "he understands Chinese", "He understands Chinese.", ("他", "懂", "中文")),
            ("她不懂英文。", "she not-understand English", "She doesn’t understand English.", ("她", "不懂", "英文")),
            ("请你慢一点说。", "please you slow a-little speak", "Please speak a little slowly.", ("请你", "慢", "一点", "说")),
            ("请你快一点读。", "please you fast a-little read", "Please read a little faster.", ("请你", "快", "一点", "读")),
            ("请你再说一下。", "please you say-again a-moment", "Please say it again.", ("请你", "再说", "一下")),
            ("我想练习中文。", "I want practice Chinese", "I want to practice Chinese.", ("我", "想", "练习", "中文")),
            ("你想练习英文吗？", "you want practice English question", "Do you want to practice English?", ("你", "想", "练习", "英文", "吗")),
            ("他练习写中文。", "he practices write Chinese", "He practices writing Chinese.", ("他", "练习", "写", "中文")),
            ("她练习听英文。", "she practices listen English", "She practices listening to English.", ("她", "练习", "听", "英文")),
            ("告诉我问题。", "tell me question", "Tell me the question.", ("告诉", "我", "问题")),
            ("请你告诉我。", "please you tell me", "Please tell me.", ("请你", "告诉", "我")),
        ]
    )
    return _take_sixty(rows, 8)


def _lesson_nine_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("我今天有一点累。", "I today a-little tired", "I’m a little tired today.", ("我", "今天", "有一点", "累")),
        ("我需要休息一下。", "I need rest a-moment", "I need to rest for a bit.", ("我", "需要", "休息", "一下")),
        ("你也需要休息吗？", "you also need rest question", "Do you also need to rest?", ("你", "也", "需要", "休息", "吗")),
        ("我不需要睡觉。", "I not need sleep", "I don’t need to sleep.", ("我", "不", "需要", "睡觉")),
        ("他早上需要工作。", "he morning need work", "He needs to work in the morning.", ("他", "早上", "需要", "工作")),
        ("她晚上需要学习。", "she evening need study", "She needs to study in the evening.", ("她", "晚上", "需要", "学习")),
        ("你今天需要去公司吗？", "you today need go company question", "Do you need to go to the company today?", ("你", "今天", "需要", "去", "公司", "吗")),
        ("我今天不需要去学校。", "I today not need go school", "I don’t need to go to school today.", ("我", "今天", "不", "需要", "去", "学校")),
        ("妈妈需要喝水。", "mum need drink water", "Mum needs to drink some water.", ("妈妈", "需要", "喝", "水")),
        ("爸爸需要一点咖啡。", "dad need a-little coffee", "Dad needs a little coffee.", ("爸爸", "需要", "一点", "咖啡")),
        ("孩子需要睡觉。", "child need sleep", "The child needs to sleep.", ("孩子", "需要", "睡觉")),
        ("老师需要休息吗？", "teacher need rest question", "Does the teacher need to rest?", ("老师", "需要", "休息", "吗")),
        ("学生不需要药。", "student not need medicine", "The student doesn’t need medicine.", ("学生", "不", "需要", "药")),
        ("他头疼，需要药。", "he head hurts, need medicine", "His head hurts, so he needs medicine.", ("他", "头", "疼", "需要", "药")),
        ("她身体不舒服，需要医生。", "she body uncomfortable, need doctor", "She feels unwell and needs a doctor.", ("她", "身体", "不舒服", "需要", "医生")),
        ("你身体舒服一点吗？", "you body comfortable a-little question", "Do you feel a bit better?", ("你", "身体", "舒服", "一点", "吗")),
        ("我现在更舒服了。", "I now more comfortable change", "I feel better now.", ("我", "现在", "更", "舒服", "了")),
        ("这儿太吵了，我需要安静。", "here too noisy change, I need quiet", "It’s too noisy here; I need quiet.", ("这儿", "太", "吵", "了", "我", "需要", "安静")),
        ("那儿很安静，可以休息。", "there very quiet, can rest", "It’s quiet there, so we can rest.", ("那儿", "很", "安静", "可以", "休息")),
        ("我心情不好，想休息一下。", "my mood not good, want rest a-moment", "I’m in a bad mood and want to rest for a bit.", ("我", "心情", "不", "好", "想", "休息", "一下")),
        ("她有压力，所以不想工作。", "she has pressure, so not want work", "She is stressed, so she doesn’t want to work.", ("她", "有", "压力", "所以", "不", "想", "工作")),
        ("他担心妈妈。", "he worry mum", "He is worried about Mum.", ("他", "担心", "妈妈")),
        ("你不要担心，我没事。", "you do-not worry, I am okay", "Don’t worry; I’m okay.", ("你", "不", "要", "担心", "我", "没事")),
        ("放心，他不生病。", "relax, he not ill", "Don’t worry, he isn’t sick.", ("放心", "他", "不", "生病")),
        ("我有一点害怕。", "I a-little afraid", "I’m a little scared.", ("我", "有一点", "害怕")),
        ("你也害怕吗？", "you also afraid question", "Are you scared too?", ("你", "也", "害怕", "吗")),
        ("因为我头疼，所以想回家。", "because I head hurts, so want return home", "Because my head hurts, I want to go home.", ("因为", "我", "头", "疼", "所以", "想", "回", "家")),
        ("因为他累，所以需要睡觉。", "because he tired, so need sleep", "Because he is tired, he needs to sleep.", ("因为", "他", "累", "所以", "需要", "睡觉")),
        ("你最好喝一点水。", "you had-better drink a-little water", "You’d better drink some water.", ("你", "最好", "喝", "一点", "水")),
        ("我最好不要喝咖啡。", "I had-better not drink coffee", "I’d better not drink coffee.", ("我", "最好", "不", "要", "喝", "咖啡")),
        ("医生说你需要休息。", "doctor says you need rest", "The doctor says you need to rest.", ("医生", "说", "你", "需要", "休息")),
        ("请你告诉妈妈。", "please you tell mum", "Please tell Mum.", ("请你", "告诉", "妈妈")),
        ("我想听一下医生。", "I want listen a-moment doctor", "I want to listen to the doctor for a moment.", ("我", "想", "听", "一下", "医生")),
        ("她可以照顾孩子。", "she can look-after child", "She can look after the child.", ("她", "可以", "照顾", "孩子")),
        ("今天我照顾爸爸。", "today I look-after dad", "Today I’m looking after Dad.", ("今天", "我", "照顾", "爸爸")),
    ]
    rows.extend(
        [
            ("我头疼。", "my head hurts", "My head hurts.", ("我", "头", "疼")),
            ("你身体不舒服吗？", "your body not comfortable question", "Are you feeling unwell?", ("你", "身体", "不舒服", "吗")),
            ("他身体很舒服。", "his body very comfortable", "He feels comfortable.", ("他", "身体", "很", "舒服")),
            ("她今天不舒服。", "she today unwell", "She feels unwell today.", ("她", "今天", "不舒服")),
            ("我有一点生病。", "I have a-little illness", "I’m a little sick.", ("我", "有一点", "生病")),
            ("他需要医生。", "he needs doctor", "He needs a doctor.", ("他", "需要", "医生")),
            ("医生在公司吗？", "doctor at company question", "Is the doctor at the company?", ("医生", "在", "公司", "吗")),
            ("药在这儿。", "medicine at here", "The medicine is here.", ("药", "在", "这儿")),
            ("我的心情很好。", "my mood very good", "I’m in a good mood.", ("我", "的", "心情", "很", "好")),
            ("她的心情不好。", "her mood not good", "She is in a bad mood.", ("她", "的", "心情", "不", "好")),
            ("工作压力很不好。", "work pressure very not good", "Work pressure feels bad.", ("工作", "压力", "很", "不", "好")),
            ("学习压力不太好。", "study pressure not too good", "Study pressure is not great.", ("学习", "压力", "不", "太", "好")),
            ("我担心妈妈。", "I worry mother", "I’m worried about Mum.", ("我", "担心", "妈妈")),
            ("你害怕吗？", "you afraid question", "Are you afraid?", ("你", "害怕", "吗")),
            ("放心，我没事。", "relax, I no-matter", "Don’t worry, I’m okay.", ("放心", "我", "没事")),
            ("这儿很安静。", "here very quiet", "It is quiet here.", ("这儿", "很", "安静")),
            ("那儿太吵了。", "there too noisy change", "It’s too noisy there.", ("那儿", "太", "吵", "了")),
            ("因为我累，所以我需要休息。", "because I tired, so I need rest", "Because I’m tired, I need to rest.", ("因为", "我", "累", "所以", "我", "需要", "休息")),
            ("因为她忙，所以她需要睡觉。", "because she busy, so she needs sleep", "Because she is busy, she needs to sleep.", ("因为", "她", "忙", "所以", "她", "需要", "睡觉")),
            ("他更舒服了。", "he more comfortable change", "He feels more comfortable now.", ("他", "更", "舒服", "了")),
            ("你最好休息一下。", "you had-better rest a-moment", "You’d better rest for a bit.", ("你", "最好", "休息", "一下")),
            ("她照顾孩子。", "she looks-after child", "She looks after the child.", ("她", "照顾", "孩子")),
            ("我照顾爸爸。", "I look-after dad", "I look after Dad.", ("我", "照顾", "爸爸")),
            ("他不担心工作。", "he not worry work", "He is not worried about work.", ("他", "不", "担心", "工作")),
            ("医生告诉我休息。", "doctor tells me rest", "The doctor tells me to rest.", ("医生", "告诉", "我", "休息")),
        ]
    )
    return _take_sixty(rows, 9)


def _lesson_ten_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = []
    places = [("餐厅", "restaurant"), ("酒吧", "bar"), ("咖啡馆", "café"), ("电影院", "cinema"), ("公园", "park")]
    times = [("周六", "Saturday"), ("周日", "Sunday"), ("晚上", "in the evening"), ("下午", "in the afternoon")]
    for place, english_place in places:
        rows.append((f"我们去{place}好吗？", f"we go {english_place} okay-question", f"Shall we go to the {english_place}?", ("我们", "去", place, "好吗")))
        rows.append((f"我们在{place}见面吧。", f"we at {english_place} meet suggestion", f"Let’s meet at the {english_place}.", ("我们", "在", place, "见面", "吧")))
        rows.append((f"我想约你去{place}。", f"I want ask you go {english_place}", f"I’d like to invite you to the {english_place}.", ("我", "想", "约", "你", "去", place)))
        rows.append((f"这个地方不错。", f"this place not-bad", f"This place is pretty good.", ("这个", "地方", "不错")))
    for time_word, english_time in times:
        rows.append((f"我们{time_word}见面好吗？", f"we {english_time} meet okay-question", f"Shall we meet {english_time}?", ("我们", time_word, "见面", "好吗")))
        rows.append((f"{time_word}我有空。", f"{english_time} I have free-time", f"I’m free {english_time}.", (time_word, "我", "有空")))
        rows.append((f"{time_word}她没空。", f"{english_time} she not-free", f"She isn’t free {english_time}.", (time_word, "她", "没空")))
        rows.append((f"{time_word}我们一起吃米饭。", f"{english_time} we together eat rice", f"We’ll eat rice together {english_time}.", (time_word, "我们", "一起", "吃", "米饭")))
    rows.extend(
        [
            ("可以啊，没问题。", "can emphatic, no problem", "Sure, no problem.", ("可以啊", "没问题")),
            ("当然可以。", "of course can", "Of course we can.", ("当然", "可以")),
            ("请发地址给我。", "please send address to me", "Please send me the address.", ("请", "发", "地址", "给", "我")),
            ("我发信息给你。", "I send message to you", "I’ll send you a message.", ("我", "发", "信息", "给", "你")),
            ("你给我电话吗？", "you give me phone-call question", "Will you call me?", ("你", "给", "我", "电话", "吗")),
            ("我准备礼物。", "I prepare gift", "I’m preparing a gift.", ("我", "准备", "礼物")),
            ("她准备花。", "she prepares flowers", "She is preparing flowers.", ("她", "准备", "花")),
            ("他不要迟到。", "he not want be-late", "He doesn’t want to be late.", ("他", "不", "要", "迟到")),
            ("我们准时到。", "we on-time arrive", "We arrive on time.", ("我们", "准时", "到")),
            ("我们一起散步吧。", "we together take-walk suggestion", "Let’s take a walk together.", ("我们", "一起", "散步", "吧")),
            ("我们一起聊天好吗？", "we together chat okay-question", "Shall we chat together?", ("我们", "一起", "聊天", "好吗")),
            ("我想和你聊天。", "I want with you chat", "I’d like to chat with you.", ("我", "想", "和", "你", "聊天")),
            ("她想和他散步。", "she wants with him walk", "She wants to take a walk with him.", ("她", "想", "和", "他", "散步")),
            ("约会在咖啡馆。", "date at café", "The date is at the café.", ("约", "会", "在", "咖啡馆")),
            ("这个地方很安静。", "this place very quiet", "This place is quiet.", ("这个", "地方", "很", "安静")),
            ("那个地方有一点吵。", "that place a-little noisy", "That place is a little noisy.", ("那个", "地方", "有一点", "吵")),
            ("我们不去酒吧。", "we not go bar", "We won’t go to the bar.", ("我们", "不", "去", "酒吧")),
            ("我们去电影院看电影。", "we go cinema watch movie", "We go to the cinema to watch a movie.", ("我们", "去", "电影院", "看", "电影")),
            ("周六我们去餐厅。", "Saturday we go restaurant", "On Saturday, we go to the restaurant.", ("周六", "我们", "去", "餐厅")),
            ("周日我们去公园。", "Sunday we go park", "On Sunday, we go to the park.", ("周日", "我们", "去", "公园")),
            ("我发地址给你。", "I send address to you", "I’ll send the address to you.", ("我", "发", "地址", "给", "你")),
            ("你发信息给我吗？", "you send message to me question", "Will you send the message to me?", ("你", "发", "信息", "给", "我", "吗")),
            ("准备好了吗？", "prepare good change question", "Are you ready?", ("准备", "好", "了", "吗")),
            ("我们现在准备。", "we now prepare", "We’re getting ready now.", ("我们", "现在", "准备")),
            ("当然，我准备好了。", "of course, I prepare good change", "Of course, I’m ready.", ("当然", "我", "准备", "好", "了")),
            ("电话给我好吗？", "phone-call give me okay-question", "Could you call me?", ("电话", "给", "我", "好吗")),
            ("礼物在这儿。", "gift at here", "The gift is here.", ("礼物", "在", "这儿")),
            ("花在那儿。", "flowers at there", "The flowers are there.", ("花", "在", "那儿")),
            ("餐厅地址很清楚。", "restaurant address very clear", "The restaurant address is clear.", ("餐厅", "地址", "很", "清楚")),
            ("电影院地方不远。", "cinema place not far", "The cinema location is not far.", ("电影院", "地方", "不", "远")),
        ]
    )
    return _take_sixty(rows, 10)


def _lesson_eleven_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("那是谁啊？", "that be who", "Who is that?", ("那", "是", "谁啊")),
        ("你想和谁见面？", "you want with who meet", "Who do you want to meet?", ("你", "想", "和", "谁", "见面")),
        ("礼物给谁？", "gift give who", "Who is the gift for?", ("礼物", "给", "谁")),
        ("谁今天不舒服？", "who today unwell", "Who feels unwell today?", ("谁", "今天", "不舒服")),
        ("你在哪里工作？", "you at where work", "Where do you work?", ("你", "在", "哪里", "工作")),
        ("我们在哪里见面？", "we at where meet", "Where are we meeting?", ("我们", "在", "哪里", "见面")),
        ("电影院在哪里？", "cinema at where", "Where is the cinema?", ("电影院", "在", "哪里")),
        ("你想去哪里散步？", "you want go where walk", "Where do you want to take a walk?", ("你", "想", "去", "哪里", "散步")),
        ("一开始你想去哪里？", "at-first you want go where", "At first, where do you want to go?", ("一开始", "你", "想", "去", "哪里")),
        ("最后我们去哪里？", "finally we go where", "Where do we go in the end?", ("最后", "我们", "去", "哪里")),
        ("你什么时候有空？", "you when have free-time", "When are you free?", ("你", "什么时候", "有空")),
        ("我们什么时候发信息？", "we when send message", "When should we send the message?", ("我们", "什么时候", "发", "信息")),
        ("你怎么去公司？", "you how go company", "How do you go to the company?", ("你", "怎么", "去", "公司")),
        ("怎么回答这个问题？", "how answer this question", "How do you answer this question?", ("怎么", "回答", "这个", "问题")),
        ("你怎么知道？", "you how know", "How do you know?", ("你", "怎么", "知道")),
        ("我怎么回答这个问题？", "I how answer this question", "How should I answer this question?", ("我", "怎么", "回答", "这个", "问题")),
        ("你为什么担心？", "you why worry", "Why are you worried?", ("你", "为什么", "担心")),
        ("她为什么不想去？", "she why not want go", "Why doesn’t she want to go?", ("她", "为什么", "不", "想", "去")),
        ("为什么这个地方太吵？", "why this place too noisy", "Why is this place too noisy?", ("为什么", "这个", "地方", "太", "吵")),
        ("他为什么需要休息？", "he why need rest", "Why does he need to rest?", ("他", "为什么", "需要", "休息")),
        ("你喜欢哪个餐厅？", "you like which restaurant", "Which restaurant do you like?", ("你", "喜欢", "哪个", "餐厅")),
        ("哪个地方更安静？", "which place more quiet", "Which place is quieter?", ("哪个", "地方", "更", "安静")),
        ("你想看哪个电影？", "you want watch which movie", "Which movie do you want to watch?", ("你", "想", "看", "哪个", "电影")),
        ("哪个办法最好？", "which way best", "Which way is best?", ("哪个", "办法", "最好")),
        ("哪些朋友有空？", "which friends have free-time", "Which friends are free?", ("哪些", "朋友", "有空")),
        ("你准备哪些礼物？", "you prepare which gifts", "Which gifts are you preparing?", ("你", "准备", "哪些", "礼物")),
        ("你担心哪些事情？", "you worry which things", "Which things are you worried about?", ("你", "担心", "哪些", "事情")),
        ("我们有哪些选择？", "we have which choices", "What choices do we have?", ("我们", "有", "哪些", "选择")),
        ("你要多少水？", "you want how-much water", "How much water do you want?", ("你", "要", "多少", "水")),
        ("你准备多少花？", "you prepare how-many flowers", "How many flowers are you preparing?", ("你", "准备", "多少", "花")),
        ("这儿有几个人？", "here have how-many people", "How many people are here?", ("这儿", "有", "几个", "人")),
        ("礼物多少钱？", "gift how-much money", "How much is the gift?", ("礼物", "多少", "钱")),
        ("我们聊天多久？", "we chat how-long", "How long will we chat?", ("我们", "聊天", "多久")),
        ("你学习中文多久了？", "you study Chinese how-long change", "How long have you studied Chinese?", ("你", "学习", "中文", "多久", "了")),
        ("电影多久结束？", "movie how-long finish", "How long until the movie finishes?", ("电影", "多久", "结束")),
        ("他需要休息多久？", "he need rest how-long", "How long does he need to rest?", ("他", "需要", "休息", "多久")),
        ("餐厅多远？", "restaurant how far", "How far is the restaurant?", ("餐厅", "多远")),
        ("学校到家多远？", "school to home how far", "How far is it from school to home?", ("学校", "到", "家", "多远")),
        ("这儿到咖啡馆多远？", "here to café how far", "How far is it from here to the café?", ("这儿", "到", "咖啡馆", "多远")),
        ("那个电影院远不远？", "that cinema far not far", "Is that cinema far?", ("那个", "电影院", "远", "不", "远")),
        ("孩子多大？", "child how big", "How old is the child?", ("孩子", "多大")),
        ("地方多大？", "place how big", "How big is the place?", ("地方", "多大")),
        ("你的公司多大？", "your company how big", "How big is your company?", ("你", "的", "公司", "多大")),
        ("问题清楚不清楚？", "question clear not clear", "Is the question clear?", ("问题", "清楚", "不", "清楚")),
        ("不知道怎么办。", "not know how handle", "I don’t know what to do.", ("不", "知道", "怎么办")),
        ("咖啡馆怎么样？", "café how is it", "How is the café?", ("咖啡馆", "怎么样")),
        ("你的心情怎么样？", "your mood how is it", "How is your mood?", ("你", "的", "心情", "怎么样")),
        ("我们明天散步怎么样？", "we tomorrow walk how is it", "How about we take a walk tomorrow?", ("我们", "明天", "散步", "怎么样")),
        ("这是什么事情？", "this be what matter", "What is this about?", ("这", "是", "什么", "事情")),
        ("答案是什么？", "answer be what", "What is the answer?", ("答案", "是", "什么")),
        ("你有什么办法？", "you have what way", "What idea do you have?", ("你", "有", "什么", "办法")),
        ("你的计划是什么？", "your plan be what", "What is your plan?", ("你", "的", "计划", "是", "什么")),
        ("你决定了吗？", "you decide change question", "Have you decided?", ("你", "决定", "了", "吗")),
        ("我还要想一下。", "I still need think a-moment", "I still need to think about it.", ("我", "还", "要", "想", "一下")),
        ("你记得地址吗？", "you remember address question", "Do you remember the address?", ("你", "记得", "地址", "吗")),
        ("我忘了地址。", "I forgot address", "I forgot the address.", ("我", "忘了", "地址")),
        ("我知道这个原因。", "I know this reason", "I know the reason.", ("我", "知道", "这个", "原因")),
        ("我不知道怎么回答。", "I not know how answer", "I don’t know how to answer.", ("我", "不", "知道", "怎么", "回答")),
        ("请你回答一下。", "please you answer a-moment", "Please answer for a moment.", ("请你", "回答", "一下")),
        ("问题什么时候结束？", "question when finish", "When will the question be finished?", ("问题", "什么时候", "结束")),
    ]
    return _take_sixty(rows, 11)


def _lesson_twelve_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("我每天早上起床。", "I every day morning get-up", "I get up every morning.", ("我", "每天", "早上", "起床")),
        ("你每天几点起床？", "you every day what-time get-up", "What time do you get up every day?", ("你", "每天", "几点", "起床")),
        ("他早上起床以后喝水。", "he morning get-up after drinks water", "After he gets up in the morning, he drinks water.", ("他", "早上", "起床", "以后", "喝", "水")),
        ("她今天起床太早了。", "she today get-up too early change", "She got up too early today.", ("她", "今天", "起床", "太", "早", "了")),
        ("我晚上睡觉。", "I evening sleep", "I sleep at night.", ("我", "晚上", "睡觉")),
        ("你什么时候睡觉？", "you when sleep", "When do you go to sleep?", ("你", "什么时候", "睡觉")),
        ("孩子晚上睡觉很早。", "child evening sleep very early", "The child goes to sleep early at night.", ("孩子", "晚上", "睡觉", "很", "早")),
        ("我睡觉以前刷牙。", "I sleep before brush-teeth", "I brush my teeth before sleeping.", ("我", "睡觉", "以前", "刷牙")),
        ("我每天上班。", "I every day go-to-work", "I go to work every day.", ("我", "每天", "上班")),
        ("他早上去公司上班。", "he morning go company work", "He goes to the company for work in the morning.", ("他", "早上", "去", "公司", "上班")),
        ("她今天不上班。", "she today not go-to-work", "She is not working today.", ("她", "今天", "不", "上班")),
        ("你周末上班吗？", "you weekend work question", "Do you work on weekends?", ("你", "周末", "上班", "吗")),
        ("我下午下班。", "I afternoon get-off-work", "I get off work in the afternoon.", ("我", "下午", "下班")),
        ("他下班以后回家。", "he after work return home", "He goes home after work.", ("他", "下班", "以后", "回家")),
        ("你几点下班？", "you what-time get-off-work", "What time do you get off work?", ("你", "几点", "下班")),
        ("她下班以后散步。", "she after work takes-walk", "She takes a walk after work.", ("她", "下班", "以后", "散步")),
        ("我晚上做饭。", "I evening cook", "I cook in the evening.", ("我", "晚上", "做饭")),
        ("你会做饭吗？", "you can cook question", "Can you cook?", ("你", "会", "做饭", "吗")),
        ("我做饭给家人吃。", "I cook for family eat", "I cook for my family.", ("我", "做饭", "给", "家人", "吃")),
        ("他周末喜欢做饭。", "he weekend likes cook", "He likes cooking on weekends.", ("他", "周末", "喜欢", "做饭")),
        ("她会做菜。", "she can cook dishes", "She can cook.", ("她", "会", "做菜")),
        ("她常常做菜给孩子吃。", "she often cooks dishes for child eat", "She often cooks for the child.", ("她", "常常", "做菜", "给", "孩子", "吃")),
        ("我不太会做菜。", "I not too can cook dishes", "I’m not very good at cooking.", ("我", "不", "太", "会", "做菜")),
        ("做菜以前洗手。", "cook before wash-hands", "Wash your hands before cooking.", ("做菜", "以前", "洗手")),
        ("我早上吃早饭。", "I morning eat breakfast", "I eat breakfast in the morning.", ("我", "早上", "吃", "早饭")),
        ("早饭很好吃。", "breakfast very tasty", "Breakfast tastes good.", ("早饭", "很", "好吃")),
        ("你早饭想吃什么？", "you breakfast want eat what", "What do you want for breakfast?", ("你", "早饭", "想", "吃", "什么")),
        ("我早上准备早饭。", "I morning prepare breakfast", "I prepare breakfast in the morning.", ("我", "早上", "准备", "早饭")),
        ("中午吃午饭。", "noon eat lunch", "Eat lunch at noon.", ("中午", "吃", "午饭")),
        ("我们在哪里吃午饭？", "we at where eat lunch", "Where are we eating lunch?", ("我们", "在", "哪里", "吃", "午饭")),
        ("午饭以后我想休息。", "lunch after I want rest", "After lunch, I want to rest.", ("午饭", "以后", "我", "想", "休息")),
        ("他今天午饭吃面条。", "he today lunch eats noodles", "He is having noodles for lunch today.", ("他", "今天", "午饭", "吃", "面条")),
        ("晚上吃晚饭。", "evening eat dinner", "Eat dinner in the evening.", ("晚上", "吃", "晚饭")),
        ("你想和谁吃晚饭？", "you want with who eat dinner", "Who do you want to have dinner with?", ("你", "想", "和", "谁", "吃", "晚饭")),
        ("晚饭以后我们聊天。", "dinner after we chat", "After dinner, we chat.", ("晚饭", "以后", "我们", "聊天")),
        ("她准备晚饭给家人吃。", "she prepares dinner for family eat", "She prepares dinner for the family.", ("她", "准备", "晚饭", "给", "家人", "吃")),
        ("我每天洗澡。", "I every day shower", "I shower every day.", ("我", "每天", "洗澡")),
        ("你什么时候洗澡？", "you when shower", "When do you shower?", ("你", "什么时候", "洗澡")),
        ("跑步以后我洗澡。", "run after I shower", "I shower after running.", ("跑步", "以后", "我", "洗澡")),
        ("晚上洗澡很舒服。", "evening shower very comfortable", "Showering in the evening feels good.", ("晚上", "洗澡", "很", "舒服")),
        ("吃早饭以前洗手。", "eat breakfast before wash-hands", "Wash your hands before breakfast.", ("吃", "早饭", "以前", "洗手")),
        ("孩子洗手了吗？", "child wash-hands change question", "Did the child wash their hands?", ("孩子", "洗手", "了", "吗")),
        ("做饭以前请洗手。", "cook before please wash-hands", "Please wash your hands before cooking.", ("做饭", "以前", "请", "洗手")),
        ("他洗手以后吃晚饭。", "he wash-hands after eats dinner", "He eats dinner after washing his hands.", ("他", "洗手", "以后", "吃", "晚饭")),
        ("我早上洗脸，也刷牙。", "I morning wash-face, also brush-teeth", "I wash my face and brush my teeth in the morning.", ("我", "早上", "洗脸", "也", "刷牙")),
        ("睡觉以前刷牙。", "sleep before brush-teeth", "Brush your teeth before sleeping.", ("睡觉", "以前", "刷牙")),
        ("起床以后刷牙吗？", "get-up after brush-teeth question", "Do you brush your teeth after getting up?", ("起床", "以后", "刷牙", "吗")),
        ("孩子不喜欢刷牙。", "child not like brush-teeth", "The child does not like brushing teeth.", ("孩子", "不喜欢", "刷牙")),
        ("我每天运动。", "I every day exercise", "I exercise every day.", ("我", "每天", "运动")),
        ("你喜欢运动吗？", "you like exercise question", "Do you like exercise?", ("你", "喜欢", "运动", "吗")),
        ("他下班以后运动。", "he after work exercises", "He exercises after work.", ("他", "下班", "以后", "运动")),
        ("有时候我运动以后很累。", "sometimes I exercise after very tired", "Sometimes I’m tired after exercising.", ("有时候", "我", "运动", "以后", "很", "累")),
        ("她周末跑步。", "she weekend runs", "She runs on weekends.", ("她", "周末", "跑步")),
        ("我不常常跑步。", "I not often run", "I don’t run often.", ("我", "不", "常常", "跑步")),
        ("跑步以后喝水。", "run after drink water", "Drink water after running.", ("跑步", "以后", "喝", "水")),
        ("你在哪里跑步？", "you at where run", "Where do you run?", ("你", "在", "哪里", "跑步")),
        ("学生出门去上课。", "student go-out go attend-class", "The student goes out to class.", ("学生", "出门", "去", "上课")),
        ("什么时候下课？", "when finish-class", "When does class finish?", ("什么时候", "下课")),
        ("下课以后我们回家。", "class-finish after we return home", "After class, we go home.", ("下课", "以后", "我们", "回家")),
        ("我一般走路回家，这个习惯很好。", "I usually walk home, this habit very good", "I usually walk home; it’s a good habit.", ("我", "一般", "走路", "回家", "这个", "习惯", "很", "好")),
    ]
    return _take_sixty(rows, 12)


def _lesson_thirteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("我每天坐地铁上班。", "I every day ride subway go-to-work", "I take the subway to work every day.", ("我", "每天", "坐", "地铁", "上班")),
        ("你坐地铁去哪里？", "you ride subway go where", "Where are you taking the subway?", ("你", "坐", "地铁", "去", "哪里")),
        ("地铁站在哪里？", "subway station at where", "Where is the subway station?", ("地铁站", "在", "哪里")),
        ("地铁站在这儿，不远。", "subway station at here, not far", "The subway station is here; it isn’t far.", ("地铁站", "在", "这儿", "不", "远")),
        ("火车几点开始走？", "train what-time start move", "What time does the train leave?", ("火车", "几点", "开始", "走")),
        ("我想坐火车回家。", "I want ride train return home", "I want to take the train home.", ("我", "想", "坐", "火车", "回家")),
        ("火车站在前面。", "train station at front", "The train station is ahead.", ("火车站", "在", "前面")),
        ("火车站后面有车站。", "train station behind has station", "There is a station behind the train station.", ("火车站", "后面", "有", "车站")),
        ("我们坐出租车吧。", "we ride taxi suggestion", "Let’s take a taxi.", ("我们", "坐", "出租车", "吧")),
        ("出租车司机知道地址。", "taxi driver knows address", "The taxi driver knows the address.", ("出租车", "司机", "知道", "地址")),
        ("你赶时间吗？", "you rush time question", "Are you in a hurry?", ("你", "赶时间", "吗")),
        ("赶时间，打车吧。", "rush time, taxi suggestion", "If you’re in a hurry, take a taxi.", ("赶时间", "打车", "吧")),
        ("公交车在右边。", "bus at right side", "The bus is on the right.", ("公交车", "在", "右边")),
        ("公交车站在左边。", "bus station at left side", "The bus stop is on the left.", ("公交车", "站", "在", "左边")),
        ("我一般坐公交车。", "I usually ride bus", "I usually take the bus.", ("我", "一般", "坐", "公交车")),
        ("公交车有一点慢。", "bus has a-little slow", "The bus is a little slow.", ("公交车", "有一点", "慢")),
        ("这车是谁的？", "this vehicle be whose", "Whose car is this?", ("这", "车", "是", "谁", "的")),
        ("他的车在后面。", "his car at behind", "His car is behind us.", ("他", "的", "车", "在", "后面")),
        ("车里面很安静。", "car inside very quiet", "It’s quiet in the car.", ("车", "里面", "很", "安静")),
        ("这个车不对。", "this vehicle not right", "This is the wrong vehicle.", ("这个", "车", "不对")),
        ("你会开车吗？", "you can drive question", "Can you drive?", ("你", "会", "开车", "吗")),
        ("我今天不开车。", "I today not drive", "I’m not driving today.", ("我", "今天", "不", "开车")),
        ("开车去公司多久？", "drive go company how-long", "How long does it take to drive to the company?", ("开车", "去", "公司", "多久")),
        ("堵车的时候不要开车。", "traffic-jam when do-not drive", "Don’t drive when there’s traffic.", ("堵车", "的", "时候", "不", "要", "开车")),
        ("你买票了吗？", "you buy ticket change question", "Did you buy a ticket?", ("你", "买", "票", "了", "吗")),
        ("我忘了买票。", "I forgot buy ticket", "I forgot to buy a ticket.", ("我", "忘了", "买", "票")),
        ("火车票在手机里面。", "train ticket at phone inside", "The train ticket is on the phone.", ("火车", "票", "在", "手机", "里面")),
        ("不买票怎么办？", "not buy ticket how-handle", "What should we do if we don’t buy a ticket?", ("不", "买", "票", "怎么办")),
        ("这个站不对。", "this stop not right", "This is the wrong stop.", ("这个", "站", "不对")),
        ("在这个站下车。", "at this station get-off", "Get off at this stop.", ("在", "这个", "站", "下车")),
        ("我们在哪个站见面？", "we at which station meet", "Which station are we meeting at?", ("我们", "在", "哪个", "站", "见面")),
        ("这个站太吵了。", "this station too noisy change", "This station is too noisy.", ("这个", "站", "太", "吵", "了")),
        ("请在地铁站等我。", "please at subway station wait me", "Please wait for me at the subway station.", ("请", "在", "地铁站", "等", "我")),
        ("地铁站前面有咖啡馆。", "subway station front has café", "There is a café in front of the subway station.", ("地铁站", "前面", "有", "咖啡馆")),
        ("火车站右边有饭店。", "train station right side has restaurant", "There is a restaurant to the right of the train station.", ("火车站", "右边", "有", "饭店")),
        ("我在火车站后面。", "I at train station behind", "I’m behind the train station.", ("我", "在", "火车站", "后面")),
        ("现在可以上车。", "now can get-on", "We can get on now.", ("现在", "可以", "上车")),
        ("你先上车，我马上到。", "you first get-on, I right-away arrive", "You get on first; I’ll be there right away.", ("你", "先", "上车", "我", "马上", "到")),
        ("不要晚一点上车。", "do-not late a-little get-on", "Don’t get on late.", ("不", "要", "晚", "一点", "上车")),
        ("上车以后给我发信息。", "get-on after send me message", "Send me a message after you get on.", ("上车", "以后", "给", "我", "发", "信息")),
        ("我们在这儿下车。", "we at here get-off", "We get off here.", ("我们", "在", "这儿", "下车")),
        ("下车以后一直走。", "get-off after straight walk", "After getting off, keep walking straight.", ("下车", "以后", "一直", "走")),
        ("你在哪里下车？", "you at where get-off", "Where do you get off?", ("你", "在", "哪里", "下车")),
        ("下车以前看地图。", "get-off before look map", "Check the map before getting off.", ("下车", "以前", "看", "地图")),
        ("我们需要换车吗？", "we need transfer question", "Do we need to transfer?", ("我们", "需要", "换车", "吗")),
        ("一会儿换车。", "in-a-moment transfer", "We’ll transfer in a moment.", ("一会儿", "换车")),
        ("换车以前买票。", "transfer before buy ticket", "Buy a ticket before transferring.", ("换车", "以前", "买", "票")),
        ("我不想换车。", "I not want transfer", "I don’t want to transfer.", ("我", "不", "想", "换车")),
        ("左边是地铁站。", "left side be subway station", "The subway station is on the left.", ("左边", "是", "地铁站")),
        ("右边是公交车站。", "right side be bus station", "The bus stop is on the right.", ("右边", "是", "公交车", "站")),
        ("前面那个地方很吵。", "ahead that place very noisy", "That place ahead is noisy.", ("前面", "那个", "地方", "很", "吵")),
        ("后面的路更安静。", "behind road more quiet", "The road behind is quieter.", ("后面", "的", "路", "更", "安静")),
        ("一直走到车站。", "straight walk to station", "Keep walking straight to the station.", ("一直", "走", "到", "车站")),
        ("一直坐地铁到公司。", "straight ride subway to company", "Take the subway all the way to the company.", ("一直", "坐", "地铁", "到", "公司")),
        ("过一会儿我们上车。", "after a moment we get-on", "We’ll get on in a little while.", ("过", "一会儿", "我们", "上车")),
        ("过地铁站以后下车。", "after passing subway station get-off", "Get off after passing the subway station.", ("过", "地铁站", "以后", "下车")),
        ("今天堵车，所以我迟到。", "today traffic-jam so I late", "There’s traffic today, so I’m late.", ("今天", "堵车", "所以", "我", "迟到")),
        ("堵车的时候司机很忙。", "traffic-jam when driver very busy", "When there’s traffic, the driver is busy.", ("堵车", "的", "时候", "司机", "很", "忙")),
        ("司机说火车站不远。", "driver says train station not far", "The driver says the train station isn’t far.", ("司机", "说", "火车站", "不", "远")),
        ("手机地图很清楚。", "phone map very clear", "The phone map is clear.", ("手机", "地图", "很", "清楚")),
    ]
    return _take_sixty(rows, 13)


def _lesson_fourteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("这个礼物很贵。", "this gift very expensive", "This gift is expensive.", ("这个", "礼物", "很", "贵")),
        ("那件不贵。", "that item not expensive", "That one isn’t expensive.", ("那件", "不", "贵")),
        ("咖啡有一点贵。", "coffee has a-little expensive", "The coffee is a little expensive.", ("咖啡", "有一点", "贵")),
        ("火车票太贵了。", "train ticket too expensive", "The train ticket is too expensive.", ("火车", "票", "太贵了")),
        ("这件便宜。", "this item cheap", "This one is cheap.", ("这件", "便宜")),
        ("那个店很便宜。", "that shop very cheap", "That shop is inexpensive.", ("那个", "店", "很", "便宜")),
        ("便宜的礼物也很好。", "cheap gift also very good", "A cheap gift can also be good.", ("便宜", "的", "礼物", "也", "很", "好")),
        ("我想买便宜一点的。", "I want buy cheaper one", "I want to buy the cheaper one.", ("我", "想", "买", "便宜一点", "的")),
        ("价格是多少？", "price be how-much", "What is the price?", ("价格", "是", "多少")),
        ("这个价格不对。", "this price not right", "This price is wrong.", ("这个", "价格", "不对")),
        ("老板说价格很清楚。", "boss says price very clear", "The shop owner says the price is clear.", ("老板", "说", "价格", "很", "清楚")),
        ("小票价格不对。", "receipt price not right", "The receipt price is wrong.", ("小票", "价格", "不对")),
        ("包子是一块钱。", "bun be one yuan money", "The bun is one yuan.", ("包子", "是", "一", "块", "钱")),
        ("一块钱可以吗？", "one yuan money okay-question", "Is one yuan okay?", ("一", "块", "钱", "可以", "吗")),
        ("这杯水一块。", "this cup water one yuan", "This glass of water is one yuan.", ("这", "杯", "水", "一", "块")),
        ("老板找钱给我。", "boss gives-change to me", "The shop owner gives me change.", ("老板", "找钱", "给", "我")),
        ("这杯茶一元。", "this cup tea one yuan", "This cup of tea is one yuan.", ("这", "杯", "茶", "一", "元")),
        ("一元也可以。", "one yuan also okay", "One yuan is also okay.", ("一", "元", "也", "可以")),
        ("这个价格是一元吗？", "this price be one yuan question", "Is this price one yuan?", ("这个", "价格", "是", "一", "元", "吗")),
        ("我用一元付钱。", "I use one yuan pay", "I pay with one yuan.", ("我", "用", "一", "元", "付钱")),
        ("咖啡十块。", "coffee ten yuan", "The coffee is ten yuan.", ("咖啡", "十块")),
        ("这件十块钱。", "this item ten yuan money", "This item is ten yuan.", ("这件", "十块", "钱")),
        ("十块可以吗？", "ten yuan okay-question", "Is ten yuan okay?", ("十块", "可以", "吗")),
        ("我有十块现金。", "I have ten yuan cash", "I have ten yuan in cash.", ("我", "有", "十块", "现金")),
        ("那件二十块。", "that item twenty yuan", "That one is twenty yuan.", ("那件", "二十块")),
        ("火车票二十块。", "train ticket twenty yuan", "The train ticket is twenty yuan.", ("火车", "票", "二十块")),
        ("二十块太贵了。", "twenty yuan too expensive", "Twenty yuan is too expensive.", ("二十块", "太贵了")),
        ("一共二十块。", "altogether twenty yuan", "Altogether it’s twenty yuan.", ("一共", "二十块")),
        ("这个店卖咖啡。", "this shop sells coffee", "This shop sells coffee.", ("这个", "店", "卖", "咖啡")),
        ("老板卖花。", "boss sells flowers", "The shop owner sells flowers.", ("老板", "卖", "花")),
        ("商店卖黑色的。", "shop sells black ones", "The shop sells black ones.", ("商店", "卖", "黑色", "的")),
        ("你卖这件吗？", "you sell this item question", "Do you sell this one?", ("你", "卖", "这件", "吗")),
        ("我现在付钱。", "I now pay", "I’ll pay now.", ("我", "现在", "付钱")),
        ("你想怎么付钱？", "you want how pay", "How do you want to pay?", ("你", "想", "怎么", "付钱")),
        ("付钱以后给我小票。", "pay after give me receipt", "Give me the receipt after I pay.", ("付钱", "以后", "给", "我", "小票")),
        ("我忘了付钱。", "I forgot pay", "I forgot to pay.", ("我", "忘了", "付钱")),
        ("现金可以吗？", "cash okay-question", "Is cash okay?", ("现金", "可以", "吗")),
        ("顾客今天不用现金。", "customer today not use cash", "The customer isn’t using cash today.", ("顾客", "今天", "不", "用", "现金")),
        ("老板喜欢现金。", "boss likes cash", "The shop owner likes cash.", ("老板", "喜欢", "现金")),
        ("不用现金怎么办？", "not use cash how-handle", "What should we do if we don’t use cash?", ("不", "用", "现金", "怎么办")),
        ("可以手机支付吗？", "can mobile-pay question", "Can I pay by phone?", ("可以", "手机支付", "吗")),
        ("我想用手机支付。", "I want use mobile-pay", "I want to pay by phone.", ("我", "想", "用", "手机支付")),
        ("手机支付很快。", "mobile-pay very fast", "Mobile payment is fast.", ("手机支付", "很", "快")),
        ("手机支付不可以。", "mobile-pay cannot", "Mobile payment doesn’t work.", ("手机支付", "不可以")),
        ("老板，可以便宜一点吗？", "boss, can cheap a-little question", "Boss, can it be a little cheaper?", ("老板", "可以便宜一点吗")),
        ("这件打折吗？", "this item discount question", "Is this item on sale?", ("这件", "打折", "吗")),
        ("顾客想试试那件。", "customer wants try that item", "The customer wants to try that one.", ("顾客", "想", "试试", "那件")),
        ("这件是什么颜色？", "this item be what color", "What color is this item?", ("这件", "是", "什么", "颜色")),
        ("这个太贵了。", "this too expensive", "This is too expensive.", ("这个", "太贵了")),
        ("那件太贵了。", "that item too expensive", "That one is too expensive.", ("那件", "太贵了")),
        ("价格太贵了。", "price too expensive", "The price is too expensive.", ("价格", "太贵了")),
        ("出租车太贵了。", "taxi too expensive", "The taxi is too expensive.", ("出租车", "太贵了")),
        ("便宜一点，好吗？", "cheaper a-little okay-question", "A little cheaper, okay?", ("便宜一点", "好吗")),
        ("那件便宜一点。", "that item cheaper a-little", "That one is a little cheaper.", ("那件", "便宜一点")),
        ("请给我便宜一点的。", "please give me cheaper one", "Please give me the cheaper one.", ("请", "给", "我", "便宜一点", "的")),
        ("便宜一点的也很好。", "cheaper one also very good", "The cheaper one is also good.", ("便宜一点", "的", "也", "很", "好")),
        ("一共多少钱？", "altogether how-much money", "How much is it altogether?", ("一共", "多少", "钱")),
        ("一共十块钱。", "altogether ten yuan money", "Altogether it’s ten yuan.", ("一共", "十块", "钱")),
        ("一共几个礼物？", "altogether how-many gifts", "How many gifts altogether?", ("一共", "几个", "礼物")),
        ("一共一杯咖啡和一杯茶。", "altogether one cup coffee and one cup tea", "Altogether, one coffee and one tea.", ("一共", "一", "杯", "咖啡", "和", "一", "杯", "茶")),
        ("老板找钱给顾客。", "boss gives-change to customer", "The shop owner gives change to the customer.", ("老板", "找钱", "给", "顾客")),
        ("请找钱给我。", "please give-change to me", "Please give me the change.", ("请", "找钱", "给", "我")),
    ]
    return _take_sixty(rows, 14)


def _lesson_fifteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("我觉得电影有意思。", "I think movie has meaning", "I think the movie is interesting.", ("我", "觉得", "电影", "有意思")),
        ("你觉得这个计划怎么样？", "you think this plan how", "What do you think of this plan?", ("你", "觉得", "这个", "计划", "怎么样")),
        ("他觉得咖啡馆比较安静。", "he thinks café relatively quiet", "He thinks the café is relatively quiet.", ("他", "觉得", "咖啡馆", "比较", "安静")),
        ("她觉得散步比较好。", "she thinks walk relatively good", "She thinks taking a walk is better.", ("她", "觉得", "散步", "比较", "好")),
        ("我感觉这个地方不错。", "I feel this place not-bad", "I feel this place is pretty good.", ("我", "感觉", "这个", "地方", "不错")),
        ("你感觉累吗？", "you feel tired question", "Do you feel tired?", ("你", "感觉", "累", "吗")),
        ("他感觉有一点压力。", "he feels have a-little pressure", "He feels a little stressed.", ("他", "感觉", "有一点", "压力")),
        ("她感觉这个选择很好。", "she feels this choice very good", "She feels this choice is good.", ("她", "感觉", "这个", "选择", "很", "好")),
        ("电影看起来好看。", "movie looks good-watch", "The movie looks good.", ("电影", "看起来", "好看")),
        ("那件看起来不错。", "that item looks not-bad", "That item looks pretty good.", ("那件", "看起来", "不错")),
        ("那个地方看起来很安静。", "that place looks very quiet", "That place looks quiet.", ("那个", "地方", "看起来", "很", "安静")),
        ("计划看起来不复杂。", "plan looks not complicated", "The plan does not look complicated.", ("计划", "看起来", "不", "复杂")),
        ("计划听起来有意思。", "plan sounds interesting", "The plan sounds interesting.", ("计划", "听起来", "有意思")),
        ("那家咖啡馆听起来不错。", "that café sounds not-bad", "That café sounds pretty good.", ("那", "家", "咖啡馆", "听起来", "不错")),
        ("坐地铁听起来比较容易。", "ride subway sounds relatively easy", "Taking the subway sounds easier.", ("坐", "地铁", "听起来", "比较", "容易")),
        ("办法听起来简单。", "way sounds simple", "The way sounds simple.", ("办法", "听起来", "简单")),
        ("那个地方有意思。", "that place interesting", "That place is interesting.", ("那个", "地方", "有意思")),
        ("和朋友聊天很有意思。", "with friend chat very interesting", "Chatting with friends is interesting.", ("和", "朋友", "聊天", "很", "有意思")),
        ("问题有一点有意思。", "question has a-little interesting", "The question is kind of interesting.", ("问题", "有一点", "有意思")),
        ("买礼物也有意思。", "buy gift also interesting", "Buying gifts is interesting too.", ("买", "礼物", "也", "有意思")),
        ("看电影没意思。", "watch movie no meaning", "Watching the movie is boring.", ("看", "电影", "没意思")),
        ("今天的计划一般般。", "today's plan so-so", "Today’s plan is so-so.", ("今天", "的", "计划", "一般般")),
        ("在车站等很没意思。", "at station wait very boring", "Waiting at the station is really boring.", ("在", "车站", "等", "很", "没意思")),
        ("选择没意思。", "choice boring", "The choice is boring.", ("选择", "没意思")),
        ("看电影有一点无聊。", "watch movie a-little boring", "Watching the movie is a little boring.", ("看", "电影", "有一点", "无聊")),
        ("等公交车很无聊。", "wait bus very boring", "Waiting for the bus is boring.", ("等", "公交车", "很", "无聊")),
        ("一个人喝咖啡不一定无聊。", "one person drink coffee not-necessarily boring", "Drinking coffee alone is not necessarily boring.", ("一", "个", "人", "喝", "咖啡", "不一定", "无聊")),
        ("不和朋友聊天会无聊。", "not with friend chat can boring", "Not chatting with friends can be boring.", ("不", "和", "朋友", "聊天", "会", "无聊")),
        ("那个电影很好看。", "that movie very good-watch", "That movie is really good.", ("那个", "电影", "很", "好看")),
        ("照片很好看。", "photo very good-look", "The photo looks good.", ("照片", "很", "好看")),
        ("黑色的那件很好看。", "black one that item very good-look", "The black one looks good.", ("黑色", "的", "那件", "很", "好看")),
        ("那个地方不好看。", "that place not good-look", "That place does not look good.", ("那个", "地方", "不", "好看")),
        ("中文有一点难。", "Chinese has a-little difficult", "Chinese is a little hard.", ("中文", "有一点", "难")),
        ("问题不难。", "question not difficult", "The question is not hard.", ("问题", "不", "难")),
        ("坐地铁难不难？", "ride subway difficult not difficult", "Is taking the subway hard?", ("坐", "地铁", "难", "不", "难")),
        ("选择比较难。", "choice relatively difficult", "The choice is kind of hard.", ("选择", "比较", "难")),
        ("办法很容易。", "way very easy", "The way is easy.", ("办法", "很", "容易")),
        ("手机支付很容易。", "mobile payment very easy", "Paying by phone is easy.", ("手机支付", "很", "容易")),
        ("走路去咖啡馆比较容易。", "walk go café relatively easy", "Walking to the café is easier.", ("走路", "去", "咖啡馆", "比较", "容易")),
        ("问题不容易。", "question not easy", "The question is not easy.", ("问题", "不", "容易")),
        ("计划很简单。", "plan very simple", "The plan is simple.", ("计划", "很", "简单")),
        ("简单一点，好吗？", "simple a-little okay-question", "A little simpler, okay?", ("简单", "一点", "好吗")),
        ("她喜欢简单的计划。", "she likes simple plan", "She likes simple plans.", ("她", "喜欢", "简单", "的", "计划")),
        ("办法简单，也不贵。", "way simple, also not expensive", "The way is simple, and it is not expensive.", ("办法", "简单", "也", "不", "贵")),
        ("计划有一点复杂。", "plan a-little complicated", "The plan is a little complicated.", ("计划", "有一点", "复杂")),
        ("坐火车不复杂。", "ride train not complicated", "Taking the train is not complicated.", ("坐", "火车", "不", "复杂")),
        ("问题比较复杂。", "question relatively complicated", "The question is kind of complicated.", ("问题", "比较", "复杂")),
        ("计划不要太复杂。", "plan do-not too complicated", "The plan should not be too complicated.", ("计划", "不", "要", "太", "复杂")),
        ("咖啡比较便宜。", "coffee relatively cheap", "Coffee is relatively cheap.", ("咖啡", "比较", "便宜")),
        ("电影院比较远。", "cinema relatively far", "The cinema is relatively far.", ("电影院", "比较", "远")),
        ("那个电影比较好看。", "that movie relatively good-watch", "That movie is better to watch.", ("那个", "电影", "比较", "好看")),
        ("如果计划复杂，先去咖啡馆。", "if plan complicated, first go café", "If the plan is complicated, go to the café first.", ("如果", "计划", "复杂", "先", "去", "咖啡馆")),
        ("我反对这个计划。", "I oppose this plan", "I disagree with this plan.", ("我", "反对", "这个", "计划")),
        ("二十块不合适。", "twenty yuan not suitable", "Twenty yuan does not feel right.", ("二十块", "不", "合适")),
        ("电影可能不差，但是不特别。", "movie maybe not bad, but not special", "The movie may not be bad, but it is not special.", ("电影", "可能", "不", "差", "但是", "不", "特别")),
        ("电影和咖啡馆差不多远。", "movie and café about same far", "The movie theater and the café are about the same distance away.", ("电影", "和", "咖啡馆", "差不多", "远")),
        ("价格差不多。", "price about same", "The prices are about the same.", ("价格", "差不多")),
        ("这儿和那儿差不多远。", "here and there about same far", "Here and there are about the same distance.", ("这儿", "和", "那儿", "差不多", "远")),
        ("电影特别值得看。", "movie especially worth watch", "The movie is especially worth watching.", ("电影", "特别", "值得", "看")),
        ("其实我同意。", "actually I agree", "Actually, I agree.", ("其实", "我", "同意")),
    ]
    return _take_sixty(rows, 15)


def _lesson_sixteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("星期一不方便，所以我们星期二见面。", "Monday not convenient, so we Tuesday meet", "Monday is inconvenient, so we’ll meet on Tuesday.", ("星期一", "不", "方便", "所以", "我们", "星期二", "见面")),
        ("今天方便吗？", "today convenient question", "Is today convenient?", ("今天", "方便", "吗")),
        ("现在不方便。", "now not convenient", "Now is not convenient.", ("现在", "不", "方便")),
        ("那个地方比较方便。", "that place relatively convenient", "That place is relatively convenient.", ("那个", "地方", "比较", "方便")),
        ("地铁站近，所以很方便。", "subway station near, so very convenient", "The subway station is nearby, so it’s convenient.", ("地铁站", "近", "所以", "很", "方便")),
        ("计划有一点麻烦。", "plan has a-little trouble", "The plan is a little troublesome.", ("计划", "有一点", "麻烦")),
        ("手机支付不可以，所以有一点麻烦。", "mobile payment cannot, so a-little troublesome", "Mobile payment doesn’t work, so it’s a little troublesome.", ("手机支付", "不可以", "所以", "有一点", "麻烦")),
        ("不要太麻烦。", "do-not too troublesome", "Don’t make it too troublesome.", ("不", "要", "太", "麻烦")),
        ("这个问题不麻烦。", "this question not troublesome", "This problem is not troublesome.", ("这个", "问题", "不", "麻烦")),
        ("找钥匙有一点麻烦。", "look-for key a-little troublesome", "Looking for the key is a little troublesome.", ("找", "钥匙", "有一点", "麻烦")),
        ("这个事情很重要。", "this matter very important", "This matter is important.", ("这个", "事情", "很", "重要")),
        ("工作重要，所以他不能迟到。", "work important, so he cannot be-late", "Work is important, so he can’t be late.", ("工作", "重要", "所以", "他", "不", "能", "迟到")),
        ("这本书不重要。", "this book not important", "This book is not important.", ("这", "本", "书", "不", "重要")),
        ("星期三的计划很重要。", "Wednesday's plan very important", "Wednesday’s plan is important.", ("星期三", "的", "计划", "很", "重要")),
        ("原因很重要。", "reason very important", "The reason is important.", ("原因", "很", "重要")),
        ("我有一点急。", "I have a-little urgent", "I’m in a bit of a hurry.", ("我", "有一点", "急")),
        ("赶时间，所以我很急。", "rush time, so I urgent", "I’m in a hurry, so I’m rushed.", ("赶时间", "所以", "我", "很", "急")),
        ("不要急，现在还可以。", "do-not urgent, now still okay", "Don’t rush; now is still okay.", ("不", "要", "急", "现在", "还", "可以")),
        ("他今天不急。", "he today not urgent", "He isn’t in a hurry today.", ("他", "今天", "不", "急")),
        ("太急了，不方便。", "too urgent, not convenient", "It’s too rushed, so it’s inconvenient.", ("太", "急", "了", "不", "方便")),
        ("我今天有事。", "I today have something-on", "I have something on today.", ("我", "今天", "有事")),
        ("因为我有事，所以不能去电影院。", "because I have matter, so cannot go cinema", "Because I have something on, I can’t go to the cinema.", ("因为", "我", "有事", "所以", "不", "能", "去", "电影院")),
        ("你星期四有事吗？", "you Thursday have something-on question", "Do you have something on Thursday?", ("你", "星期四", "有事", "吗")),
        ("他有空，可以帮忙。", "he free, can help", "He is free, so he can help.", ("他", "有空", "可以", "帮忙")),
        ("有事的时候请发信息。", "have matter when please send message", "When something comes up, please send a message.", ("有事", "的", "时候", "请", "发", "信息")),
        ("这不是简单的事。", "this not be simple matter", "This isn’t a simple matter.", ("这", "不是", "简单", "的", "事")),
        ("什么事？", "what matter", "What is it?", ("什么", "事")),
        ("这件事不复杂。", "this matter not complicated", "This matter isn’t complicated.", ("这件", "事", "不", "复杂")),
        ("事情重要，所以先说这个事。", "matter important, so first say this matter", "The matter is important, so talk about this first.", ("事情", "重要", "所以", "先", "说", "这个", "事")),
        ("这个事我不懂。", "this matter I not understand", "I don’t understand this matter.", ("这个", "事", "我", "不懂")),
        ("只是有一点累。", "only a-little tired", "I’m just a little tired.", ("只是", "有一点", "累")),
        ("我不是反对，只是觉得有一点麻烦。", "I not oppose, only think a-little troublesome", "I’m not against it; I just think it’s a little troublesome.", ("我", "不是", "反对", "只是", "觉得", "有一点", "麻烦")),
        ("他不是没空，只是不方便。", "he not not-free, only not convenient", "He isn’t unavailable; it’s just inconvenient.", ("他", "不是", "没空", "只是", "不", "方便")),
        ("伞在包里面。", "umbrella at bag inside", "The umbrella is in the bag.", ("伞", "在", "包", "里面")),
        ("只是十块，不贵。", "only ten yuan, not expensive", "It’s only ten yuan, not expensive.", ("只是", "十", "块", "不", "贵")),
        ("我只想喝水。", "I only want drink water", "I only want to drink water.", ("我", "只", "想", "喝", "水")),
        ("他只买一杯咖啡。", "he only buys one cup coffee", "He is only buying one coffee.", ("他", "只", "买", "一", "杯", "咖啡")),
        ("星期五我只有一个小时。", "Friday I only have one hour", "On Friday I only have one hour.", ("星期五", "我", "只", "有", "一", "个", "小时")),
        ("只坐地铁，不打车。", "only ride subway, not taxi", "Take only the subway, not a taxi.", ("只", "坐", "地铁", "不", "打车")),
        ("外套在椅子前面。", "coat at chair front", "The jacket is in front of the chair.", ("外套", "在", "椅子", "前面")),
        ("星期二才有空。", "Tuesday only-then have free-time", "I’m not free until Tuesday.", ("星期二", "才", "有空")),
        ("他晚上才下班。", "he evening only-then off-work", "He doesn’t get off work until the evening.", ("他", "晚上", "才", "下班")),
        ("堵车，所以司机十点才到。", "traffic jam, so driver ten o'clock only arrived", "Because of traffic, the driver doesn’t arrive until ten.", ("堵车", "所以", "司机", "十", "点", "才", "到")),
        ("我现在才知道。", "I now only-then know", "I only know now.", ("我", "现在", "才", "知道")),
        ("她周三才回家。", "she Wednesday only-then returns home", "She doesn’t go home until Wednesday.", ("她", "周三", "才", "回家")),
        ("你到了就发信息。", "you arrive then send message", "Send a message when you arrive.", ("你", "到", "了", "就", "发", "信息")),
        ("我下班以后就去咖啡馆。", "I after work then go café", "After work, I’ll go straight to the café.", ("我", "下班", "以后", "就", "去", "咖啡馆")),
        ("不远，所以走路就可以。", "not far, so walking then okay", "It isn’t far, so walking is fine.", ("不", "远", "所以", "走路", "就", "可以")),
        ("现在就开始吗？", "now then start question", "Should we start now?", ("现在", "就", "开始", "吗")),
        ("你方便就来。", "you convenient then come", "Come if it’s convenient for you.", ("你", "方便", "就", "来")),
        ("我的包在房间里面。", "my bag at room inside", "My bag is in the room.", ("我", "的", "包", "在", "房间", "里面")),
        ("忘了包，所以她回家。", "forgot bag, so she returns home", "She forgot her bag, so she goes home.", ("忘了", "包", "所以", "她", "回家")),
        ("钥匙在桌子前面。", "key at table front", "The key is in front of the table.", ("钥匙", "在", "桌子", "前面")),
        ("门口不对，钥匙在前面。", "doorway not right, key at front", "The doorway isn’t right; the key is ahead.", ("门口", "不对", "钥匙", "在", "前面")),
        ("椅子在这儿，请坐。", "chair at here, please sit", "The chair is here; please sit.", ("椅子", "在", "这儿", "请", "坐")),
        ("杯子在桌子前面。", "cup at table front", "The cup is in front of the table.", ("杯子", "在", "桌子", "前面")),
        ("厨房有水果和菜。", "kitchen has fruit and dishes", "There is fruit and food in the kitchen.", ("厨房", "有", "水果", "和", "菜")),
        ("洗手间在左边，很方便。", "restroom at left side, very convenient", "The restroom is on the left; it’s convenient.", ("洗手间", "在", "左边", "很", "方便")),
        ("机场很远，所以我们坐地铁。", "airport very far, so we ride subway", "The airport is far away, so we take the subway.", ("机场", "很", "远", "所以", "我们", "坐", "地铁")),
        ("旅馆不贵，也不麻烦。", "hotel not expensive, also not troublesome", "The hotel isn’t expensive, and it isn’t troublesome.", ("旅馆", "不", "贵", "也", "不", "麻烦")),
    ]
    return _take_sixty(rows, 16)


def _lesson_seventeen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("昨天我吃完早饭了。", "yesterday I eat-finish breakfast completed", "Yesterday I finished breakfast.", ("昨天", "我", "吃完", "早饭", "了")),
        ("他喝完咖啡了。", "he drink-finish coffee completed", "He finished his coffee.", ("他", "喝完", "咖啡", "了")),
        ("她看完电影了。", "she watch-finish movie completed", "She finished watching the movie.", ("她", "看完", "电影", "了")),
        ("我买完礼物了。", "I buy-finish gift completed", "I finished buying the gift.", ("我", "买完", "礼物", "了")),
        ("王丽做完菜了。", "Wang Li do-finish dishes completed", "Wang Li finished cooking.", ("人", "做完", "菜", "了")),
        ("我洗完了。", "I wash-finish completed", "I finished washing.", ("我", "洗完", "了")),
        ("这本书我已经看完了。", "this book I already read-finish completed", "I’ve already finished this book.", ("这", "本", "书", "我", "已经", "看完", "了")),
        ("我还没吃完。", "I not-yet eat-finish", "I haven’t finished eating yet.", ("我", "还没", "吃完")),
        ("他还没喝完。", "he not-yet drink-finish", "He hasn’t finished drinking yet.", ("他", "还没", "喝完")),
        ("我刚到咖啡馆。", "I just arrive café", "I just arrived at the café.", ("我", "刚", "到", "咖啡馆")),
        ("她刚出门。", "she just goes-out", "She just went out.", ("她", "刚", "出门")),
        ("刚才我在厨房。", "just-now I at kitchen", "I was in the kitchen just now.", ("刚才", "我", "在", "厨房")),
        ("刚才他在洗手间。", "just-now he at restroom", "He was in the restroom just now.", ("刚才", "他", "在", "洗手间")),
        ("我已经知道了。", "I already know completed", "I already know.", ("我", "已经", "知道", "了")),
        ("他已经到了。", "he already arrived completed", "He has already arrived.", ("他", "已经", "到", "了")),
        ("她已经回家了。", "she already return-home completed", "She has already gone home.", ("她", "已经", "回家", "了")),
        ("我拿包了。", "I take bag completed", "I took the bag.", ("我", "拿", "包", "了")),
        ("她拿钥匙了。", "she take key completed", "She took the key.", ("她", "拿", "钥匙", "了")),
        ("包放在房间里面了。", "bag put at room inside completed", "The bag has been put in the room.", ("包", "放", "在", "房间", "里面", "了")),
        ("钥匙放在桌子前面了。", "key put at table front completed", "The key has been put in front of the table.", ("钥匙", "放", "在", "桌子", "前面", "了")),
        ("他开门了。", "he open door completed", "He opened the door.", ("他", "开", "门", "了")),
        ("她关门了。", "she close door completed", "She closed the door.", ("她", "关", "门", "了")),
        ("我见到王丽了。", "I see Wang Li completed", "I saw Wang Li.", ("我", "见到", "人", "了")),
        ("他见到朋友了。", "he see friend completed", "He saw his friend.", ("他", "见到", "朋友", "了")),
        ("我收到信息了。", "I receive message completed", "I received the message.", ("我", "收到", "信息", "了")),
        ("她收到地址了。", "she receive address completed", "She received the address.", ("她", "收到", "地址", "了")),
        ("我发现钥匙了。", "I discover key completed", "I found the key.", ("我", "发现", "钥匙", "了")),
        ("他发现包不在房间里面。", "he discover bag not at room inside", "He noticed the bag was not in the room.", ("他", "发现", "包", "不", "在", "房间", "里面")),
        ("后来我们去了机场。", "afterwards we went airport", "Afterwards, we went to the airport.", ("后来", "我们", "去", "了", "机场")),
        ("后来她回旅馆了。", "afterwards she return hotel completed", "Afterwards, she returned to the hotel.", ("后来", "她", "回", "旅馆", "了")),
        ("上次我去了公园。", "last-time I went park", "Last time, I went to the park.", ("上次", "我", "去", "了", "公园")),
        ("上次他买了咖啡。", "last-time he bought coffee", "Last time, he bought coffee.", ("上次", "他", "买", "了", "咖啡")),
        ("这次我买了水果。", "this-time I bought fruit", "This time, I bought fruit.", ("这次", "我", "买", "了", "水果")),
        ("这次她喝了茶。", "this-time she drank tea", "This time, she drank tea.", ("这次", "她", "喝", "了", "茶")),
        ("我去过一次咖啡馆。", "I went-before once café", "I’ve been to the café once.", ("我", "去", "过", "一次", "咖啡馆")),
        ("他看过一次电影。", "he watched-before once movie", "He has watched the movie once.", ("他", "看", "过", "一次", "电影")),
        ("她买过两次水果。", "she bought-before twice fruit", "She has bought fruit twice.", ("她", "买", "过", "两次", "水果")),
        ("我喝过两次咖啡。", "I drank-before twice coffee", "I’ve had coffee twice.", ("我", "喝", "过", "两次", "咖啡")),
        ("这件事发生了。", "this matter happened completed", "This happened.", ("这件", "事", "发生", "了")),
        ("什么事发生了？", "what matter happened", "What happened?", ("什么", "事", "发生")),
        ("昨天发生了事情。", "yesterday happened matter", "Something happened yesterday.", ("昨天", "发生", "了", "事情")),
        ("我昨天吃了面条。", "I yesterday ate noodles", "I ate noodles yesterday.", ("我", "昨天", "吃", "了", "面条")),
        ("他昨天喝了水。", "he yesterday drank water", "He drank water yesterday.", ("他", "昨天", "喝", "了", "水")),
        ("她昨天去了公司。", "she yesterday went company", "She went to the company yesterday.", ("她", "昨天", "去", "了", "公司")),
        ("我们昨天看了电影。", "we yesterday watched movie", "We watched a movie yesterday.", ("我们", "昨天", "看", "了", "电影")),
        ("我昨天买了书。", "I yesterday bought book", "I bought a book yesterday.", ("我", "昨天", "买", "了", "书")),
        ("晚上他做菜了。", "evening he cooked dishes", "He cooked in the evening.", ("晚上", "他", "做菜", "了")),
        ("下午她买水果了。", "afternoon she bought fruit", "She bought fruit in the afternoon.", ("下午", "她", "买", "水果", "了")),
        ("中午我们吃米饭了。", "noon we ate rice", "We ate rice at noon.", ("中午", "我们", "吃", "米饭", "了")),
        ("早上我喝牛奶了。", "morning I drank milk", "I drank milk in the morning.", ("早上", "我", "喝", "牛奶", "了")),
        ("他已经做完工作了。", "he already do-finish work completed", "He has already finished work.", ("他", "已经", "做完", "工作", "了")),
        ("她已经看完书了。", "she already read-finish book completed", "She has already finished the book.", ("她", "已经", "看完", "书", "了")),
        ("我还没做完工作。", "I not-yet do-finish work", "I haven’t finished work yet.", ("我", "还没", "做完", "工作")),
        ("我还没买完礼物。", "I not-yet buy-finish gift", "I haven’t finished buying the gift yet.", ("我", "还没", "买完", "礼物")),
        ("他刚才收到电话了。", "he just-now receive phone-call completed", "He received a phone call just now.", ("他", "刚才", "收到", "电话", "了")),
        ("她刚才发现问题了。", "she just-now discover problem completed", "She noticed the problem just now.", ("她", "刚才", "发现", "问题", "了")),
        ("我开门以后就出门了。", "I open door after then go-out completed", "After I opened the door, I went out.", ("我", "开", "门", "以后", "就", "出门", "了")),
        ("她关门以后才回家。", "she close door after only-then return home", "She went home only after closing the door.", ("她", "关", "门", "以后", "才", "回家")),
        ("我们到机场以后就休息了。", "we arrive airport after then rested", "After we got to the airport, we rested.", ("我们", "到", "机场", "以后", "就", "休息", "了")),
        ("这次计划结束了。", "this-time plan finished completed", "This plan is finished now.", ("这次", "计划", "结束", "了")),
    ]
    return _take_sixty(rows, 17)


def _lesson_eighteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("下周我会去北京。", "next week I will go Beijing", "Next week I’ll go to Beijing.", ("下周", "我", "会", "去", "北京")),
        ("下周我们要见面。", "next week we will meet", "Next week we’re going to meet.", ("下周", "我们", "要", "见面")),
        ("下周她会很忙。", "next week she will very busy", "She’ll be busy next week.", ("下周", "她", "会", "很", "忙")),
        ("下周的安排很重要。", "next week arrangement very important", "Next week’s arrangement is important.", ("下周", "的", "安排", "很", "重要")),
        ("下个月我打算去上海。", "next month I plan go Shanghai", "Next month I plan to go to Shanghai.", ("下个月", "我", "打算", "去", "上海")),
        ("下个月我们会旅行。", "next month we will travel", "Next month we’ll travel.", ("下个月", "我们", "会", "旅行")),
        ("下个月他要买机票。", "next month he will buy plane ticket", "Next month he’s going to buy a plane ticket.", ("下个月", "他", "要", "买", "机票")),
        ("下个月的行程不复杂。", "next month itinerary not complicated", "Next month’s itinerary is not complicated.", ("下个月", "的", "行程", "不", "复杂")),
        ("明年我想去中国旅游。", "next year I want go China travel", "Next year I want to travel in China.", ("明年", "我", "想", "去", "中国", "旅游")),
        ("明年她会学习中文。", "next year she will study Chinese", "Next year she’ll study Chinese.", ("明年", "她", "会", "学习", "中文")),
        ("明年我们可能住酒店。", "next year we maybe stay hotel", "Next year we may stay at a hotel.", ("明年", "我们", "可能", "住", "酒店")),
        ("明年的计划还没决定。", "next year plan not-yet decide", "Next year’s plan isn’t decided yet.", ("明年", "的", "计划", "还没", "决定")),
        ("后天我会出发。", "day-after-tomorrow I will depart", "I’ll set out the day after tomorrow.", ("后天", "我", "会", "出发")),
        ("后天你方便吗？", "day-after-tomorrow you convenient question", "Is the day after tomorrow convenient for you?", ("后天", "你", "方便", "吗")),
        ("后天我们再说。", "day-after-tomorrow we later talk", "Let’s talk again the day after tomorrow.", ("后天", "我们", "再", "说")),
        ("后天出发有一点急。", "day-after-tomorrow depart a-little rushed", "Leaving the day after tomorrow is a little rushed.", ("后天", "出发", "有一点", "急")),
        ("我打算先买机票。", "I plan first buy plane ticket", "I plan to buy the plane ticket first.", ("我", "打算", "先", "买", "机票")),
        ("她打算带行李。", "she plans bring luggage", "She plans to bring luggage.", ("她", "打算", "带", "行李")),
        ("他打算住酒店。", "he plans stay hotel", "He plans to stay at a hotel.", ("他", "打算", "住", "酒店")),
        ("我们打算去这个城市。", "we plan go this city", "We plan to go to this city.", ("我们", "打算", "去", "这个", "城市")),
        ("这个安排可以改变。", "this arrangement can change", "This arrangement can change.", ("这个", "安排", "可以", "改变")),
        ("安排太复杂了。", "arrangement too complicated change", "The arrangement is too complicated.", ("安排", "太", "复杂", "了")),
        ("请告诉我安排。", "please tell me arrangement", "Please tell me the arrangement.", ("请", "告诉", "我", "安排")),
        ("我已经收到安排了。", "I already receive arrangement completed", "I already received the arrangement.", ("我", "已经", "收到", "安排", "了")),
        ("旅行听起来不错。", "travel sounds not-bad", "The trip sounds good.", ("旅行", "听起来", "不错")),
        ("这次旅行不便宜。", "this-time trip not cheap", "This trip is not cheap.", ("这次", "旅行", "不", "便宜")),
        ("旅行以前要准备。", "travel before need prepare", "Before travelling, we need to prepare.", ("旅行", "以前", "要", "准备")),
        ("旅行以后我们见面。", "travel after we meet", "After the trip, we’ll meet.", ("旅行", "以后", "我们", "见面")),
        ("旅游很有意思。", "travel very interesting", "Travelling is interesting.", ("旅游", "很", "有意思")),
        ("我希望去旅游。", "I hope go travel", "I hope to go travelling.", ("我", "希望", "去", "旅游")),
        ("上海旅游比较方便。", "Shanghai travel relatively convenient", "Travelling in Shanghai is relatively convenient.", ("上海", "旅游", "比较", "方便")),
        ("北京旅游可能有一点贵。", "Beijing travel maybe a-little expensive", "Travelling in Beijing may be a little expensive.", ("北京", "旅游", "可能", "有一点", "贵")),
        ("我们几点出发？", "we what-time depart", "What time are we setting out?", ("我们", "几点", "出发")),
        ("她马上出发。", "she right-away depart", "She’s setting out right away.", ("她", "马上", "出发")),
        ("出发以前请发信息。", "depart before please send message", "Please send a message before leaving.", ("出发", "以前", "请", "发", "信息")),
        ("不要太晚出发。", "do-not too late depart", "Don’t set out too late.", ("不", "要", "太", "晚", "出发")),
        ("行程看起来简单。", "itinerary looks simple", "The itinerary looks simple.", ("行程", "看起来", "简单")),
        ("这个行程比较合适。", "this itinerary relatively suitable", "This itinerary is a better fit.", ("这个", "行程", "比较", "合适")),
        ("行程可能要改变。", "itinerary maybe need change", "The itinerary may need to change.", ("行程", "可能", "要", "改变")),
        ("我还没看完行程。", "I not-yet read-finish itinerary", "I haven’t finished reading the itinerary yet.", ("我", "还没", "看完", "行程")),
        ("我们应该提前出发。", "we should ahead-of-time depart", "We should set out early.", ("我们", "应该", "提前", "出发")),
        ("请提前告诉我。", "please ahead-of-time tell me", "Please tell me in advance.", ("请", "提前", "告诉", "我")),
        ("提前买机票比较便宜。", "ahead-of-time buy plane ticket relatively cheap", "Buying plane tickets in advance is cheaper.", ("提前", "买", "机票", "比较", "便宜")),
        ("提前准备不麻烦。", "ahead-of-time prepare not troublesome", "Preparing in advance is not troublesome.", ("提前", "准备", "不", "麻烦")),
        ("我们可能要推迟。", "we maybe need postpone", "We may need to postpone.", ("我们", "可能", "要", "推迟")),
        ("计划推迟了。", "plan postponed completed", "The plan was postponed.", ("计划", "推迟", "了")),
        ("不要推迟到下周。", "do-not postpone until next week", "Don’t postpone it until next week.", ("不", "要", "推迟", "到", "下周")),
        ("因为有事，所以他推迟了旅行。", "because has matter, so he postponed trip", "Because something came up, he postponed the trip.", ("因为", "有事", "所以", "他", "推迟", "了", "旅行")),
        ("计划改变了。", "plan changed completed", "The plan changed.", ("计划", "改变", "了")),
        ("我不想改变安排。", "I not want change arrangement", "I don’t want to change the arrangement.", ("我", "不", "想", "改变", "安排")),
        ("如果有事，我们改变行程。", "if have matter, we change itinerary", "If something comes up, we’ll change the itinerary.", ("如果", "有事", "我们", "改变", "行程")),
        ("改变计划不一定麻烦。", "change plan not necessarily troublesome", "Changing the plan is not necessarily troublesome.", ("改变", "计划", "不一定", "麻烦")),
        ("我希望你会来。", "I hope you will come", "I hope you’ll come.", ("我", "希望", "你", "会", "来")),
        ("她希望下周见面。", "she hopes next week meet", "She hopes to meet next week.", ("她", "希望", "下周", "见面")),
        ("希望这次不迟到。", "hope this-time not late", "I hope we’re not late this time.", ("希望", "这次", "不", "迟到")),
        ("我们应该带护照。", "we should bring passport", "We should bring our passports.", ("我们", "应该", "带", "护照")),
        ("你一定要带护照。", "you definitely need bring passport", "You definitely need to bring your passport.", ("你", "一定", "要", "带", "护照")),
        ("机票一定要买。", "plane ticket definitely need buy", "We definitely need to buy the plane ticket.", ("机票", "一定", "要", "买")),
        ("行李已经放在房间里面了。", "luggage already put at room inside completed", "The luggage is already in the room.", ("行李", "已经", "放", "在", "房间", "里面", "了")),
        ("北京和上海是城市。", "Beijing and Shanghai are cities", "Beijing and Shanghai are cities.", ("北京", "和", "上海", "是", "城市")),
    ]
    return _take_sixty(rows, 18)


def _lesson_nineteen_rows() -> list[tuple[str, str, str, tuple[str, ...]]]:
    rows: list[tuple[str, str, str, tuple[str, ...]]] = [
        ("我去过法国。", "I have-been-to France", "I’ve been to France.", ("我", "去过", "法国")),
        ("他去过日本。", "he has-been-to Japan", "He has been to Japan.", ("他", "去过", "日本")),
        ("她去过韩国。", "she has-been-to Korea", "She has been to South Korea.", ("她", "去过", "韩国")),
        ("我们去过北京。", "we have-been-to Beijing", "We’ve been to Beijing.", ("我们", "去过", "北京")),
        ("我从来没去过法国。", "I never have-been-to France", "I’ve never been to France.", ("我", "从来没", "去过", "法国")),
        ("你来过中国吗？", "you have-come-to China question", "Have you been to China before?", ("你", "来过", "中国", "吗")),
        ("他以前来过北京。", "he before has-come-to Beijing", "He has been to Beijing before.", ("他", "以前", "来过", "北京")),
        ("她从来没来过这儿。", "she never has-come-to here", "She has never been here before.", ("她", "从来没", "来过", "这儿")),
        ("我吃过火锅。", "I have-eaten hotpot", "I’ve eaten hotpot before.", ("我", "吃过", "火锅")),
        ("你吃过中国菜吗？", "you have-eaten Chinese food question", "Have you eaten Chinese food before?", ("你", "吃过", "中国", "菜", "吗")),
        ("他从来没吃过火锅。", "he never has-eaten hotpot", "He has never eaten hotpot.", ("他", "从来没", "吃过", "火锅")),
        ("她在北京吃过面条。", "she in Beijing has-eaten noodles", "She has eaten noodles in Beijing before.", ("她", "在", "北京", "吃过", "面条")),
        ("我喝过这个茶。", "I have-drunk this tea", "I’ve had this tea before.", ("我", "喝过", "这个", "茶")),
        ("他喝过咖啡。", "he has-drunk coffee", "He has had coffee before.", ("他", "喝过", "咖啡")),
        ("她从来没喝过牛奶。", "she never has-drunk milk", "She has never had milk before.", ("她", "从来没", "喝过", "牛奶")),
        ("我们喝过上海的咖啡。", "we have-drunk Shanghai coffee", "We’ve had coffee in Shanghai before.", ("我们", "喝过", "上海", "的", "咖啡")),
        ("我看过这个电影。", "I have-watched this movie", "I’ve seen this movie before.", ("我", "看过", "这个", "电影")),
        ("你看过长城吗？", "you have-seen Great Wall question", "Have you seen the Great Wall before?", ("你", "看过", "长城", "吗")),
        ("她看过法国的照片。", "she has-seen France photos", "She has seen photos of France before.", ("她", "看过", "法国", "的", "照片")),
        ("他从来没看过这个地图。", "he never has-looked-at this map", "He has never looked at this map before.", ("他", "从来没", "看过", "这个", "地图")),
        ("我买过机票。", "I have-bought plane ticket", "I’ve bought a plane ticket before.", ("我", "买过", "机票")),
        ("她买过火车票。", "she has-bought train ticket", "She has bought train tickets before.", ("她", "买过", "火车", "票")),
        ("他买过外套。", "he has-bought coat", "He has bought a jacket before.", ("他", "买过", "外套")),
        ("我还没有买过手机。", "I not-yet have-bought phone", "I still haven’t bought a phone before.", ("我", "还没有", "买过", "手机")),
        ("我住过酒店。", "I have-stayed hotel", "I’ve stayed at a hotel before.", ("我", "住过", "酒店")),
        ("她住过旅馆。", "she has-stayed inn", "She has stayed at an inn before.", ("她", "住过", "旅馆")),
        ("你在北京住过吗？", "you in Beijing have-stayed question", "Have you stayed in Beijing before?", ("你", "在", "北京", "住过", "吗")),
        ("上海的酒店我从来没住过。", "Shanghai hotel I never have-stayed", "I’ve never stayed at a hotel in Shanghai.", ("上海", "的", "酒店", "我", "从来没", "住过")),
        ("我坐过地铁。", "I have-ridden subway", "I’ve taken the subway before.", ("我", "坐过", "地铁")),
        ("他坐过火车。", "he has-ridden train", "He has taken a train before.", ("他", "坐过", "火车")),
        ("她坐过出租车。", "she has-ridden taxi", "She has taken a taxi before.", ("她", "坐过", "出租车")),
        ("公交车我从来没坐过。", "bus I never have-ridden", "I’ve never taken a bus before.", ("公交车", "我", "从来没", "坐过")),
        ("我见过那个老师。", "I have-met that teacher", "I’ve met that teacher before.", ("我", "见过", "那个", "老师")),
        ("她见过我的朋友。", "she has-met my friend", "She has met my friend before.", ("她", "见过", "我", "的", "朋友")),
        ("我们从来没见过这个人。", "we never have-met this person", "We’ve never met this person before.", ("我们", "从来没", "见过", "这个", "人")),
        ("你见过他的家人吗？", "you have-met his family question", "Have you met his family before?", ("你", "见过", "他", "的", "家人", "吗")),
        ("我听过这个名字。", "I have-heard this name", "I’ve heard this name before.", ("我", "听过", "这个", "名字")),
        ("他听过中文。", "he has-heard Chinese", "He has heard Mandarin before.", ("他", "听过", "中文")),
        ("她听过这个问题。", "she has-heard this question", "She has heard this question before.", ("她", "听过", "这个", "问题")),
        ("这个名字我从来没听过。", "this name I never have-heard", "I’ve never heard this name before.", ("这个", "名字", "我", "从来没", "听过")),
        ("我学过中文。", "I have-studied Chinese", "I’ve studied Mandarin before.", ("我", "学过", "中文")),
        ("她学过英文。", "she has-studied English", "She has studied English before.", ("她", "学过", "英文")),
        ("他学过一点中文。", "he has-studied a-little Chinese", "He has studied a little Mandarin before.", ("他", "学过", "一点", "中文")),
        ("英文我从来没学过。", "English I never have-studied", "I’ve never studied English before.", ("英文", "我", "从来没", "学过")),
        ("我用过这个手机。", "I have-used this phone", "I’ve used this phone before.", ("我", "用过", "这个", "手机")),
        ("她用过电脑。", "she has-used computer", "She has used a computer before.", ("她", "用过", "电脑")),
        ("你用过这个地图吗？", "you have-used this map question", "Have you used this map before?", ("你", "用过", "这个", "地图", "吗")),
        ("他从来没用过手机支付。", "he never has-used mobile payment", "He has never used mobile payment before.", ("他", "从来没", "用过", "手机支付")),
        ("我试过火锅。", "I have-tried hotpot", "I’ve tried hotpot before.", ("我", "试过", "火锅")),
        ("她试过这个菜。", "she has-tried this dish", "She has tried this dish before.", ("她", "试过", "这个", "菜")),
        ("你试过日本菜吗？", "you have-tried Japanese food question", "Have you tried Japanese food before?", ("你", "试过", "日本", "菜", "吗")),
        ("韩国菜我从来没试过。", "Korean food I never have-tried", "I’ve never tried Korean food before.", ("韩国", "菜", "我", "从来没", "试过")),
        ("我问过老师。", "I have-asked teacher", "I’ve asked the teacher before.", ("我", "问过", "老师")),
        ("她问过朋友。", "she has-asked friend", "She has asked a friend before.", ("她", "问过", "朋友")),
        ("你问过为什么吗？", "you have-asked why question", "Have you asked why before?", ("你", "问过", "为什么", "吗")),
        ("他从来没问过这个问题。", "he never has-asked this question", "He has never asked this question before.", ("他", "从来没", "问过", "这个", "问题")),
        ("我做过这个工作。", "I have-done this work", "I’ve done this work before.", ("我", "做过", "这个", "工作")),
        ("她做过中国菜。", "she has-made Chinese food", "She has made Chinese food before.", ("她", "做过", "中国", "菜")),
        ("我说过这件事。", "I have-said this matter", "I’ve talked about this before.", ("我", "说过", "这件", "事")),
        ("法国和日本是国家。", "France and Japan are countries", "France and Japan are countries.", ("法国", "和", "日本", "是", "国家")),
    ]
    return _take_sixty(rows, 19)


def _lesson_dialogue_rows(lesson: int) -> list[tuple[str, str, str, tuple[str, ...], str]]:
    dialogues: dict[int, list[tuple[str, str, str, tuple[str, ...], str]]] = {
        6: [
            ("你明天有空吗？", "you tomorrow have free-time question", "Are you free tomorrow?", ("你", "明天", "有空", "吗"), "asks availability"),
            ("我下午有空。", "I afternoon have free-time", "I’m free in the afternoon.", ("我", "下午", "有空"), "answers availability"),
            ("下午见面吗？", "afternoon meet question", "Shall we meet in the afternoon?", ("下午", "见面", "吗"), "suggests meeting"),
            ("好，几点见面？", "good, what-time meet", "Okay, what time shall we meet?", ("好", "几点", "见面"), "asks time"),
            ("一会儿不可以。", "a moment cannot", "In a moment doesn’t work.", ("一会儿", "不可以"), "rejects time"),
            ("那晚上呢？", "then evening and", "Then how about the evening?", ("那", "晚上", "呢"), "offers alternative"),
            ("晚上可以。", "evening can", "Evening works.", ("晚上", "可以"), "accepts"),
            ("在学校门口见面。", "at school entrance meet", "We’ll meet at the school entrance.", ("在", "学校", "门口", "见面"), "sets place"),
            ("我先喝水，然后去学校。", "I first drink water, then go school", "I’ll drink water first, then go to school.", ("我", "先", "喝", "水", "然后", "去", "学校"), "states plan"),
            ("好，我马上去。", "good, I right-away go", "Okay, I’ll go right away.", ("好", "我", "马上", "去"), "confirms"),
            ("你不要晚到。", "you not want late arrive", "Don’t arrive late.", ("你", "不", "要", "晚", "到"), "gives reminder"),
            ("我不晚到。", "I not late arrive", "I won’t arrive late.", ("我", "不", "晚", "到"), "reassures"),
        ],
        7: [
            ("这是谁的照片？", "this be whose photo", "Whose photo is this?", ("这", "谁", "的", "照片"), "asks identity"),
            ("这是我的家人。", "this be my family", "This is my family.", ("这", "是", "我", "的", "家人"), "answers"),
            ("这位是你的妈妈吗？", "this person be your mother question", "Is this your mum?", ("这位", "是", "你", "的", "妈妈", "吗"), "asks"),
            ("对，她是我的妈妈。", "right, she be my mother", "Yes, she is my mum.", ("她", "是", "我", "的", "妈妈"), "confirms"),
            ("你爸爸在哪儿？", "your father at where", "Where is your dad?", ("你", "爸爸", "在", "哪儿"), "asks location"),
            ("他在家。", "he at home", "He is at home.", ("他", "在", "家"), "answers"),
            ("你有哥哥吗？", "you have older brother question", "Do you have an older brother?", ("你", "有", "哥哥", "吗"), "asks family"),
            ("我有哥哥和妹妹。", "I have older brother and younger sister", "I have an older brother and a younger sister.", ("我", "有", "哥哥", "和", "妹妹"), "answers"),
            ("你的妹妹很可爱。", "your younger sister very cute", "Your younger sister is cute.", ("你", "的", "妹妹", "很", "可爱"), "comments"),
            ("谢谢，她也很聪明。", "thanks, she also very smart", "Thanks, she is smart too.", ("谢谢", "她", "也", "很", "聪明"), "responds"),
            ("大家住在这儿吗？", "everyone lives at here question", "Does everyone live here?", ("大家", "住", "在", "这儿", "吗"), "asks"),
            ("不是，哥哥住在那儿。", "not be, older brother lives there", "No, my older brother lives there.", ("不是", "哥哥", "住", "在", "那儿"), "clarifies"),
        ],
        8: [
            ("你会说中文吗？", "you can speak Chinese question", "Can you speak Chinese?", ("你", "会", "说", "中文", "吗"), "asks ability"),
            ("我会说一点中文。", "I can speak a-little Chinese", "I can speak a little Chinese.", ("我", "会", "说", "一点", "中文"), "answers"),
            ("请你慢一点说。", "please you slow a-little speak", "Please speak a little slowly.", ("请你", "慢", "一点", "说"), "requests"),
            ("可以。", "can", "Sure.", ("可以",), "accepts"),
            ("这个问题你明白吗？", "this question you understand question", "Do you understand this question?", ("这个", "问题", "你", "明白", "吗"), "checks understanding"),
            ("我不懂。", "I not understand", "I don’t understand.", ("我", "不懂"), "answers"),
            ("我可以帮助你。", "I can help you", "I can help you.", ("我", "可以", "帮助", "你"), "offers help"),
            ("谢谢，请告诉我。", "thanks, please tell me", "Thank you, please tell me.", ("谢谢", "请", "告诉", "我"), "accepts help"),
            ("你能用这个电脑吗？", "you can use this computer question", "Can you use this computer?", ("你", "能", "用", "这个", "电脑", "吗"), "asks permission"),
            ("可以，我想练习。", "can, I want practice", "Yes, I want to practice.", ("可以", "我", "想", "练习"), "answers"),
            ("请你再说一下。", "please you say-again a-moment", "Please say it again.", ("请你", "再说", "一下"), "requests repetition"),
            ("好，我再说。", "good, I again-say", "Okay, I’ll say it again.", ("好", "我", "再说"), "confirms"),
        ],
        9: [
            ("你今天舒服吗？", "you today comfortable question", "Do you feel okay today?", ("你", "今天", "舒服", "吗"), "checks state"),
            ("我有一点不舒服。", "I have a-little unwell", "I feel a little unwell.", ("我", "有一点", "不舒服"), "answers"),
            ("你头疼吗？", "you head hurt question", "Does your head hurt?", ("你", "头", "疼", "吗"), "asks detail"),
            ("我头疼。", "my head hurts", "My head hurts.", ("我", "头", "疼"), "answers"),
            ("你需要休息吗？", "you need rest question", "Do you need to rest?", ("你", "需要", "休息", "吗"), "asks need"),
            ("对，我需要睡觉。", "right, I need sleep", "Yes, I need to sleep.", ("我", "需要", "睡觉"), "confirms"),
            ("你担心工作吗？", "you worry work question", "Are you worried about work?", ("你", "担心", "工作", "吗"), "asks worry"),
            ("不，我现在放心。", "no, I now relaxed", "No, I’m relieved now.", ("不", "我", "现在", "放心"), "answers"),
            ("医生告诉你什么？", "doctor tells you what", "What did the doctor tell you?", ("医生", "告诉", "你", "什么"), "asks"),
            ("医生告诉我休息。", "doctor tells me rest", "The doctor told me to rest.", ("医生", "告诉", "我", "休息"), "answers"),
            ("这儿很安静。", "here very quiet", "It’s quiet here.", ("这儿", "很", "安静"), "comments"),
            ("好，我在这儿休息。", "good, I at here rest", "Okay, I’ll rest here.", ("好", "我", "在", "这儿", "休息"), "closes"),
        ],
        10: [
            ("周六你有空吗？", "Saturday you have free-time question", "Are you free on Saturday?", ("周六", "你", "有空", "吗"), "asks availability"),
            ("我周六有空。", "I Saturday have free-time", "I’m free on Saturday.", ("我", "周六", "有空"), "answers"),
            ("我们去咖啡馆好吗？", "we go café okay-question", "Shall we go to the café?", ("我们", "去", "咖啡馆", "好吗"), "invites"),
            ("可以啊，没问题。", "can emphatic, no problem", "Sure, no problem.", ("可以啊", "没问题"), "accepts"),
            ("我们几点见面？", "we what-time meet", "What time shall we meet?", ("我们", "几点", "见面"), "asks time"),
            ("下午见面吧。", "afternoon meet suggestion", "Let’s meet in the afternoon.", ("下午", "见面", "吧"), "suggests time"),
            ("请发地址给我。", "please send address to me", "Please send me the address.", ("请", "发", "地址", "给", "我"), "requests detail"),
            ("我马上发信息。", "I right-away send message", "I’ll send a message right away.", ("我", "马上", "发", "信息"), "confirms"),
            ("你不要迟到。", "you not want be-late", "Don’t be late.", ("你", "不", "要", "迟到"), "reminds"),
            ("我准时到。", "I on-time arrive", "I’ll arrive on time.", ("我", "准时", "到"), "reassures"),
            ("我们一起散步吗？", "we together take-walk question", "Shall we take a walk together?", ("我们", "一起", "散步", "吗"), "extends plan"),
            ("当然，我们也聊天。", "of course, we also chat", "Of course, we’ll chat too.", ("当然", "我们", "也", "聊天"), "accepts"),
        ],
        11: [
            ("你想找谁？", "you want find who", "Who do you want to find?", ("你", "想", "找", "谁"), "asks who"),
            ("我想找王丽。", "I want find Wang Li", "I want to find Wang Li.", ("我", "想", "找", "人"), "answers"),
            ("她在哪里工作？", "she at where work", "Where does she work?", ("她", "在", "哪里", "工作"), "asks where"),
            ("她在公司工作。", "she at company work", "She works at the company.", ("她", "在", "公司", "工作"), "answers"),
            ("你什么时候见面？", "you when meet", "When are you meeting?", ("你", "什么时候", "见面"), "asks when"),
            ("下午见面。", "afternoon meet", "We’re meeting in the afternoon.", ("下午", "见面"), "answers"),
            ("你和她在哪里见面？", "you and she at where meet", "Where are you meeting her?", ("你", "和", "她", "在", "哪里", "见面"), "asks place"),
            ("在咖啡馆见面。", "at café meet", "We’re meeting at the café.", ("在", "咖啡馆", "见面"), "answers"),
            ("哪个咖啡馆？", "which café", "Which café?", ("哪个", "咖啡馆"), "asks which one"),
            ("地址很清楚。", "address very clear", "The address is clear.", ("地址", "很", "清楚"), "answers"),
            ("你怎么去？", "you how go", "How are you going?", ("你", "怎么", "去"), "asks how"),
            ("我走去，不远。", "I walk go, not far", "I’ll walk; it isn’t far.", ("我", "走", "去", "不", "远"), "answers"),
        ],
        12: [
            ("你每天几点起床？", "you every day what-time get-up", "What time do you get up every day?", ("你", "每天", "几点", "起床"), "asks routine"),
            ("我一般早上起床。", "I usually morning get-up", "I usually get up in the morning.", ("我", "一般", "早上", "起床"), "answers"),
            ("起床以后刷牙吗？", "get-up after brush-teeth question", "Do you brush your teeth after getting up?", ("起床", "以后", "刷牙", "吗"), "asks sequence"),
            ("对，我先刷牙。", "right, I first brush-teeth", "Yes, I brush my teeth first.", ("我", "先", "刷牙"), "answers"),
            ("然后吃早饭吗？", "then eat breakfast question", "Then do you eat breakfast?", ("然后", "吃", "早饭", "吗"), "asks sequence"),
            ("对，然后吃早饭。", "right, then eat breakfast", "Yes, then I eat breakfast.", ("然后", "吃", "早饭"), "answers"),
            ("你怎么去上班？", "you how go work", "How do you go to work?", ("你", "怎么", "去", "上班"), "asks commute"),
            ("我走路去公司。", "I walk go company", "I walk to the company.", ("我", "走路", "去", "公司"), "answers"),
            ("你什么时候下班？", "you when get-off-work", "When do you get off work?", ("你", "什么时候", "下班"), "asks time"),
            ("我下午下班，然后回家。", "I afternoon get-off-work, then return home", "I get off work in the afternoon, then go home.", ("我", "下午", "下班", "然后", "回家"), "answers"),
            ("晚上做饭吗？", "evening cook question", "Do you cook in the evening?", ("晚上", "做饭", "吗"), "asks evening"),
            ("有时候做饭，有时候散步。", "sometimes cook, sometimes walk", "Sometimes I cook, sometimes I take a walk.", ("有时候", "做饭", "有时候", "散步"), "answers"),
        ],
        13: [
            ("你怎么去火车站？", "you how go train station", "How are you going to the train station?", ("你", "怎么", "去", "火车站"), "asks transport"),
            ("我想坐地铁。", "I want ride subway", "I want to take the subway.", ("我", "想", "坐", "地铁"), "chooses subway"),
            ("你赶时间吗？", "you rush time question", "Are you in a hurry?", ("你", "赶时间", "吗"), "checks urgency"),
            ("有一点，我不要迟到。", "a little, I do-not want be-late", "A little. I don’t want to be late.", ("有一点", "我", "不", "要", "迟到"), "explains"),
            ("那打车吧。", "then taxi suggestion", "Then let’s take a taxi.", ("那", "打车", "吧"), "suggests taxi"),
            ("但是今天堵车。", "but today traffic-jam", "But there’s traffic today.", ("但是", "今天", "堵车"), "adds problem"),
            ("地铁站远不远？", "subway station far not far", "Is the subway station far?", ("地铁站", "远", "不", "远"), "asks distance"),
            ("不远，一直走。", "not far, straight walk", "Not far. Keep walking straight.", ("不", "远", "一直", "走"), "gives direction"),
            ("在哪个站下车？", "at which station get-off", "Which stop do we get off at?", ("在", "哪个", "站", "下车"), "asks stop"),
            ("在火车站下车。", "at train station get-off", "Get off at the train station.", ("在", "火车站", "下车"), "answers stop"),
            ("需要换车吗？", "need transfer question", "Do we need to transfer?", ("需要", "换车", "吗"), "asks transfer"),
            ("不用换车，没问题。", "not need transfer, no problem", "No transfer needed. No problem.", ("不", "用", "换车", "没问题"), "reassures"),
        ],
        14: [
            ("请问，这件多少钱？", "please ask, this item how-much money", "Excuse me, how much is this?", ("请问", "这件", "多少", "钱"), "asks price"),
            ("这件二十块。", "this item twenty yuan", "This one is twenty yuan.", ("这件", "二十块"), "states price"),
            ("这个太贵了。", "this too expensive", "This is too expensive.", ("这个", "太贵了"), "reacts"),
            ("那件便宜一点。", "that item cheaper a-little", "That one is a little cheaper.", ("那件", "便宜一点"), "offers cheaper item"),
            ("那件是什么颜色？", "that item be what color", "What color is that one?", ("那件", "是", "什么", "颜色"), "asks detail"),
            ("那件是黑色。", "that item be black", "That one is black.", ("那件", "是", "黑色"), "answers detail"),
            ("老板，可以便宜一点吗？", "boss, can cheaper a-little question", "Could it be a little cheaper?", ("老板", "可以便宜一点吗"), "bargains politely"),
            ("可以，今天打折。", "can, today discount", "Yes, it’s on sale today.", ("可以", "今天", "打折"), "accepts discount"),
            ("我想试试那件。", "I want try that item", "I’d like to try that one.", ("我", "想", "试试", "那件"), "asks to try"),
            ("可以，没问题。", "can, no problem", "Sure, no problem.", ("可以", "没问题"), "allows"),
            ("可以手机支付吗？", "can mobile-pay question", "Can I pay by phone?", ("可以", "手机支付", "吗"), "asks payment method"),
            ("可以，请付钱。", "can, please pay", "Yes, please pay.", ("可以", "请", "付钱"), "closes sale"),
        ],
        15: [
            ("周末你想去电影院吗？", "weekend you want go cinema question", "Do you want to go to the cinema this weekend?", ("周末", "你", "想", "去", "电影院", "吗"), "suggests a plan"),
            ("哪个电影？", "which movie", "Which movie?", ("哪个", "电影"), "asks for detail"),
            ("这个电影看起来很好看。", "this movie looks very good-watch", "This movie looks really good.", ("这个", "电影", "看起来", "很", "好看"), "gives opinion"),
            ("我觉得有一点贵。", "I think a-little expensive", "I think it’s a little expensive.", ("我", "觉得", "有一点", "贵"), "raises concern"),
            ("那你更喜欢什么？", "then you more like what", "Then what do you prefer?", ("那", "你", "更", "喜欢", "什么"), "asks preference"),
            ("我更喜欢去咖啡馆。", "I more like go café", "I prefer going to a café.", ("我", "更", "喜欢", "去", "咖啡馆"), "states preference"),
            ("咖啡馆比较便宜，但是可能没意思。", "café relatively cheap but maybe boring", "The café is cheaper, but maybe boring.", ("咖啡馆", "比较", "便宜", "但是", "可能", "没意思"), "softly disagrees"),
            ("不一定，我们可以聊天。", "not necessarily, we can chat", "Not necessarily. We can chat.", ("不一定", "我们", "可以", "聊天"), "repairs disagreement"),
            ("其实我想散步。", "actually I want walk", "Actually, I want to take a walk.", ("其实", "我", "想", "散步"), "adds real preference"),
            ("散步听起来不错。", "walk sounds not-bad", "A walk sounds good.", ("散步", "听起来", "不错"), "accepts part of plan"),
            ("如果电影院很远怎么办？", "if cinema very far how-handle", "What if the cinema is far away?", ("如果", "电影院", "很", "远", "怎么办"), "checks risk"),
            ("那我们先去咖啡馆。", "then we first go café", "Then we’ll go to the café first.", ("那", "我们", "先", "去", "咖啡馆"), "offers fallback"),
            ("然后散步吗？", "then walk question", "Then take a walk?", ("然后", "散步", "吗"), "confirms sequence"),
            ("对，电影以后再说。", "right, movie later say-again", "Yes. We can talk about the movie later.", ("电影", "以后", "再说"), "postpones option"),
            ("这个计划简单，也值得。", "this plan simple also worth", "This plan is simple and worth it.", ("这个", "计划", "简单", "也", "值得"), "approves compromise"),
            ("我同意，周末见面。", "I agree, weekend meet", "I agree. See you this weekend.", ("我", "同意", "周末", "见面"), "closes agreement"),
        ],
        16: [
            ("你几点去机场？", "you what-time go airport", "What time are you going to the airport?", ("你", "几点", "去", "机场"), "asks time"),
            ("我下午去机场。", "I afternoon go airport", "I’m going to the airport in the afternoon.", ("我", "下午", "去", "机场"), "answers time"),
            ("你现在方便吗？", "you now convenient question", "Is now convenient for you?", ("你", "现在", "方便", "吗"), "checks availability"),
            ("现在不方便，因为我有事。", "now not convenient, because I have matter", "Now isn’t convenient, because I have something on.", ("现在", "不", "方便", "因为", "我", "有事"), "explains conflict"),
            ("那我们晚一点见面。", "then we late a-little meet", "Then let’s meet a little later.", ("那", "我们", "晚", "一点", "见面"), "adjusts plan"),
            ("可以，三点见面比较合适。", "can, three o'clock meet relatively suitable", "Okay, meeting at three is better.", ("可以", "三", "点", "见面", "比较", "合适"), "accepts time"),
            ("机场很远，所以不要太晚。", "airport very far, so do-not too late", "The airport is far, so don’t make it too late.", ("机场", "很", "远", "所以", "不", "要", "太", "晚"), "warns"),
            ("我知道，三点就出门。", "I know, three o'clock then go-out", "I know. I’ll leave at three sharp.", ("我", "知道", "三", "点", "就", "出门"), "reassures"),
            ("你想打车还是坐地铁？", "you want taxi or ride subway", "Do you want to take a taxi or the subway?", ("你", "想", "打车", "还是", "坐", "地铁"), "asks transport"),
            ("坐地铁吧，因为今天可能堵车。", "ride subway suggestion, because today maybe traffic jam", "Let’s take the subway, because there may be traffic today.", ("坐", "地铁", "吧", "因为", "今天", "可能", "堵车"), "chooses transport"),
            ("地铁站远不远？", "subway station far not far", "Is the subway station far?", ("地铁站", "远", "不", "远"), "checks distance"),
            ("不远，走路就可以。", "not far, walking then okay", "No, it’s not far. Walking is fine.", ("不", "远", "走路", "就", "可以"), "answers distance"),
            ("你的包准备好了吗？", "your bag prepared good change question", "Is your bag ready?", ("你", "的", "包", "准备", "好", "了", "吗"), "checks readiness"),
            ("准备好了，只是我的外套在房间里面。", "prepared good, only my coat at room inside", "It’s ready, but my jacket is in the room.", ("准备", "好", "了", "只是", "我", "的", "外套", "在", "房间", "里面"), "adds small issue"),
            ("那你先回房间，然后我们就走。", "then you first return room, then we right-away leave", "Then go back to the room first, and then we’ll leave.", ("那", "你", "先", "回", "房间", "然后", "我们", "就", "走"), "sets sequence"),
            ("好，因为机场很重要，所以我不要迟到。", "good, because airport very important, so I do-not want late", "Okay, because the airport is important, I don’t want to be late.", ("好", "因为", "机场", "很", "重要", "所以", "我", "不", "要", "迟到"), "closes with reason"),
        ],
        17: [
            ("你准备好了吗？", "you prepare good completed question", "Are you ready?", ("你", "准备", "好", "了", "吗"), "checks readiness"),
            ("还没，我还没吃完早饭。", "not-yet, I not-yet eat-finish breakfast", "Not yet. I haven’t finished breakfast.", ("还没", "我", "还没", "吃完", "早饭"), "answers not ready"),
            ("那我等你一会儿。", "then I wait you a moment", "Then I’ll wait for you a moment.", ("那", "我", "等", "你", "一会儿"), "offers patience"),
            ("谢谢，我马上吃完。", "thanks, I right-away eat-finish", "Thanks, I’ll finish eating right away.", ("谢谢", "我", "马上", "吃完"), "reassures"),
            ("你收到地址了吗？", "you receive address completed question", "Did you receive the address?", ("你", "收到", "地址", "了", "吗"), "checks address"),
            ("收到了，我刚才看了。", "received completed, I just-now looked completed", "Yes, I got it. I looked at it just now.", ("收到", "了", "我", "刚才", "看", "了"), "confirms address"),
            ("包拿了吗？", "bag take completed question", "Did you take your bag?", ("包", "拿", "了", "吗"), "checks bag"),
            ("拿了，包在门口。", "took completed, bag at doorway", "Yes, I took it. The bag is by the door.", ("拿", "了", "包", "在", "门口"), "confirms bag"),
            ("外套呢？", "coat and", "What about your jacket?", ("外套", "呢"), "checks one item"),
            ("外套已经放在包里面了。", "coat already put at bag inside completed", "The jacket is already in the bag.", ("外套", "已经", "放", "在", "包", "里面", "了"), "confirms item"),
            ("你关门了吗？", "you close door completed question", "Did you close the door?", ("你", "关", "门", "了", "吗"), "checks door"),
            ("还没，我现在关门。", "not-yet, I now close door", "Not yet. I’m closing it now.", ("还没", "我", "现在", "关", "门"), "does final task"),
            ("我们已经晚了吗？", "we already late completed question", "Are we already late?", ("我们", "已经", "晚", "了", "吗"), "checks timing"),
            ("还没，地铁站不远。", "not-yet, subway station not far", "Not yet. The subway station isn’t far.", ("还没", "地铁站", "不", "远"), "reassures timing"),
            ("那我们现在就出门。", "then we now right-away go-out", "Then let’s head out now.", ("那", "我们", "现在", "就", "出门"), "starts leaving"),
            ("好，我准备好了。", "good, I prepare good completed", "Okay, I’m ready.", ("好", "我", "准备", "好", "了"), "closes ready"),
        ],
        18: [
            ("我们后天几点出发？", "we day-after-tomorrow what-time depart", "What time are we setting out the day after tomorrow?", ("我们", "后天", "几点", "出发"), "asks departure time"),
            ("我觉得早一点出发比较好。", "I think early a-little depart relatively good", "I think setting out a little earlier is better.", ("我", "觉得", "早", "一点", "出发", "比较", "好"), "suggests earlier time"),
            ("为什么要提前出发？", "why need ahead-of-time depart", "Why do we need to set out early?", ("为什么", "要", "提前", "出发"), "asks reason"),
            ("因为机场比较远，所以应该提前。", "because airport relatively far, so should ahead-of-time", "Because the airport is relatively far, we should leave early.", ("因为", "机场", "比较", "远", "所以", "应该", "提前"), "gives reason"),
            ("机票买了吗？", "plane ticket buy completed question", "Did you buy the plane ticket?", ("机票", "买", "了", "吗"), "checks ticket"),
            ("买了，我已经收到机票了。", "bought completed, I already receive plane ticket completed", "Yes, I bought it. I’ve already received the ticket.", ("买", "了", "我", "已经", "收到", "机票", "了"), "confirms ticket"),
            ("护照带了吗？", "passport bring completed question", "Did you bring your passport?", ("护照", "带", "了", "吗"), "checks passport"),
            ("护照准备好了，行李也准备好了。", "passport prepare good completed, luggage also prepare good completed", "The passport is ready, and the luggage is ready too.", ("护照", "准备", "好", "了", "行李", "也", "准备", "好", "了"), "confirms luggage"),
            ("行程看完了吗？", "itinerary read-finish completed question", "Did you finish reading the itinerary?", ("行程", "看完", "了", "吗"), "checks itinerary"),
            ("还没，我晚上看完。", "not-yet, I evening read-finish", "Not yet. I’ll finish reading it tonight.", ("还没", "我", "晚上", "看完"), "answers not yet"),
            ("我们住哪个酒店？", "we stay which hotel", "Which hotel are we staying at?", ("我们", "住", "哪个", "酒店"), "asks hotel"),
            ("上海的酒店比较方便。", "Shanghai's hotel relatively convenient", "The hotel in Shanghai is pretty convenient.", ("上海", "的", "酒店", "比较", "方便"), "answers hotel"),
            ("安排会改变吗？", "arrangement will change question", "Will the arrangement change?", ("安排", "会", "改变", "吗"), "checks plan change"),
            ("可能不改变，只是可能推迟一点。", "maybe not change, only maybe postpone a-little", "Maybe not; it might just be delayed a little.", ("可能", "不", "改变", "只是", "可能", "推迟", "一点"), "softens uncertainty"),
            ("那我一定带外套和伞。", "then I definitely bring coat and umbrella", "Then I’ll definitely bring my jacket and umbrella.", ("那", "我", "一定", "带", "外套", "和", "伞"), "commits to items"),
            ("好，我们后天见面，然后一起出发。", "good, we day-after-tomorrow meet, then together depart", "Okay, we’ll meet the day after tomorrow, then set out together.", ("好", "我们", "后天", "见面", "然后", "一起", "出发"), "closes plan"),
        ],
        19: [
            ("你去过中国吗？", "you have-been-to China question", "Have you been to China before?", ("你", "去过", "中国", "吗"), "asks travel experience"),
            ("去过，我去过北京。", "have-been, I have-been-to Beijing", "Yes, I’ve been to Beijing.", ("去过", "我", "去过", "北京"), "answers with place"),
            ("你看过长城吗？", "you have-seen Great Wall question", "Have you seen the Great Wall before?", ("你", "看过", "长城", "吗"), "asks landmark experience"),
            ("还没有，我只看过照片。", "not-yet, I only have-seen photos", "Not yet. I’ve only seen photos.", ("还没有", "我", "只", "看过", "照片"), "answers not yet"),
            ("你吃过火锅吗？", "you have-eaten hotpot question", "Have you eaten hotpot before?", ("你", "吃过", "火锅", "吗"), "asks food experience"),
            ("吃过，真的很好吃。", "have-eaten, really very tasty", "Yes, I have. It’s really tasty.", ("吃过", "真的", "很", "好吃"), "enthusiastic answer"),
            ("韩国菜你试过吗？", "Korean food you have-tried question", "Have you tried Korean food before?", ("韩国", "菜", "你", "试过", "吗"), "asks food experience"),
            ("还没有，但是我试过日本菜。", "not-yet, but I have-tried Japanese food", "Not yet, but I’ve tried Japanese food.", ("还没有", "但是", "我", "试过", "日本", "菜"), "answers with contrast"),
            ("你学过中文吗？", "you have-studied Chinese question", "Have you studied Mandarin before?", ("你", "学过", "中文", "吗"), "asks language experience"),
            ("学过一点，但是我说中文很慢。", "have-studied a-little, but I speak Chinese very slow", "I’ve studied a little, but I speak Mandarin very slowly.", ("学过", "一点", "但是", "我", "说", "中文", "很", "慢"), "answers modestly"),
            ("我从来没学过英文。", "I never have-studied English", "I’ve never studied English before.", ("我", "从来没", "学过", "英文"), "shares own gap"),
            ("没关系，我们可以慢一点说。", "no relation, we can slow a-little speak", "No problem. We can speak a little more slowly.", ("没关系", "我们", "可以", "慢", "一点", "说"), "reassures"),
            ("你用过手机支付吗？", "you have-used mobile payment question", "Have you used mobile payment before?", ("你", "用过", "手机支付", "吗"), "asks payment experience"),
            ("用过，很方便。", "have-used, very convenient", "Yes, I have. It’s very convenient.", ("用过", "很", "方便"), "confirms"),
            ("那你问过酒店安排吗？", "then you have-asked hotel arrangement question", "Then have you asked about the hotel arrangement?", ("那", "你", "问过", "酒店", "安排", "吗"), "checks plan detail"),
            ("问过，酒店说明天可以改变。", "have-asked, hotel says tomorrow can change", "Yes, I asked. The hotel says tomorrow can change.", ("问过", "酒店", "说", "明天", "可以", "改变"), "closes with answer"),
        ],
    }
    return dialogues[lesson]


def _lesson_story_rows(lesson: int) -> tuple[str, str, tuple[str, ...], str, list[tuple[str, str, str, tuple[str, ...]]]]:
    stories = {
        6: ("Planning after class", "Li Ming and Wang Li plan when to meet after class.", ("李明", "王丽"), "学校", [
            ("李明今天在学校。", "Li Ming today at school", "Li Ming is at school today.", ("人", "今天", "在", "学校")),
            ("王丽也在学校。", "Wang Li also at school", "Wang Li is also at school.", ("人", "也", "在", "学校")),
            ("李明下午有空。", "Li Ming afternoon has free-time", "Li Ming is free in the afternoon.", ("人", "下午", "有空")),
            ("王丽下午没空。", "Wang Li afternoon not-free", "Wang Li is not free in the afternoon.", ("人", "下午", "没空")),
            ("王丽晚上有空。", "Wang Li evening has free-time", "Wang Li is free in the evening.", ("人", "晚上", "有空")),
            ("李明问几点见面。", "Li Ming asks what-time meet", "Li Ming asks what time to meet.", ("人", "几点", "见面")),
            ("王丽晚上见面。", "Wang Li evening meet", "Wang Li meets in the evening.", ("人", "晚上", "见面")),
            ("李明和王丽在学校门口见面。", "Li Ming and Wang Li at school entrance meet", "Li Ming and Wang Li meet at the school entrance.", ("人", "和", "人", "在", "学校", "门口", "见面")),
            ("李明先喝水。", "Li Ming first drinks water", "Li Ming drinks water first.", ("人", "先", "喝", "水")),
            ("王丽先吃包子。", "Wang Li first eats bun", "Wang Li eats a bun first.", ("人", "先", "吃", "包子")),
            ("然后李明和王丽去图书馆。", "then Li Ming and Wang Li go library", "Then Li Ming and Wang Li go to the library.", ("然后", "人", "和", "人", "去", "图书馆")),
            ("图书馆很近。", "library very near", "The library is nearby.", ("图书馆", "很", "近")),
            ("李明和王丽走到图书馆。", "Li Ming and Wang Li walk to library", "Li Ming and Wang Li walk to the library.", ("人", "和", "人", "走", "到", "图书馆")),
            ("开始以后，李明不喝茶。", "start after, Li Ming not drink tea", "After it starts, Li Ming does not drink tea.", ("开始", "以后", "人", "不", "喝", "茶")),
            ("结束以后，李明想喝茶。", "finish after, Li Ming wants drink tea", "After it finishes, Li Ming wants tea.", ("结束", "以后", "人", "想", "喝", "茶")),
            ("王丽想喝牛奶。", "Wang Li wants drink milk", "Wang Li wants milk.", ("人", "想", "喝", "牛奶")),
            ("李明和王丽去咖啡店。", "Li Ming and Wang Li go coffee shop", "Li Ming and Wang Li go to the coffee shop.", ("人", "和", "人", "去", "咖啡店")),
            ("咖啡店在那儿。", "coffee shop at there", "The coffee shop is over there.", ("咖啡店", "在", "那儿")),
            ("晚上李明和王丽不忙。", "evening Li Ming and Wang Li not busy", "In the evening, Li Ming and Wang Li are not busy.", ("晚上", "人", "和", "人", "不", "忙")),
            ("这个下午很好。", "this afternoon very good", "This afternoon is good.", ("这个", "下午", "很", "好")),
        ]),
        7: ("A family photo", "Wang Li shows Li Ming a family photo at home.", ("王丽", "李明"), "家", [
            ("王丽在家。", "Wang Li at home", "Wang Li is at home.", ("人", "在", "家")),
            ("李明也在家。", "Li Ming also at home", "Li Ming is also at home.", ("人", "也", "在", "家")),
            ("王丽给李明看照片。", "Wang Li gives Li Ming look photo", "Wang Li shows Li Ming a photo.", ("人", "给", "人", "看", "照片")),
            ("照片里面有妈妈。", "photo inside has mother", "Mum is in the photo.", ("照片", "里面", "有", "妈妈")),
            ("照片里面有爸爸。", "photo inside has father", "Dad is in the photo.", ("照片", "里面", "有", "爸爸")),
            ("妈妈很年轻。", "mother very young", "Mum is young.", ("妈妈", "很", "年轻")),
            ("爸爸很高兴。", "father very glad", "Dad is happy.", ("爸爸", "很", "高兴")),
            ("王丽有一个哥哥。", "Wang Li has one older brother", "Wang Li has an older brother.", ("人", "有", "一", "个", "哥哥")),
            ("哥哥在公司。", "older brother at company", "Her older brother is at the company.", ("哥哥", "在", "公司")),
            ("王丽有一个妹妹。", "Wang Li has one younger sister", "Wang Li has a younger sister.", ("人", "有", "一", "个", "妹妹")),
            ("妹妹很可爱。", "younger sister very cute", "Her younger sister is cute.", ("妹妹", "很", "可爱")),
            ("李明问谁在学校。", "Li Ming asks who at school", "Li Ming asks who is at school.", ("人", "谁", "在", "学校")),
            ("王丽的弟弟在学校。", "Wang Li's younger brother at school", "Wang Li’s younger brother is at school.", ("人", "的", "弟弟", "在", "学校")),
            ("弟弟和同学在一起。", "younger brother and classmate together", "Her younger brother is with a classmate.", ("弟弟", "和", "同学", "在", "一起")),
            ("王丽的家人很好。", "Wang Li's family very good", "Wang Li’s family is very nice.", ("人", "的", "家人", "很", "好")),
            ("李明认识王丽的妈妈。", "Li Ming knows Wang Li's mother", "Li Ming knows Wang Li’s mum.", ("人", "认识", "人", "的", "妈妈")),
            ("李明不认识她的爸爸。", "Li Ming not know her father", "Li Ming doesn’t know her dad.", ("人", "不", "认识", "她", "的", "爸爸")),
            ("大家晚上吃米饭。", "everyone evening eats rice", "Everyone eats rice in the evening.", ("大家", "晚上", "吃", "米饭")),
            ("妈妈请李明喝茶。", "mother invites Li Ming drink tea", "Mum invites Li Ming to drink tea.", ("妈妈", "请", "人", "喝", "茶")),
            ("李明很高兴。", "Li Ming very glad", "Li Ming is very happy.", ("人", "很", "高兴")),
        ]),
        8: ("Help at the library", "A student asks for help using a computer in the library.", ("小王", "王丽"), "图书馆", [
            ("小王在图书馆。", "Xiao Wang at library", "Xiao Wang is at the library.", ("人", "在", "图书馆")),
            ("王丽也在图书馆。", "Wang Li also at library", "Wang Li is also at the library.", ("人", "也", "在", "图书馆")),
            ("他想用电脑。", "he wants use computer", "He wants to use the computer.", ("他", "想", "用", "电脑")),
            ("但是小王不懂这个问题。", "but Xiao Wang not understand this question", "But Xiao Wang doesn’t understand this question.", ("但是", "人", "不懂", "这个", "问题")),
            ("王丽会用电脑。", "Wang Li can use computer", "Wang Li can use the computer.", ("人", "会", "用", "电脑")),
            ("他请王丽帮忙。", "he asks Wang Li help", "He asks Wang Li for help.", ("他", "请", "人", "帮忙")),
            ("王丽可以帮助他。", "Wang Li can help him", "Wang Li can help him.", ("人", "可以", "帮助", "他")),
            ("她慢一点说。", "she slow a-little speaks", "She speaks a little slowly.", ("她", "慢", "一点", "说")),
            ("然后小王认真听。", "then Xiao Wang carefully listens", "Then Xiao Wang listens carefully.", ("然后", "人", "听")),
            ("王丽再说一下。", "Wang Li says-again a moment", "Wang Li says it again.", ("人", "再说", "一下")),
            ("现在小王明白了。", "now Xiao Wang understands", "Now Xiao Wang understands.", ("现在", "人", "明白", "了")),
            ("他会写中文。", "he can write Chinese", "He can write Chinese.", ("他", "会", "写", "中文")),
            ("他也会读英文。", "he also can read English", "He can also read English.", ("他", "也", "会", "读", "英文")),
            ("王丽告诉他问题。", "Wang Li tells him question", "Wang Li tells him the question.", ("人", "告诉", "他", "问题")),
            ("他用手机写中文。", "he uses phone write Chinese", "He uses his phone to write Chinese.", ("他", "用", "手机", "写", "中文")),
            ("这个问题很清楚。", "this question very clear", "This question is clear.", ("这个", "问题", "很", "清楚")),
            ("下午小王想练习中文。", "afternoon Xiao Wang wants practice Chinese", "In the afternoon, Xiao Wang wants to practice Chinese.", ("下午", "人", "想", "练习", "中文")),
            ("王丽也想练习英文。", "Wang Li also wants practice English", "Wang Li also wants to practice English.", ("人", "也", "想", "练习", "英文")),
            ("小王和王丽在图书馆练习。", "Xiao Wang and Wang Li at library practice", "Xiao Wang and Wang Li practice at the library.", ("人", "和", "人", "在", "图书馆", "练习")),
            ("这个下午很好。", "this afternoon very good", "This afternoon is good.", ("这个", "下午", "很", "好")),
        ]),
        9: ("A quiet rest", "Li Ming feels unwell at work and rests at home.", ("李明", "王丽"), "家", [
            ("李明今天在公司。", "Li Ming today at company", "Li Ming is at the company today.", ("人", "今天", "在", "公司")),
            ("公司今天很吵。", "company today very noisy", "The company is noisy today.", ("公司", "今天", "很", "吵")),
            ("李明身体不舒服。", "Li Ming body not comfortable", "Li Ming feels unwell.", ("人", "身体", "不舒服")),
            ("他有一点头疼。", "he has a-little head hurt", "His head hurts a little.", ("他", "有一点", "头", "疼")),
            ("他担心工作。", "he worries work", "He is worried about work.", ("他", "担心", "工作")),
            ("王丽告诉他休息。", "Wang Li tells him rest", "Wang Li tells him to rest.", ("人", "告诉", "他", "休息")),
            ("因为他累，所以他回家。", "because he tired, so he returns home", "Because he is tired, he goes home.", ("因为", "他", "累", "所以", "他", "回", "家")),
            ("家里面很安静。", "home inside very quiet", "Home is quiet.", ("家", "里面", "很", "安静")),
            ("李明需要睡觉。", "Li Ming needs sleep", "Li Ming needs to sleep.", ("人", "需要", "睡觉")),
            ("王丽给他水。", "Wang Li gives him water", "Wang Li gives him water.", ("人", "给", "他", "水")),
            ("她也给他药。", "she also gives him medicine", "She also gives him medicine.", ("她", "也", "给", "他", "药")),
            ("医生说他需要休息。", "doctor says he needs rest", "The doctor says he needs to rest.", ("医生", "说", "他", "需要", "休息")),
            ("李明放心了。", "Li Ming relaxed change", "Li Ming feels relieved.", ("人", "放心", "了")),
            ("他的心情更好。", "his mood more good", "His mood is better.", ("他", "的", "心情", "更", "好")),
            ("晚上他不工作。", "evening he not work", "He does not work in the evening.", ("晚上", "他", "不", "工作")),
            ("他也不学习。", "he also not study", "He also does not study.", ("他", "也", "不", "学习")),
            ("他在家休息。", "he at home rests", "He rests at home.", ("他", "在", "家", "休息")),
            ("王丽照顾他。", "Wang Li looks-after him", "Wang Li looks after him.", ("人", "照顾", "他")),
            ("家人也照顾他。", "family also looks-after him", "His family also looks after him.", ("家人", "也", "照顾", "他")),
            ("明天他会更舒服。", "tomorrow he will more comfortable", "Tomorrow he will feel better.", ("明天", "他", "会", "更", "舒服")),
        ]),
        10: ("A simple Saturday plan", "Two friends plan a relaxed Saturday café date.", ("李明", "王丽"), "咖啡馆", [
            ("李明周六有空。", "Li Ming Saturday free", "Li Ming is free on Saturday.", ("人", "周六", "有空")),
            ("王丽周六也有空。", "Wang Li Saturday also free", "Wang Li is also free on Saturday.", ("人", "周六", "也", "有空")),
            ("他想约王丽。", "he wants invite Wang Li", "He wants to invite Wang Li out.", ("他", "想", "约", "人")),
            ("他发信息给她。", "he sends message to her", "He sends her a message.", ("他", "发", "信息", "给", "她")),
            ("他问去咖啡馆好吗。", "he asks go café okay", "He asks if going to the café is okay.", ("他", "请问", "去", "咖啡馆", "好吗")),
            ("王丽说可以啊。", "Wang Li says sure", "Wang Li says sure.", ("人", "说", "可以啊")),
            ("李明和王丽下午见面。", "Li Ming and Wang Li afternoon meet", "Li Ming and Wang Li meet in the afternoon.", ("人", "和", "人", "下午", "见面")),
            ("他发地址给王丽。", "he sends address to Wang Li", "He sends Wang Li the address.", ("他", "发", "地址", "给", "人")),
            ("王丽准时到。", "Wang Li on-time arrives", "Wang Li arrives on time.", ("人", "准时", "到")),
            ("他也准时到。", "he also on-time arrives", "He also arrives on time.", ("他", "也", "准时", "到")),
            ("咖啡馆很安静。", "café very quiet", "The café is quiet.", ("咖啡馆", "很", "安静")),
            ("李明和王丽一起喝咖啡。", "Li Ming and Wang Li together drink coffee", "Li Ming and Wang Li drink coffee together.", ("人", "和", "人", "一起", "喝", "咖啡")),
            ("王丽准备礼物。", "Wang Li prepares gift", "Wang Li prepares a gift.", ("人", "准备", "礼物")),
            ("他准备花。", "he prepares flowers", "He prepares flowers.", ("他", "准备", "花")),
            ("李明和王丽很高兴。", "Li Ming and Wang Li very happy", "Li Ming and Wang Li are happy.", ("人", "和", "人", "很", "高兴")),
            ("然后李明和王丽去公园。", "then Li Ming and Wang Li go park", "Then Li Ming and Wang Li go to the park.", ("然后", "人", "和", "人", "去", "公园")),
            ("李明和王丽在公园散步。", "Li Ming and Wang Li at park walk", "Li Ming and Wang Li take a walk in the park.", ("人", "和", "人", "在", "公园", "散步")),
            ("李明和王丽散步，也聊天。", "Li Ming and Wang Li walk, also chat", "Li Ming and Wang Li walk and chat.", ("人", "和", "人", "散步", "也", "聊天")),
            ("晚上李明和王丽不去酒吧。", "evening Li Ming and Wang Li not go bar", "Li Ming and Wang Li do not go to the bar in the evening.", ("晚上", "人", "和", "人", "不", "去", "酒吧")),
            ("这个约会很好。", "this date very good", "This date goes well.", ("这个", "约", "会", "很", "好")),
        ]),
        11: ("Asking about a plan", "Li Ming checks the details of a café plan with Wang Li.", ("李明", "王丽"), "咖啡馆", [
            ("李明想知道计划。", "Li Ming wants know plan", "Li Ming wants to know the plan.", ("人", "想", "知道", "计划")),
            ("他想找王丽。", "he wants find Wang Li", "He wants to find Wang Li.", ("他", "想", "找", "人")),
            ("王丽在公司工作。", "Wang Li at company work", "Wang Li works at the company.", ("人", "在", "公司", "工作")),
            ("李明发信息给她。", "Li Ming sends message to her", "Li Ming sends her a message.", ("人", "发", "信息", "给", "她")),
            ("他想知道在哪里见面。", "he wants know at where meet", "He wants to know where to meet.", ("他", "想", "知道", "在", "哪里", "见面")),
            ("王丽回答在咖啡馆。", "Wang Li answers at café", "Wang Li answers: at the café.", ("人", "回答", "在", "咖啡馆")),
            ("他想知道什么时候开始。", "he wants know when start", "He wants to know when it starts.", ("他", "想", "知道", "什么时候", "开始")),
            ("王丽回答下午开始。", "Wang Li answers afternoon start", "Wang Li answers that it starts in the afternoon.", ("人", "回答", "下午", "开始")),
            ("他想知道多久结束。", "he wants know how-long finish", "He wants to know how long until it finishes.", ("他", "想", "知道", "多久", "结束")),
            ("王丽回答一个小时结束。", "Wang Li answers one hour finish", "Wang Li says it finishes in an hour.", ("人", "回答", "一", "个", "小时", "结束")),
            ("他想知道哪个地址。", "he wants know which address", "He wants to know which address.", ("他", "想", "知道", "哪个", "地址")),
            ("王丽发地址给他。", "Wang Li sends address to him", "Wang Li sends him the address.", ("人", "发", "地址", "给", "他")),
            ("地址不远。", "address not far", "The address is not far away.", ("地址", "不", "远")),
            ("李明走到咖啡馆。", "Li Ming walks to café", "Li Ming walks to the café.", ("人", "走", "到", "咖啡馆")),
            ("他记得地址。", "he remembers address", "He remembers the address.", ("他", "记得", "地址")),
            ("但是他忘了什么时候开始。", "but he forgot when start", "But he forgot when it starts.", ("但是", "他", "忘了", "什么时候", "开始")),
            ("他发信息给王丽。", "he sends message to Wang Li", "He sends Wang Li a message.", ("他", "发", "信息", "给", "人")),
            ("王丽回答没问题。", "Wang Li answers no problem", "Wang Li replies, no problem.", ("人", "回答", "没问题")),
            ("李明和王丽开始聊天。", "Li Ming and Wang Li start chatting", "Li Ming and Wang Li start chatting.", ("人", "和", "人", "开始", "聊天")),
            ("这个计划很好。", "this plan very good", "This plan is good.", ("这个", "计划", "很", "好")),
        ]),
        12: ("A normal weekday", "Li Ming and Wang Li move through a simple workday routine.", ("李明", "王丽"), "公司", [
            ("李明每天早上起床。", "Li Ming every day morning gets-up", "Li Ming gets up every morning.", ("人", "每天", "早上", "起床")),
            ("王丽也早上起床。", "Wang Li also morning gets-up", "Wang Li also gets up in the morning.", ("人", "也", "早上", "起床")),
            ("李明先刷牙，然后洗手。", "Li Ming first brushes-teeth, then washes-hands", "Li Ming brushes his teeth first, then washes his hands.", ("人", "先", "刷牙", "然后", "洗手")),
            ("王丽先洗澡，然后刷牙。", "Wang Li first showers, then brushes-teeth", "Wang Li showers first, then brushes her teeth.", ("人", "先", "洗澡", "然后", "刷牙")),
            ("李明吃早饭。", "Li Ming eats breakfast", "Li Ming eats breakfast.", ("人", "吃", "早饭")),
            ("王丽准备早饭。", "Wang Li prepares breakfast", "Wang Li prepares breakfast.", ("人", "准备", "早饭")),
            ("早饭以后，李明出门。", "breakfast after, Li Ming goes-out", "After breakfast, Li Ming goes out.", ("早饭", "以后", "人", "出门")),
            ("然后王丽也出门。", "then Wang Li also goes-out", "Then Wang Li also goes out.", ("然后", "人", "也", "出门")),
            ("李明走路去公司。", "Li Ming walks go company", "Li Ming walks to the company.", ("人", "走路", "去", "公司")),
            ("王丽也去公司。", "Wang Li also goes company", "Wang Li also goes to the company.", ("人", "也", "去", "公司")),
            ("公司不远。", "company not far", "The company is not far.", ("公司", "不", "远")),
            ("上午李明上班。", "morning Li Ming works", "Li Ming works in the morning.", ("上午", "人", "上班")),
            ("上午王丽也上班。", "morning Wang Li also works", "Wang Li also works in the morning.", ("上午", "人", "也", "上班")),
            ("中午李明吃午饭。", "noon Li Ming eats lunch", "Li Ming eats lunch at noon.", ("中午", "人", "吃", "午饭")),
            ("王丽午饭吃面条。", "Wang Li lunch eats noodles", "Wang Li has noodles for lunch.", ("人", "午饭", "吃", "面条")),
            ("下午李明下班。", "afternoon Li Ming gets-off-work", "Li Ming gets off work in the afternoon.", ("下午", "人", "下班")),
            ("王丽下班以后回家。", "Wang Li after-work returns home", "Wang Li goes home after work.", ("人", "下班", "以后", "回家")),
            ("晚上李明做饭。", "evening Li Ming cooks", "Li Ming cooks in the evening.", ("晚上", "人", "做饭")),
            ("晚上她做菜。", "evening she cooks dishes", "She cooks in the evening.", ("晚上", "她", "做菜")),
            ("晚饭以后，李明和王丽散步。", "dinner after, Li Ming and Wang Li walk", "After dinner, Li Ming and Wang Li take a walk.", ("晚饭", "以后", "人", "和", "人", "散步")),
        ]),
        13: ("Wrong station", "Li Ming goes to the wrong station, then repairs the plan with Wang Li.", ("李明", "王丽"), "地铁站", [
            ("李明今天要去火车站。", "Li Ming today wants go train station", "Li Ming needs to go to the train station today.", ("人", "今天", "要", "去", "火车站")),
            ("王丽在火车站等他。", "Wang Li at train station waits him", "Wang Li is waiting for him at the train station.", ("人", "在", "火车站", "等", "他")),
            ("李明出门以前看地图。", "Li Ming before going-out looks map", "Before leaving, Li Ming checks the map.", ("人", "出门", "以前", "看", "地图")),
            ("地图很清楚。", "map very clear", "The map is clear.", ("地图", "很", "清楚")),
            ("他先走到地铁站。", "he first walks to subway station", "He first walks to the subway station.", ("他", "先", "走", "到", "地铁站")),
            ("地铁站很吵。", "subway station very noisy", "The subway station is noisy.", ("地铁站", "很", "吵")),
            ("他买票以后上车。", "he buys ticket after gets-on", "After buying a ticket, he gets on.", ("他", "买", "票", "以后", "上车")),
            ("他坐地铁去火车站。", "he rides subway go train station", "He takes the subway to the train station.", ("他", "坐", "地铁", "去", "火车站")),
            ("但是他下车太早了。", "but he gets-off too early change", "But he gets off too early.", ("但是", "他", "下车", "太", "早", "了")),
            ("这个站不对。", "this station not right", "This is the wrong station.", ("这个", "站", "不对")),
            ("李明有一点担心。", "Li Ming has a little worry", "Li Ming is a little worried.", ("人", "有一点", "担心")),
            ("他发信息给王丽。", "he sends message to Wang Li", "He sends Wang Li a message.", ("他", "发", "信息", "给", "人")),
            ("王丽问他在哪里。", "Wang Li asks him at where", "Wang Li asks where he is.", ("人", "他", "在", "哪里")),
            ("李明回答在地铁站。", "Li Ming answers at subway station", "Li Ming answers that he is at the subway station.", ("人", "回答", "在", "地铁站")),
            ("王丽说不要打车。", "Wang Li says do-not taxi", "Wang Li says not to take a taxi.", ("人", "说", "不", "要", "打车")),
            ("今天堵车，出租车很慢。", "today traffic-jam, taxi very slow", "There’s traffic today, and taxis are slow.", ("今天", "堵车", "出租车", "很", "慢")),
            ("李明需要换车。", "Li Ming needs transfer", "Li Ming needs to transfer.", ("人", "需要", "换车")),
            ("过一会儿，他上车。", "after a moment, he gets-on", "After a little while, he gets on.", ("过", "一会儿", "他", "上车")),
            ("最后他准时到火车站。", "finally he on-time arrives train station", "In the end, he arrives at the train station on time.", ("最后", "他", "准时", "到", "火车站")),
            ("王丽说没问题。", "Wang Li says no problem", "Wang Li says, no problem.", ("人", "说", "没问题")),
        ]),
        14: ("Café payment problem", "Li Ming has a small payment problem before taking the subway with Wang Li.", ("李明", "王丽"), "咖啡馆", [
            ("王丽和李明在咖啡馆。", "Wang Li and Li Ming at café", "Wang Li and Li Ming are at the café.", ("人", "和", "人", "在", "咖啡馆")),
            ("今天王丽和李明赶时间。", "today Wang Li and Li Ming rush time", "Wang Li and Li Ming are in a hurry today.", ("今天", "人", "和", "人", "赶时间")),
            ("他想买一杯咖啡。", "he wants buy one cup coffee", "He wants to buy a coffee.", ("他", "想", "买", "一", "杯", "咖啡")),
            ("服务员说咖啡十块。", "server says coffee ten yuan", "The server says the coffee is ten yuan.", ("服务员", "说", "咖啡", "十块")),
            ("他说这个太贵了。", "he says this too expensive", "He says this is too expensive.", ("他", "说", "这个", "太贵了")),
            ("王丽想买一杯茶。", "Wang Li wants buy one cup tea", "Wang Li wants to buy a cup of tea.", ("人", "想", "买", "一", "杯", "茶")),
            ("茶便宜一点。", "tea cheaper a-little", "The tea is a little cheaper.", ("茶", "便宜一点")),
            ("然后李明问一共多少钱。", "then Li Ming asks altogether how-much money", "Then Li Ming asks how much it is altogether.", ("然后", "人", "一共", "多少", "钱")),
            ("服务员说一共二十块。", "server says altogether twenty yuan", "The server says it’s twenty yuan altogether.", ("服务员", "说", "一共", "二十块")),
            ("所以李明想用手机支付。", "so Li Ming wants use mobile-pay", "So Li Ming wants to pay by phone.", ("所以", "人", "想", "用", "手机支付")),
            ("但是手机支付不可以。", "but mobile-pay cannot", "But mobile payment doesn’t work.", ("但是", "手机支付", "不可以")),
            ("他忘了现金。", "he forgot cash", "He forgot cash.", ("他", "忘了", "现金")),
            ("现在李明有一点担心。", "now Li Ming has a little worry", "Now Li Ming is a little worried.", ("现在", "人", "有一点", "担心")),
            ("王丽说没问题。", "Wang Li says no problem", "Wang Li says, no problem.", ("人", "说", "没问题")),
            ("她用现金付钱。", "she uses cash pay", "She pays with cash.", ("她", "用", "现金", "付钱")),
            ("服务员给她小票。", "server gives her receipt", "The server gives her a receipt.", ("服务员", "给", "她", "小票")),
            ("小票价格很清楚。", "receipt price very clear", "The receipt price is clear.", ("小票", "价格", "很", "清楚")),
            ("王丽付钱以后，李明说谢谢。", "Wang Li pays after, Li Ming says thanks", "After Wang Li pays, Li Ming says thank you.", ("人", "付钱", "以后", "人", "说", "谢谢")),
            ("出门以后，李明和王丽去地铁站。", "go-out after, Li Ming and Wang Li go subway station", "After leaving, Li Ming and Wang Li go to the subway station.", ("出门", "以后", "人", "和", "人", "去", "地铁站")),
            ("最后李明和王丽准时上车。", "finally Li Ming and Wang Li on-time get-on", "In the end, Li Ming and Wang Li get on on time.", ("最后", "人", "和", "人", "准时", "上车")),
        ]),
        15: ("Choosing the better plan", "Li Ming and Wang Li compare a movie, a café, and a walk before choosing a simple weekend plan.", ("李明", "王丽"), "咖啡馆", [
            ("周末李明有空。", "weekend Li Ming has free-time", "Li Ming is free this weekend.", ("周末", "人", "有空")),
            ("王丽周末也有空。", "Wang Li weekend also has free-time", "Wang Li is also free this weekend.", ("人", "周末", "也", "有空")),
            ("李明想去电影院。", "Li Ming wants go cinema", "Li Ming wants to go to the cinema.", ("人", "想", "去", "电影院")),
            ("他觉得这个电影很好看。", "he thinks this movie very good-watch", "He thinks this movie looks really good.", ("他", "觉得", "这个", "电影", "很", "好看")),
            ("王丽感觉电影有一点贵。", "Wang Li feels movie a-little expensive", "Wang Li feels the movie is a little expensive.", ("人", "感觉", "电影", "有一点", "贵")),
            ("她觉得咖啡馆比较便宜。", "she thinks café relatively cheap", "She thinks the café is cheaper.", ("她", "觉得", "咖啡馆", "比较", "便宜")),
            ("李明反对这个计划。", "Li Ming opposes this plan", "Li Ming disagrees with this plan.", ("人", "反对", "这个", "计划")),
            ("他觉得咖啡馆可能没意思。", "he thinks café maybe boring", "He thinks the café might be boring.", ("他", "觉得", "咖啡馆", "可能", "没意思")),
            ("王丽说不一定。", "Wang Li says not necessarily", "Wang Li says, not necessarily.", ("人", "说", "不一定")),
            ("她喜欢在咖啡馆聊天。", "she likes at café chat", "She likes chatting at cafés.", ("她", "喜欢", "在", "咖啡馆", "聊天")),
            ("李明其实想散步。", "Li Ming actually wants walk", "Li Ming actually wants to take a walk.", ("人", "其实", "想", "散步")),
            ("王丽觉得散步听起来不错。", "Wang Li thinks walking sounds not-bad", "Wang Li thinks a walk sounds good.", ("人", "觉得", "散步", "听起来", "不错")),
            ("但是电影院比较远。", "but cinema relatively far", "But the cinema is relatively far.", ("但是", "电影院", "比较", "远")),
            ("坐地铁去电影院不难。", "ride subway go cinema not difficult", "Taking the subway to the cinema is not hard.", ("坐", "地铁", "去", "电影院", "不", "难")),
            ("但是这个计划有一点复杂。", "but this plan a-little complicated", "But this plan is a little complicated.", ("但是", "这个", "计划", "有一点", "复杂")),
            ("王丽喜欢简单的计划。", "Wang Li likes simple plan", "Wang Li likes simple plans.", ("人", "喜欢", "简单", "的", "计划")),
            ("最后李明和王丽决定先去咖啡馆。", "finally Li Ming and Wang Li decide first go café", "In the end, Li Ming and Wang Li decide to go to the café first.", ("最后", "人", "和", "人", "决定", "先", "去", "咖啡馆")),
            ("咖啡馆以后，李明和王丽一起散步。", "café after, Li Ming and Wang Li together walk", "After the café, Li Ming and Wang Li take a walk together.", ("咖啡馆", "以后", "人", "和", "人", "一起", "散步")),
            ("电影以后再说。", "movie later say-again", "They can talk about the movie later.", ("电影", "以后", "再说")),
            ("这个周末计划简单，也值得。", "this weekend plan simple also worth", "This weekend plan is simple and worth it.", ("这个", "周末", "计划", "简单", "也", "值得")),
        ]),
        16: ("The forgotten key", "Wang Li checks her hotel room before leaving for the airport, then has to solve a small key problem.", ("王丽",), "旅馆", [
            ("王丽今天在旅馆。", "Wang Li today at hotel", "Wang Li is at the hotel today.", ("人", "今天", "在", "旅馆")),
            ("她下午要去机场。", "she afternoon needs go airport", "She needs to go to the airport in the afternoon.", ("她", "下午", "要", "去", "机场")),
            ("因为这件事很重要，所以她有一点急。", "because this matter very important, so she a-little hurried", "Because this is important, she is a bit rushed.", ("因为", "这件", "事", "很", "重要", "所以", "她", "有一点", "急")),
            ("她的包在房间里面。", "her bag at room inside", "Her bag is in the room.", ("她", "的", "包", "在", "房间", "里面")),
            ("伞和外套在包里面。", "umbrella and coat at bag inside", "Her umbrella and jacket are in the bag.", ("伞", "和", "外套", "在", "包", "里面")),
            ("杯子在桌子前面。", "cup at table front", "The cup is in front of the table.", ("杯子", "在", "桌子", "前面")),
            ("厨房里面有水果。", "kitchen inside has fruit", "There is fruit in the kitchen.", ("厨房", "里面", "有", "水果")),
            ("王丽只吃一点水果。", "Wang Li only eats a-little fruit", "Wang Li only eats a little fruit.", ("人", "只", "吃", "一点", "水果")),
            ("因为她赶时间，所以她不做菜。", "because she rushes time, so she not cook dishes", "Because she is in a hurry, she doesn’t cook.", ("因为", "她", "赶时间", "所以", "她", "不", "做菜")),
            ("她看一下包，然后就出门。", "she looks a-moment bag, then right-away goes out", "She checks her bag, then heads out.", ("她", "看", "一下", "包", "然后", "就", "出门")),
            ("到门口以后，她才知道钥匙不在包里面。", "arrive entrance after, she only-then knows key not at bag inside", "When she reaches the door, she realizes the key is not in her bag.", ("到", "门口", "以后", "她", "才", "知道", "钥匙", "不", "在", "包", "里面")),
            ("因为钥匙不在包里面，所以这件事有一点麻烦。", "because key not at bag inside, so this matter a-little troublesome", "Because the key isn’t in the bag, this is a bit of a hassle.", ("因为", "钥匙", "不", "在", "包", "里面", "所以", "这件", "事", "有一点", "麻烦")),
            ("王丽回房间找钥匙。", "Wang Li returns room look-for key", "Wang Li goes back to the room to look for the key.", ("人", "回", "房间", "找", "钥匙")),
            ("钥匙不在桌子前面。", "key not at table front", "The key is not in front of the table.", ("钥匙", "不", "在", "桌子", "前面")),
            ("钥匙也不在椅子前面。", "key also not at chair front", "The key is not in front of the chair either.", ("钥匙", "也", "不", "在", "椅子", "前面")),
            ("她现在更急了。", "she now more hurried change", "Now she is even more rushed.", ("她", "现在", "更", "急", "了")),
            ("最后，她在厨房里面找到钥匙。", "finally, she at kitchen inside finds key", "Finally, she finds the key in the kitchen.", ("最后", "她", "在", "厨房", "里面", "找", "到", "钥匙")),
            ("钥匙在水果前面。", "key at fruit front", "The key is in front of the fruit.", ("钥匙", "在", "水果", "前面")),
            ("王丽找到钥匙以后，就去机场。", "Wang Li finds key after, then right-away goes airport", "After Wang Li finds the key, she goes straight to the airport.", ("人", "找", "到", "钥匙", "以后", "就", "去", "机场")),
            ("因为旅馆很方便，所以她不迟到。", "because hotel very convenient, so she not late", "Because the hotel is convenient, she is not late.", ("因为", "旅馆", "很", "方便", "所以", "她", "不", "迟到")),
        ]),
        17: ("The missing bag", "Li Ming and Wang Li leave a café, then Li Ming realizes his bag is missing and retraces what happened.", ("李明", "王丽"), "咖啡馆", [
            ("昨天李明和王丽在咖啡馆。", "yesterday Li Ming and Wang Li at café", "Yesterday Li Ming and Wang Li were at the café.", ("昨天", "人", "和", "人", "在", "咖啡馆")),
            ("两个人已经喝完咖啡了。", "two people already drink-finish coffee completed", "The two of them had already finished their coffee.", ("两", "个", "人", "已经", "喝完", "咖啡", "了")),
            ("王丽也吃完水果了。", "Wang Li also eat-finish fruit completed", "Wang Li had also finished the fruit.", ("人", "也", "吃完", "水果", "了")),
            ("李明看完信息以后，就准备出门。", "Li Ming read-finish message after, then prepared go-out", "After Li Ming finished reading the message, he got ready to leave.", ("人", "看完", "信息", "以后", "就", "准备", "出门")),
            ("王丽已经收到地址了。", "Wang Li already receive address completed", "Wang Li had already received the address.", ("人", "已经", "收到", "地址", "了")),
            ("后来李明和王丽要去机场。", "later Li Ming and Wang Li need go airport", "Later, Li Ming and Wang Li needed to go to the airport.", ("后来", "人", "和", "人", "要", "去", "机场")),
            ("到门口以后，李明发现包不在这儿。", "arrive doorway after, Li Ming discover bag not at here", "When they got to the door, Li Ming realized the bag was not there.", ("到", "门口", "以后", "人", "发现", "包", "不", "在", "这儿")),
            ("这件事发生很快。", "this matter happened very fast", "It happened very quickly.", ("这件", "事", "发生", "很", "快")),
            ("李明刚才拿过包。", "Li Ming just-now took-before bag", "Li Ming had just picked up the bag.", ("人", "刚才", "拿", "过", "包")),
            ("他也刚才开过门。", "he also just-now opened-before door", "He had also just opened the door.", ("他", "也", "刚才", "开", "过", "门")),
            ("但是包现在不在门口。", "but bag now not at doorway", "But now the bag was not by the door.", ("但是", "包", "现在", "不", "在", "门口")),
            ("王丽问他上次放在哪儿。", "Wang Li asks him last-time put at where", "Wang Li asked where he had put it last time.", ("人", "他", "上次", "放", "在", "哪儿")),
            ("李明说包放在椅子前面了。", "Li Ming says bag put at chair front completed", "Li Ming said he had put the bag in front of the chair.", ("人", "说", "包", "放", "在", "椅子", "前面", "了")),
            ("李明和王丽回到咖啡馆里面找包。", "Li Ming and Wang Li return arrive café inside look-for bag", "Li Ming and Wang Li went back inside the café to look for the bag.", ("人", "和", "人", "回", "到", "咖啡馆", "里面", "找", "包")),
            ("包不在椅子前面。", "bag not at chair front", "The bag was not in front of the chair.", ("包", "不", "在", "椅子", "前面")),
            ("李明发现杯子在桌子前面。", "Li Ming discovers cup at table front", "Li Ming noticed the cup in front of the table.", ("人", "发现", "杯子", "在", "桌子", "前面")),
            ("包就在桌子后面。", "bag exactly at table behind", "The bag was right behind the table.", ("包", "就", "在", "桌子", "后面")),
            ("李明已经找到了包。", "Li Ming already find-arrive completed bag", "Li Ming had found the bag.", ("人", "已经", "找", "到", "了", "包")),
            ("王丽关门以后，两个人就走了。", "Wang Li close door after, two people then left completed", "After Wang Li closed the door, the two of them left.", ("人", "关", "门", "以后", "两", "个", "人", "就", "走", "了")),
            ("这次两个人不迟到。", "this-time two people not late", "This time, the two of them are not late.", ("这次", "两", "个", "人", "不", "迟到")),
        ]),
        18: ("The postponed Shanghai plan", "Wang Li changes a Shanghai travel plan after something important comes up.", ("王丽", "李明"), "上海", [
            ("王丽下周打算去上海。", "Wang Li next week plans go Shanghai", "Wang Li plans to go to Shanghai next week.", ("人", "下周", "打算", "去", "上海")),
            ("她已经买了机票。", "she already bought plane ticket", "She has already bought the plane ticket.", ("她", "已经", "买", "了", "机票")),
            ("她也已经看完行程了。", "she also already read-finish itinerary completed", "She has also already finished reading the itinerary.", ("她", "也", "已经", "看完", "行程", "了")),
            ("这个行程很简单。", "this itinerary very simple", "This itinerary is simple.", ("这个", "行程", "很", "简单")),
            ("王丽希望住在上海的酒店。", "Wang Li hopes stay at Shanghai hotel", "Wang Li hopes to stay at a hotel in Shanghai.", ("人", "希望", "住", "在", "上海", "的", "酒店")),
            ("王丽已经收到酒店安排。", "Wang Li already receive hotel arrangement", "Wang Li has already received the hotel arrangement.", ("人", "已经", "收到", "酒店", "安排")),
            ("后天她要带行李去机场。", "day-after-tomorrow she needs bring luggage go airport", "The day after tomorrow, she needs to bring her luggage to the airport.", ("后天", "她", "要", "带", "行李", "去", "机场")),
            ("但是今天她有事。", "but today she has matter", "But today she has something on.", ("但是", "今天", "她", "有事")),
            ("因为这件事很重要，所以她要改变计划。", "because this matter very important, so she needs change plan", "Because this matter is important, she needs to change the plan.", ("因为", "这件", "事", "很", "重要", "所以", "她", "要", "改变", "计划")),
            ("她打算推迟旅行。", "she plans postpone travel", "She plans to postpone the trip.", ("她", "打算", "推迟", "旅行")),
            ("她给李明发信息。", "she gives Li Ming send message", "She sends Li Ming a message.", ("她", "给", "人", "发", "信息")),
            ("李明收到信息以后，觉得没问题。", "Li Ming receive message after, thinks no problem", "After Li Ming receives the message, he thinks it is no problem.", ("人", "收到", "信息", "以后", "觉得", "没问题")),
            ("王丽说下周不方便。", "Wang Li says next week not convenient", "Wang Li says next week is not convenient.", ("人", "说", "下周", "不", "方便")),
            ("她希望下个月再出发。", "she hopes next month again depart", "She hopes to set out next month instead.", ("她", "希望", "下个月", "再", "出发")),
            ("李明觉得这个安排比较合适。", "Li Ming thinks this arrangement relatively suitable", "Li Ming thinks this arrangement is a better fit.", ("人", "觉得", "这个", "安排", "比较", "合适")),
            ("王丽还没改变行程。", "Wang Li not-yet change itinerary", "Wang Li has not changed the itinerary yet.", ("人", "还没", "改变", "行程")),
            ("她会提前告诉酒店。", "she will ahead-of-time tell hotel", "She will tell the hotel in advance.", ("她", "会", "提前", "告诉", "酒店")),
            ("下个月她一定带护照和行李。", "next month she definitely bring passport and luggage", "Next month, she will definitely bring her passport and luggage.", ("下个月", "她", "一定", "带", "护照", "和", "行李")),
            ("她希望这次旅行不麻烦。", "she hopes this-time trip not troublesome", "She hopes this trip will not be troublesome.", ("她", "希望", "这次", "旅行", "不", "麻烦")),
            ("计划推迟了，但是王丽不急。", "plan postponed completed, but Wang Li not rushed", "The plan has been postponed, but Wang Li is not in a hurry.", ("计划", "推迟", "了", "但是", "人", "不", "急")),
        ]),
        19: ("Remembering China and France", "Li Ming and Wang Li compare travel and food experiences while thinking about a later trip.", ("李明", "王丽"), "咖啡馆", [
            ("李明和王丽在咖啡馆。", "Li Ming and Wang Li at café", "Li Ming and Wang Li are at the café.", ("人", "和", "人", "在", "咖啡馆")),
            ("两个人开始聊天。", "two people start chat", "The two of them start chatting.", ("两", "个", "人", "开始", "聊天")),
            ("李明去过法国。", "Li Ming has-been-to France", "Li Ming has been to France before.", ("人", "去过", "法国")),
            ("他也去过日本。", "he also has-been-to Japan", "He has also been to Japan.", ("他", "也", "去过", "日本")),
            ("王丽从来没去过法国。", "Wang Li never has-been-to France", "Wang Li has never been to France.", ("人", "从来没", "去过", "法国")),
            ("她去过北京。", "she has-been-to Beijing", "She has been to Beijing before.", ("她", "去过", "北京")),
            ("王丽看过长城的照片。", "Wang Li has-seen Great Wall photos", "Wang Li has seen photos of the Great Wall.", ("人", "看过", "长城", "的", "照片")),
            ("但是她还没有看过长城。", "but she not-yet has-seen Great Wall", "But she still has not seen the Great Wall.", ("但是", "她", "还没有", "看过", "长城")),
            ("李明吃过火锅。", "Li Ming has-eaten hotpot", "Li Ming has eaten hotpot before.", ("人", "吃过", "火锅")),
            ("王丽也吃过火锅。", "Wang Li also has-eaten hotpot", "Wang Li has eaten hotpot too.", ("人", "也", "吃过", "火锅")),
            ("韩国菜王丽从来没试过。", "Korean food Wang Li never has-tried", "Wang Li has never tried Korean food.", ("韩国", "菜", "人", "从来没", "试过")),
            ("日本菜李明试过一次。", "Japanese food Li Ming has-tried once", "Li Ming has tried Japanese food once.", ("日本", "菜", "人", "试过", "一次")),
            ("李明坐过地铁，也坐过火车。", "Li Ming has-ridden subway, also has-ridden train", "Li Ming has taken the subway and also taken a train.", ("人", "坐过", "地铁", "也", "坐过", "火车")),
            ("王丽住过上海的酒店。", "Wang Li has-stayed Shanghai hotel", "Wang Li has stayed at a hotel in Shanghai before.", ("人", "住过", "上海", "的", "酒店")),
            ("她用过手机支付。", "she has-used mobile payment", "She has used mobile payment before.", ("她", "用过", "手机支付")),
            ("李明听过这个名字。", "Li Ming has-heard this name", "Li Ming has heard this name before.", ("人", "听过", "这个", "名字")),
            ("他问过老师。", "he has-asked teacher", "He has asked a teacher before.", ("他", "问过", "老师")),
            ("老师说这个国家很有意思。", "teacher says this country very interesting", "The teacher says this country is interesting.", ("老师", "说", "这个", "国家", "很", "有意思")),
            ("王丽希望下个月去韩国。", "Wang Li hopes next month go Korea", "Wang Li hopes to go to South Korea next month.", ("人", "希望", "下个月", "去", "韩国")),
            ("李明说这次旅行听起来不错。", "Li Ming says this-time travel sounds not-bad", "Li Ming says this trip sounds good.", ("人", "说", "这次", "旅行", "听起来", "不错")),
        ]),
    }
    return stories[lesson]


def generate_lessons(
    limit: int,
    *,
    approved_for_six: bool = False,
    approved_for_ten: bool = False,
    approved_for_eleven: bool = False,
    approved_for_twelve: bool = False,
    approved_for_thirteen: bool = False,
    approved_for_fourteen: bool = False,
    approved_for_fifteen: bool = False,
    approved_for_sixteen: bool = False,
    approved_for_seventeen: bool = False,
    approved_for_eighteen: bool = False,
    approved_for_nineteen: bool = False,
    lesson_sixteen_preview: bool = False,
    lesson_seventeen_preview: bool = False,
    lesson_eighteen_preview: bool = False,
    lesson_nineteen_preview: bool = False,
) -> tuple[Lesson, ...]:
    if limit not in {3, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19}:
        raise ValueError("The staged pipeline supports only Lessons 1–3, Lessons 1–6, Lessons 1–10, Lessons 1–11, Lessons 1–12, Lessons 1–13, Lessons 1–14, Lessons 1–15, Lesson 16, Lesson 17, Lesson 18 review content, or Lesson 19 review content.")
    if limit == 6 and not approved_for_six:
        raise PermissionError(
            "Lessons 1–6 require explicit manual approval. Re-run with approved_for_six=True."
        )
    if limit == 10 and not approved_for_ten:
        raise PermissionError(
            "Lessons 1–10 require explicit manual approval. Re-run with approved_for_ten=True."
        )
    if limit == 11 and not (approved_for_ten and approved_for_eleven):
        raise PermissionError(
            "Lessons 1–11 require explicit manual approval. Re-run with approved_for_ten=True and approved_for_eleven=True."
        )
    if limit == 12 and not (approved_for_ten and approved_for_eleven and approved_for_twelve):
        raise PermissionError(
            "Lessons 1–12 require explicit manual approval. Re-run with approved_for_ten=True, approved_for_eleven=True, and approved_for_twelve=True."
        )
    if limit == 13 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen):
        raise PermissionError(
            "Lessons 1–13 require explicit manual approval. Re-run with approved_for_ten=True, approved_for_eleven=True, approved_for_twelve=True, and approved_for_thirteen=True."
        )
    if limit == 14 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen):
        raise PermissionError(
            "Lessons 1–14 require explicit manual approval. Re-run with approved_for_ten=True, approved_for_eleven=True, approved_for_twelve=True, approved_for_thirteen=True, and approved_for_fourteen=True."
        )
    if limit == 15 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen and approved_for_fifteen):
        raise PermissionError(
            "Lessons 1–15 require explicit manual approval. Re-run with approved_for_ten=True, approved_for_eleven=True, approved_for_twelve=True, approved_for_thirteen=True, approved_for_fourteen=True, and approved_for_fifteen=True."
        )
    if limit == 16 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen and approved_for_fifteen and approved_for_sixteen and lesson_sixteen_preview):
        raise PermissionError(
            "Lesson 16 preview requires explicit manual approval and lesson_sixteen_preview=True. Re-run with approvals through approved_for_sixteen=True and lesson_sixteen_preview=True."
        )
    if limit == 17 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen and approved_for_fifteen and approved_for_sixteen and approved_for_seventeen and lesson_sixteen_preview and lesson_seventeen_preview):
        raise PermissionError(
            "Lesson 17 preview requires explicit manual approval and lesson_seventeen_preview=True. Re-run with approvals through approved_for_seventeen=True and lesson_seventeen_preview=True."
        )
    if limit == 18 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen and approved_for_fifteen and approved_for_sixteen and approved_for_seventeen and approved_for_eighteen and lesson_sixteen_preview and lesson_seventeen_preview and lesson_eighteen_preview):
        raise PermissionError(
            "Lesson 18 review content requires explicit manual approval and lesson_eighteen_preview=True. Re-run with approvals through approved_for_eighteen=True and lesson_eighteen_preview=True."
        )
    if limit == 19 and not (approved_for_ten and approved_for_eleven and approved_for_twelve and approved_for_thirteen and approved_for_fourteen and approved_for_fifteen and approved_for_sixteen and approved_for_seventeen and approved_for_eighteen and approved_for_nineteen and lesson_sixteen_preview and lesson_seventeen_preview and lesson_eighteen_preview and lesson_nineteen_preview):
        raise PermissionError(
            "Lesson 19 review content requires explicit manual approval and lesson_nineteen_preview=True. Re-run with approvals through approved_for_nineteen=True and lesson_nineteen_preview=True."
        )
    builders = {
        1: _lesson_one_rows,
        2: _lesson_two_rows,
        3: _lesson_three_rows,
        4: _lesson_four_rows,
        5: _lesson_five_rows,
        6: _lesson_six_rows,
        7: _lesson_seven_rows,
        8: _lesson_eight_rows,
        9: _lesson_nine_rows,
        10: _lesson_ten_rows,
        11: _lesson_eleven_rows,
        12: _lesson_twelve_rows,
        13: _lesson_thirteen_rows,
        14: _lesson_fourteen_rows,
        15: _lesson_fifteen_rows,
        16: _lesson_sixteen_rows,
        17: _lesson_seventeen_rows,
        18: _lesson_eighteen_rows,
        19: _lesson_nineteen_rows,
    }
    objectives = {item.lesson: item for item in load_lesson_objectives(limit)}
    lessons: list[Lesson] = []
    for lesson_number in range(1, limit + 1):
        builder = builders[lesson_number]
        objective = objectives[lesson_number]
        rows = builder()
        sentences = tuple(
            _line(lesson_number, index, chinese, literal, natural, refs, objective)
            for index, (chinese, literal, natural, refs) in enumerate(rows, 1)
        )
        dialogue = ()
        story = None
        if lesson_number >= 6:
            dialogue = build_dialogue(lesson_number, objective, _lesson_dialogue_rows(lesson_number))
            title, situation, actors, location, story_rows = _lesson_story_rows(lesson_number)
            story = build_story(lesson_number, objective, title, situation, actors, location, story_rows)
        lessons.append(
            Lesson(
                number=lesson_number,
                title=objective.title,
                communicative_goal=objective.communicative_goal,
                vocabulary_focus=objective.vocabulary_focus,
                grammar_focus=objective.grammar_focus,
                dialogue_focus=objective.dialogue_focus,
                story_context=objective.story_context,
                pronunciation_focus=objective.pronunciation_focus,
                notes=objective.notes,
                vocabulary=VOCABULARY[lesson_number],
                sentences=sentences,
                dialogue=dialogue,
                story=story,
            )
        )
    return tuple(lessons)


def build_dialogue(
    lesson: int,
    objective: LessonObjective,
    rows: Iterable[tuple[str, str, str, tuple[str, ...], str]],
) -> tuple[Line, ...]:
    return tuple(
        _line(
            lesson,
            index,
            chinese,
            literal,
            natural,
            refs,
            objective,
            line_type="dialogue",
            speaker="A" if index % 2 else "B",
            conversation_move=move,
        )
        for index, (chinese, literal, natural, refs, move) in enumerate(rows, 1)
    )


def build_story(
    lesson: int,
    objective: LessonObjective,
    title: str,
    situation: str,
    actors: tuple[str, ...],
    location: str,
    rows: Iterable[tuple[str, str, str, tuple[str, ...]]],
) -> Story:
    return Story(
        title=title,
        situation=situation,
        actors=actors,
        location=location,
        lines=tuple(
            _line(
                lesson,
                index,
                chinese,
                literal,
                natural,
                refs,
                objective,
                line_type="story",
            )
            for index, (chinese, literal, natural, refs) in enumerate(rows, 1)
        ),
    )


def generate_preview_lessons() -> tuple[Lesson, ...]:
    return generate_lessons(3)
