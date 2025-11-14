#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日本汉字练习PDF生成器 - 使用词汇数据库
每页10行×3列=30个词
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
import os
import json
import random
from datetime import datetime


# 日本小学各年级汉字数据（来源：文部科学省）
GRADE_KANJI = {
    1: "一右雨円王音下火花貝学気九休玉金空月犬見五口校左三山子四糸字耳七車手十出女小上森人水正生青夕石赤千川先早草足村大男竹中虫町天田土二日入年白八百文木本名目立力林六",
    2: "引羽雲園遠何科夏家歌画回会海絵外角楽活間丸岩顔汽記帰弓牛魚京強教近兄形計元言原戸古午後語工公広交光考行高黄合谷国黒今才細作算止市矢姉思紙寺自時室社弱首秋週春書少場色食心新親図数西声星晴切雪船線前組走多太体台地池知茶昼長鳥朝直通弟店点電刀冬当東答頭同道読内南肉馬売買麦半番父風分聞米歩母方北毎妹万明鳴毛門夜野友用曜来里理話",
    3: "悪安暗医委意育員院飲運泳駅央横屋温化荷界開階寒感漢館岸起期客究急級宮球去橋業曲局銀区苦具君係軽血決研県庫湖向幸港号根祭皿仕死使始指歯詩次事持式実写者主守取酒受州拾終習集住重宿所暑助昭消商章勝乗植申身神真深進世整昔全相送想息速族他打対待代第題炭短談着注柱丁帳調追定庭笛鉄転都度投豆島湯登等動童農波配倍箱畑発反坂板皮悲美鼻筆氷表秒病品負部服福物平返勉放味命面問役薬由油有遊予羊洋葉陽様落流旅両緑礼列練路和",
    4: "愛案以衣位囲胃印英栄塩億加果貨課芽改械害街各覚完官管関観願希季紀喜旗器機議求泣救給挙漁共協鏡競極訓軍郡径型景芸欠結建健験固功好候航康告差菜最材昨札刷殺察参産散残士氏史司試児治辞失借種周祝順初松笑唱焼象照賞臣信成省清静席積折節説浅戦選然争倉巣束側続卒孫帯隊達単置仲貯兆腸低底停的典伝徒努灯堂働特得毒熱念敗梅博飯飛費必票標不夫付府副粉兵別辺変便包法望牧末満未脈民無約勇要養浴利陸良料量輪類令冷例歴連老労録",
    5: "圧移因永営衛易益液演応往桜恩可仮価河過賀快解格確額刊幹慣眼基寄規技義逆久旧居許境均禁句群経潔件券険検限現減故個護効厚耕鉱構興講混査再災妻採際在財罪雑酸賛支志枝師資飼示似識質舎謝授修述術準序招承証条状常情織職制性政勢精製税責績接設舌絶銭祖素総造像増則測属率損退貸態団断築張提程適敵統銅導徳独任燃能破犯判版比肥非備俵評貧布婦富武復複仏編弁保墓報豊防貿暴務夢迷綿輸余預容略留",
    6: "異遺域宇映延沿我灰拡革閣割株干巻看簡危机揮貴疑吸供胸郷勤筋系敬警劇激穴絹権憲源厳己呼誤后孝皇紅降鋼刻穀骨困砂座済裁策冊蚕至私姿視詞誌磁射捨尺若樹収宗就衆従縦縮熟純処署諸除将傷障城蒸針仁垂推寸盛聖誠宣専泉洗染善奏窓創装層操蔵臓存尊宅担探誕段暖値宙忠著庁頂潮賃痛展討党糖届難乳認納脳派拝背肺俳班晩否批秘腹奮並陛閉片補暮宝訪亡忘棒枚幕密盟模訳郵優幼欲翌乱卵覧裏律臨朗論",
}


class KanjiGradeChecker:
    """汉字年级检查器"""

    def __init__(self):
        # 创建汉字到年级的映射
        self.kanji_to_grade = {}
        for grade, kanjis in GRADE_KANJI.items():
            for kanji in kanjis:
                self.kanji_to_grade[kanji] = grade

    def get_grade(self, kanji):
        """获取汉字所属年级，如果不在小学范围返回7"""
        return self.kanji_to_grade.get(kanji, 7)

    def is_kanji(self, char):
        """判断字符是否为汉字"""
        return char in self.kanji_to_grade

    def process_word_for_display(self, word, target_kanji, target_grade):
        """
        处理词汇用于显示
        target_kanji: 本次练习的目标汉字
        target_grade: 目标年级
        返回：(display_text, answer_text)
        """
        display_parts = []
        for char in word:
            if char == target_kanji:
                # 目标汉字留空
                display_parts.append("　")
            elif not self.is_kanji(char):
                # 非汉字字符（平假名、片假名等）直接显示
                display_parts.append(char)
            elif self.get_grade(char) > target_grade:
                # 超纲的汉字填充显示
                display_parts.append(char)
            else:
                # 在学习范围内的汉字留空
                display_parts.append("　")

        return "".join(display_parts), word


def load_vocabulary_data(grade):
    """加载指定年级的词汇数据"""
    filename = f"grade{grade}_vocabulary.json"
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"错误：找不到文件 {filename}")
        print(f"请确保 {filename} 文件在当前目录下")
        return None


def load_all_vocabulary_data():
    """加载所有年级的词汇数据，合并成一个字典"""
    all_vocab = {}
    for grade in range(1, 7):
        vocab_data = load_vocabulary_data(grade)
        if vocab_data:
            all_vocab.update(vocab_data)
        else:
            print(f"警告：无法加载{grade}年级数据")
    return all_vocab


def get_practice_words(vocab_data, kanji_list, target_grade, random_select=False):
    """
    从词汇数据中获取指定汉字的练习词汇
    vocab_data: 词汇数据库（可以是单个年级或所有年级的合并数据）
    kanji_list: 要练习的汉字列表
    target_grade: 目标年级
    random_select: 是否随机选择1-2个词（True）还是全部输出（False）
    返回: [(hiragana, display_text, answer_text), ...]
    """
    checker = KanjiGradeChecker()
    practice_words = []

    for kanji in kanji_list:
        if kanji not in vocab_data:
            print(f"警告：汉字「{kanji}」不在数据库中，跳过")
            continue

        # 获取该汉字的词汇
        kanji_entry = vocab_data[kanji]
        words_list = kanji_entry["words"]

        if not words_list:
            continue

        # 根据模式选择词汇
        if random_select:
            # 随机选择1-2个词
            num_words = min(random.randint(1, 2), len(words_list))
            selected_words = random.sample(words_list, num_words)
        else:
            # 使用所有词汇
            selected_words = words_list

        # 处理选中的词汇
        for word_data in selected_words:
            word = word_data["word"]
            reading = word_data["reading"]

            # 处理显示
            display_text, answer_text = checker.process_word_for_display(
                word, kanji, target_grade
            )

            practice_words.append((reading, display_text, answer_text))

    return practice_words


class KanjiPracticePDF:
    def __init__(self, filename="kanji_practice.pdf"):
        self.filename = filename
        self.c = canvas.Canvas(filename, pagesize=A4)
        self.width, self.height = A4
        self.setup_fonts()

    def setup_fonts(self):
        """设置日文字体（使用系统自带字体）"""
        # macOS系统字体路径
        font_paths = [
            "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/Library/Fonts/Arial Unicode.ttf",
        ]

        self.font_name = None
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    if font_path.endswith('.ttc'):
                        continue
                    pdfmetrics.registerFont(TTFont('Japanese', font_path))
                    self.font_name = 'Japanese'
                    break
                except:
                    continue

        if not self.font_name:
            self.font_name = 'Helvetica'
            print("警告：未找到日文字体，将使用默认字体（可能无法正确显示日文）")

    def add_practice_item(self, hiragana, display_text, answer_text, x, y):
        """
        添加一个练习项目
        display_text: 显示在框中的文本（部分汉字填充，目标汉字留空）
        answer_text: 完整答案
        """
        # 显示平假名（读音）
        self.c.setFont(self.font_name, 14)
        self.c.drawString(x, y, hiragana)

        # 绘制练习框
        box_y = y - 50
        box_width = 150
        box_height = 45

        self.c.rect(x, box_y, box_width, box_height)

        # 显示预填充内容
        if display_text.strip():
            self.c.setFont(self.font_name, 22)
            # 汉字间距设置为22
            char_spacing = 22
            total_width = len(display_text) * char_spacing
            start_x = x + (box_width - total_width) / 2
            text_y = box_y + (box_height - 22) / 2

            # 逐个绘制字符以增加间距
            for i, char in enumerate(display_text):
                char_x = start_x + i * char_spacing
                self.c.drawString(char_x, text_y, char)

    def generate_practice_page(self, words, grade, page_num=1):
        """
        生成练习页面（10行×3列=30个词）
        words: list of tuples [(hiragana, display_text, answer_text), ...]
        grade: 目标年级
        page_num: 页码
        """
        # 标题
        self.c.setFont(self.font_name, 24)
        title_x = self.width / 2 - 120
        self.c.drawString(title_x, self.height - 40, f"漢字練習シート（{grade}年生）- {page_num}")

        # 10行3列的布局参数
        items_per_row = 3
        rows_per_page = 10
        start_y = self.height - 80
        row_height = 70
        x_positions = [50, 220, 390]

        # 取前30个词（10行×3列）
        words = words[:30]

        for i, (hiragana, display_text, answer_text) in enumerate(words):
            row = i // items_per_row
            col = i % items_per_row

            y_position = start_y - (row * row_height)
            x_position = x_positions[col]

            self.add_practice_item(hiragana, display_text, answer_text, x_position, y_position)

    def generate_answer_page(self, words, grade, page_num=1):
        """生成答案页面"""
        self.c.showPage()  # 新建页面

        # 标题
        self.c.setFont(self.font_name, 24)
        title_x = self.width / 2 - 100
        self.c.drawString(title_x, self.height - 40, f"答え（正解）- {page_num}")

        # 显示答案，每行3个
        self.c.setFont(self.font_name, 14)
        y = self.height - 80
        x_positions = [50, 220, 390]

        for i, (hiragana, display_text, answer_text) in enumerate(words[:30]):
            col = i % 3
            x = x_positions[col]

            self.c.drawString(x, y, f"{hiragana} → {answer_text}")

            if col == 2:  # 每行3个后换行
                y -= 25

    def save(self):
        """保存PDF"""
        self.c.save()
        print(f"PDF已生成: {self.filename}")


def main():
    print("=" * 60)
    print("日本汉字练习PDF生成器")
    print("=" * 60)
    print()

    # 选择年级
    print("请选择目标年级:")
    print("1. 一年级（80字）")
    print("2. 二年级（160字）")
    print("3. 三年级（200字）")
    print("4. 四年级（200字）")
    print("5. 五年级（184字）")
    print("6. 六年级（181字）")

    while True:
        try:
            grade_choice = input("\n请输入年级 (1-6): ").strip()
            grade = int(grade_choice)
            if 1 <= grade <= 6:
                break
            else:
                print("请输入1-6之间的数字")
        except ValueError:
            print("请输入有效的数字")

    print(f"\n已选择：{grade}年级")

    # 加载词汇数据
    print(f"正在加载词汇数据...")
    vocab_data = load_vocabulary_data(grade)
    if vocab_data is None:
        return

    print(f"词汇数据加载成功！共 {len(vocab_data)} 个汉字")

    # 选择模式
    print("\n请选择练习模式:")
    print("1. 生成该年级所有汉字的练习")
    print("2. 自定义要练习的汉字")

    while True:
        try:
            mode = input("\n请选择模式 (1-2): ").strip()
            if mode in ['1', '2']:
                break
            else:
                print("请输入1或2")
        except:
            print("请输入有效的选择")

    if mode == '1':
        # 模式1：所有汉字
        print(f"\n生成{grade}年级所有汉字的练习...")
        all_kanji = list(vocab_data.keys())
        random.shuffle(all_kanji)  # 随机打乱顺序

        # 获取所有汉字的所有练习词汇
        print(f"正在准备所有练习词汇...")
        all_practice_words = get_practice_words(vocab_data, all_kanji, grade)

        # 计算需要多少页（每页30个词）
        total_words = len(all_practice_words)
        pages_needed = (total_words + 29) // 30

        print(f"共 {len(all_kanji)} 个汉字，{total_words} 个词，将生成 {pages_needed} 页")

        # 生成PDF文件名（简短格式：kanji_g{年级}_a_{时间戳}.pdf）
        timestamp = datetime.now().strftime("%y%m%d%H%M")
        filename = f"kanji_g{grade}_a_{timestamp}.pdf"
        pdf = KanjiPracticePDF(filename)

        for page in range(pages_needed):
            start_idx = page * 30
            end_idx = min(start_idx + 30, total_words)
            page_words = all_practice_words[start_idx:end_idx]

            print(f"正在生成第 {page + 1}/{pages_needed} 页...")

            # 生成练习页和答案页
            if page > 0:
                pdf.c.showPage()  # 新建页面
            pdf.generate_practice_page(page_words, grade, page + 1)
            pdf.generate_answer_page(page_words, grade, page + 1)

        pdf.save()
        print(f"\n完成！")
        print(f"- 文件名：{filename}")
        print(f"- 共 {pages_needed * 2} 页（{pages_needed} 页练习 + {pages_needed} 页答案）")

    else:
        # 模式2：自定义汉字
        print(f"\n请输入要练习的汉字（不要空格，直接连续输入）")
        print(f"例如：学校生活")
        print(f"如果不输入任何汉字（直接回车），将随机生成一页练习")
        print(f"注：支持所有年级的汉字")

        # 加载所有年级的词汇数据
        print(f"正在加载所有年级词汇数据...")
        all_vocab_data = load_all_vocabulary_data()

        user_input = input("\n请输入汉字: ").strip()

        if not user_input:
            # 用户没有输入，随机选择汉字直到词数约30个
            print("\n随机生成一页练习...")
            all_kanji = list(vocab_data.keys())  # 使用当前年级的汉字
            random.shuffle(all_kanji)
            selected_kanji = []
            practice_words = []

            # 逐个添加汉字，直到词数达到30个左右
            for kanji in all_kanji:
                if len(practice_words) >= 30:
                    break
                selected_kanji.append(kanji)
                kanji_words = get_practice_words(vocab_data, [kanji], grade, random_select=True)
                practice_words.extend(kanji_words)
        else:
            # 用户输入了汉字，从所有年级中查找
            selected_kanji = list(user_input)
            print(f"\n已选择 {len(selected_kanji)} 个汉字")

            # 获取这些汉字的词汇（每个汉字随机1-2个词）
            practice_words = get_practice_words(all_vocab_data, selected_kanji, grade, random_select=True)
            print(f"这些汉字共生成 {len(practice_words)} 个词")

            # 询问是否填满一页
            if len(practice_words) < 30:
                fill_page = input(f"\n要填满一页(30个词)吗？(y/n): ").strip().lower()
                if fill_page == 'y':
                    # 从当前年级剩余汉字中随机选择，补充到30个词
                    remaining_kanji = [k for k in vocab_data.keys() if k not in selected_kanji]
                    random.shuffle(remaining_kanji)

                    for kanji in remaining_kanji:
                        if len(practice_words) >= 30:
                            break
                        selected_kanji.append(kanji)
                        kanji_words = get_practice_words(vocab_data, [kanji], grade, random_select=True)
                        practice_words.extend(kanji_words)

                    print(f"已填充到 {len(practice_words)} 个词")

        print(f"\n正在生成练习...")
        print(f"总共 {len(selected_kanji)} 个汉字，{len(practice_words)} 个词")

        # 计算需要多少页（每页30个词）
        total_words = len(practice_words)
        pages_needed = (total_words + 29) // 30

        # 生成PDF文件名（简短格式：kanji_g{年级}_{类型}_{时间戳}.pdf）
        timestamp = datetime.now().strftime("%y%m%d%H%M")
        if user_input:
            # 使用前3个汉字作为文件名的一部分
            kanji_part = user_input[:3]
            filename = f"kanji_g{grade}_{kanji_part}_{timestamp}.pdf"
        else:
            # 随机生成
            filename = f"kanji_g{grade}_r_{timestamp}.pdf"
        pdf = KanjiPracticePDF(filename)

        # 生成所有页面
        for page in range(pages_needed):
            start_idx = page * 30
            end_idx = min(start_idx + 30, total_words)
            page_words = practice_words[start_idx:end_idx]

            if page > 0:
                pdf.c.showPage()  # 新建页面
            pdf.generate_practice_page(page_words, grade, page + 1)
            pdf.generate_answer_page(page_words, grade, page + 1)

        pdf.save()

        print(f"\n完成！")
        print(f"- 练习汉字数：{len(selected_kanji)}")
        print(f"- 练习词数：{len(practice_words)}")
        print(f"- 文件名：{filename}")
        print(f"- 页数：{pages_needed * 2}页（{pages_needed} 页练习 + {pages_needed} 页答案）")

    print(f"\n填充规则说明：")
    print(f"  • 目标汉字：留空（需要填写）")
    print(f"  • 平假名/片假名：已填充（无需填写）")
    print(f"  • 超纲汉字：已填充（无需填写）")
    print(f"  • 范围内汉字：留空（需要填写）")


if __name__ == "__main__":
    main()
