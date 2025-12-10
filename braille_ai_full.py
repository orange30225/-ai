# -*- coding: utf-8 -*-
"""
中文 → 盲文（字典 + AI 統計模型）
不需要外部套件
支援：
- 字典查詢
- Unigram 機率模型
- Bigram 機率推論
"""

import os
import json
from collections import defaultdict, Counter

DICT_FILE  = r"C:\Users\USER\Desktop\點字轉化\AI數據\braille_dict.json"
TRAIN_FILE = r"C:\Users\USER\Desktop\點字轉化\AI數據\training_data.txt"



# ============================================================
# 1. 讀取盲文字典
# ============================================================
def load_braille_dict(path=DICT_FILE):
    if not os.path.exists(path):
        print("⚠ 找不到 braille_dict.json，建立空白字典")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4, ensure_ascii=False)
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# 2. 讀取訓練資料（AI 統計模型）
# ============================================================
def load_training_data(path=TRAIN_FILE):
    unigram = Counter()           # 單字 → 最常出現的盲文
    bigram = defaultdict(Counter) # (中文字A → B) 下最常出現的盲文

    if not os.path.exists(path):
        print("⚠ 找不到 training_data.txt，AI 模型為空")
        return unigram, bigram

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" not in line: 
                continue

            chinese, braille = line.split("=", 1)
            chinese = chinese.strip()
            braille = braille.strip()

            if not chinese or not braille:
                continue

            # 記錄 Unigram
            unigram[chinese] += 1

            # Bigram：如果中文能拆字
            if len(chinese) >= 2:
                for i in range(len(chinese)-1):
                    a = chinese[i]
                    b = chinese[i+1]
                    bigram[a][b] += 1

    return unigram, bigram


# ============================================================
# 3. AI 模型推論
# ============================================================
def ai_predict(ch, previous, dict_data, unigram, bigram):
    # 1. 字典優先
    if ch in dict_data:
        return dict_data[ch]

    # 2. Bigram 推論（統計上一個字 → 下一字的盲文）
    if previous and previous in bigram:
        best = bigram[previous].most_common(1)
        if best:
            predicted_ch = best[0][0]  # 最常接續的中文字
            if predicted_ch in dict_data:
                return dict_data[predicted_ch]

    # 3. Unigram 推論（最常出現）
    best_uni = unigram.most_common(1)
    if best_uni:
        predicted_ch = best_uni[0][0]
        if predicted_ch in dict_data:
            return dict_data[predicted_ch]

    # 4. 完全沒資料
    return "(未知)"


# ============================================================
# 4. 中文 → 盲文
# ============================================================
def text_to_braille(text, bdict, unigram, bigram):
    result = []
    prev = None

    for ch in text:
        if ch.strip() == "":
            result.append(" ")
            continue

        braille = ai_predict(ch, prev, bdict, unigram, bigram)
        result.append(braille)
        prev = ch

    return " ".join(result)


# ============================================================
# 5. 主程式
# ============================================================
def main():
    print("=== 中文 → 盲文（AI 統計模型版）===")

    bdict = load_braille_dict()
    unigram, bigram = load_training_data()

    print(f"載入字典：{len(bdict)} 筆")
    print(f"Unigram：{len(unigram)} 筆")
    print(f"Bigram：{len(bigram)} 組")

    while True:
        text = input("\n請輸入中文（exit 離開）：\n> ")

        if text.lower() == "exit":
            break

        output = text_to_braille(text, bdict, unigram, bigram)
        print("盲文：", output)


# ============================================================
# 6. 執行
# ============================================================
if __name__ == "__main__":
    main()
