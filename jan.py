import copy
from itertools import combinations
hand_13 = ["1m","1m","2m","3m","3m","4m","4m","4m","5m","5m","6m","7m","8m"]
kind = ["1m","2m","3m","4m","5m","6m","7m","8m","9m","1p","2p","3p","4p","5p","6p","7p","8p","9p",
        "1s","2s","3s","4s","5s","6s","7s","8s","9s","ton","nan","sha","pe","haku","hatsu","chun"]
skip_tile = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#4枚持っている牌入れていく配列
weit_tile = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#待ち牌候補を入れていく配列
hand13_counter = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#13枚の手牌を種類ごとに枚数カウント用
result = []#結果出力用
for i in range(len(hand_13)):#ここのfor文では、各牌の枚数が何枚ずつかを計測
        for j in range(len(kind)):
            if hand_13[i] == kind[j]:
                hand13_counter[j] += 1
#print("13枚の牌の種類")
#print(hand13_counter)#13枚の牌の種類ごとの枚数を出力
for i in range(len(hand13_counter)):
    if hand13_counter[i] == 4:
        skip_tile[i] = True
for i in range(len(kind)):#全種類の牌を1枚ずつ挿入していく
    #print("13枚の手牌")
    #print(hand13_counter)
    #print("iの数値")
    #print(i)
    #print(kind[i]+ "を持っている枚数")
    #print(hand13_counter[i])
    if skip_tile[i] == True:
        #print(kind[i]+"は4枚所持しているためその操作をパス")
        pass
    else:
        hand13_counter = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#13枚の手牌を種類ごとに枚数カウント用
        hand_counter = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#種類ごとに枚数カウント用
        head_sarcher = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]#頭検出用、対子以上なら1
        head_counter = 0#七対子識別用
        hand_14 = copy.copy(hand_13)#手牌のコピーを作成
        hand_14.append(kind[i])#一種類ずつ加えて検証
        print(kind[i]+"を加えた場合")
        print("検証する手牌")
        print(hand_14)#1枚加えて14枚にした手牌を出力
        for j in range(len(hand_14)):#ここのfor文では、各牌の枚数が何枚ずつかを計測
            for k in range(len(kind)):
                if hand_14[j] == kind[k]:
                    hand_counter[k] += 1
        print("種類ごとの枚数")
        print(hand_counter)#で正しくカウントできていることを確認。2枚以上ある所をアタマ候補とする
        for j in range(len(hand_counter)):
            if hand_counter[j] == 4:
                skip_tile[j] = True#4枚持ちの場合はスキップ
        for j in range(len(hand_counter)):#対子を探す
            if hand_counter[j] >= 2:
                head_counter += 1
                head_sarcher[j] = 1#対子候補をマーク
                #print("雀頭候補:"+ kind[j])
            elif hand_counter[j] >= 2:
                head_sarcher[j] = 1#対子候補をマーク
                #print("雀頭候補:"+ kind[j])
        if head_counter == 7:#七対子成立時
            weit_tile[i] = True#待ち牌を保存
            break#一番外側のループから脱出
        elif ( 
            hand_counter == [2,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,2,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,2,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,2,1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,2,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,2,1,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,2,1,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,2,1,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,2,1,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,2,1,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,2,1,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,1,2,1] or
            hand_counter == [1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,2] ):#国士無双の判定
            weit_tile[i] = True#待ち牌を保存
        else:#七対子、国士無双以外の場合
            for j in range(len(hand_counter)):
                if head_sarcher[j] == 1:#2枚以上持っている場合
                    hand_counter_copy = copy.copy(hand_counter) #アタマ候補ごとに手牌のコピーを作成し、それを操作する。
                    print(kind[j]+"を雀頭とする場合")
                    print("元の手牌")
                    #print(hand_counter_copy)
                    hand_counter_copy[j] -= 2 #アタマとして2枚抜き出す
                    print("アタマを抜いた手牌")
                    print(hand_counter_copy)
                    hand_counter_copy2 =copy.copy(hand_counter_copy)#雀頭固定した状態のコピー作成
                    for k in range(len(hand_counter_copy2) - 9):#刻子抜かず順子のみ抜く場合
                            if k == 7 or k == 8 or k == 16 or k == 17:#マンズ、ソーズ、ピンズを跨がないように
                                pass
                            else:
                                if hand_counter_copy2[k] >= 1 and hand_counter_copy2[k+1] >= hand_counter_copy2[k] and hand_counter_copy2[k+2] >= hand_counter_copy2[k]:#順子先頭の枚数分順子を抜きだす
                                    if hand_counter_copy2[k] != 0:#先頭の枚数がゼロでない場合
                                        Number_to_take_out = hand_counter_copy2[k]
                                        hand_counter_copy2[k] -= Number_to_take_out
                                        hand_counter_copy2[k+1] -= Number_to_take_out
                                        hand_counter_copy2[k+2] -= Number_to_take_out
                    if (hand_counter_copy2 == [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]):
                            weit_tile[i] = True#待ち牌を保存
                    kotsu_finder = []#刻子を抜く場合についても検討する
                    for k in range(len(hand_counter_copy)):#残りの牌から、刻子を探す
                        if hand_counter_copy[k] >= 3:#3枚以上持っている場合
                            kotsu_finder.append(k)
                    #print(kotsu_finder)
                    for k in range(len(kotsu_finder)):
                        kotsu_pattern_list = list(combinations(kotsu_finder,k+1))#抜き出す刻子のパターンを全通り生成
                        #print(kotsu_pattern_list)
                        for l in range(len(kotsu_pattern_list)):#刻子パターンを1つずつ検証
                            hand_counter_copy2 =copy.copy(hand_counter_copy)#雀頭固定した状態のコピー作成
                            #print(len(kotsu_pattern_list))
                            #print(kotsu_pattern_list[j])
                            #print(len(kotsu_pattern_list[j]))
                            #print(int(kotsu_pattern_list[j]))
                            kotsu_pattern_part = kotsu_pattern_list[l]#抜きだす刻子パターンを1つ指定
                            print("抜き出す刻子")
                            print(kotsu_pattern_part)
                            for m in range(len(kotsu_pattern_part)):
                                #print(kotsu_pattern_part[m])
                                hand_counter_copy2[kotsu_pattern_part[m]] -= 3#指定された刻子パターンを抜き出す
                            print(kotsu_pattern_part)
                            print("を刻子として抜いた後の手牌")
                            print(hand_counter_copy2)
                            for m in range(len(hand_counter_copy2) - 9):#数牌、順子の先頭候補となる牌について（順子を抜き出していく）
                                if m == 7 or m == 8 or m == 16 or m == 17:#マンズ、ソーズ、ピンズを跨がないように
                                    pass
                                else:
                                    if hand_counter_copy2[m] >= 1 and hand_counter_copy2[m+1] >= hand_counter_copy2[m] and hand_counter_copy2[m+2] >= hand_counter_copy2[m]:#順子先頭の枚数分順子を抜きだす
                                        if hand_counter_copy2[m] != 0:#先頭の枚数がゼロでない場合
                                            Number_to_take_out = hand_counter_copy2[m]
                                            hand_counter_copy2[m] -= Number_to_take_out
                                            hand_counter_copy2[m+1] -= Number_to_take_out
                                            hand_counter_copy2[m+2] -= Number_to_take_out
                            if (hand_counter_copy2 == [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]):
                                weit_tile[i] = True#待ち牌を保存
if weit_tile == [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]:
    print("テンパイしていません。")
else:
    for i in range(len(weit_tile)):#全種類の牌について
        if weit_tile[i] == True:
            result.append(kind[i])
    print("待ち牌")
    print(str(result))