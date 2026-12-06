"""由 people.csv 產生 吳玉麟派下族譜.md。更新族譜時只改 people.csv，再執行：python3 build.py"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
rows = list(csv.DictReader(open(HERE / 'people.csv', encoding='utf-8-sig')))
by = {r['id']: r for r in rows}
kids = {}
for r in rows:
    p = r['父ID'] or r['母ID']
    if p:
        kids.setdefault(p, []).append(r)

def life(r):
    parts = []
    if r['生_西元'] or r['卒_西元']:
        parts.append(f"{r['生_西元'] or '?'}–{r['卒_西元'] or '?'}")
    if r['享年']:
        parts.append(f"享年{r['享年']}")
    return '，'.join(parts)

def label(r):
    s = f"【{r['世代']}世】{(r['排行'] + ' ') if r['排行'] else ''}{r['姓名']}"
    if r['派下編號']:
        s += f" `#{r['派下編號']}`"
    extra = [x for x in [r['狀態'], life(r)] if x]
    if extra:
        s += f"（{'，'.join(extra)}）"
    if r['配偶ID']:
        sp = by[r['配偶ID']]
        s += f"　配偶：{sp['姓名']}" + (f"（{life(sp)}）" if life(sp) else '')
    if '(?)' in r['姓名'] or '□' in r['姓名'] or '待確認' in r['備註']:
        s += ' (?)'
    return s

out = []
def walk(r, d):
    out.append('  ' * d + '- ' + label(r))
    for c in kids.get(r['id'], []):
        walk(c, d + 1)

roots = [r for r in rows if not r['父ID'] and not r['母ID'] and r['排行'] != '配偶']
for r in roots:
    walk(r, 0)

detail = [r for r in rows if r['生_西元'] or r['卒_西元']]
detail.sort(key=lambda r: (int(r['世代']), r['生_西元']))

md = f"""# 祭祀公業吳玉麟派下族譜（整理版）

> 本檔由 `people.csv` 自動產生，請勿直接修改；更新請改 `people.csv` 後執行 `python3 build.py`。

- 祖居：中華國福建省漳州府樟浦縣拾伍都磁灶社，始祖移來（2017.6 記）
- 資料來源：
  1. 祭祀公業吳玉麟派下員系統表（造表 民國100.10.20，申報人 吳吉文，第 1 頁）
  2. 歷代祖先生卒及安奉資料表（2017.6 記）
- 世代：以來台始祖 吳權登 為第 1 世（設立人 吳玉麟 為第 3 世）
- 標記：`#01` = 派下員編號；`(?)` = 字跡不清或被遮蔽，待確認

---

## 一、樹狀條列

{chr(10).join(out)}

---

## 二、歷代祖先生卒及安奉資料

| 世代 | 姓名 | 生：朝代 | 生：日期 | 生時 | 生肖 | 生(西元) | 享年 | 卒：朝代 | 卒：日期 | 卒時 | 卒(西元) | 靈位存放處 | 塔位 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(
    f"| {r['世代']} | {r['姓名']} | {r['生_朝代']} | {r['生_日期']} | {r['生_時辰']} | {r['生肖']} | {r['生_西元']} | {r['享年']} | {r['卒_朝代']} | {r['卒_日期']} | {r['卒_時辰']} | {r['卒_西元']} | {r['靈位存放處']} | {r['塔位']} |"
    for r in detail) + """

---

## 三、全部人物資料表

| ID | 姓名 | 性別 | 排行 | 父ID | 母ID | 配偶ID | 世代 | 派下編號 | 狀態 | 備註 |
|---|---|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(
    f"| {r['id']} | {r['姓名']} | {r['性別']} | {r['排行']} | {r['父ID']} | {r['母ID']} | {r['配偶ID']} | {r['世代']} | {r['派下編號']} | {r['狀態']} | {r['備註']} |"
    for r in rows) + """

---

## 四、待確認清單

1. 吳朝宗／吳朝嵩：系統表寫「吳朝宗」，生卒資料表寫「吳朝嵩」，生卒年與系統表位置相符，暫視為同一人。
2. 曹氏有：生於癸卯年（1843）應屬兔，原表寫「馬」。
3. 趙行三：卒時寫「吉時」；吳權登存放處「金山蓬萊陵園」後的樓層字小，暫記 5F(?)。
4. 吳祺祥：存放處「觀音山硬竿湖」及卒日「五月□日」字跡不清。
5. 被印章遮蔽的名字：吳□圳、吳彩雲、吳來好（P066–P068）。
6. 字跡不清：吳東逵、吳昉城、吳天祿、吳阿嬰；「吳　富」（#21）可能缺字。
7. 原表排行重複：吳其田／吳平州都寫「三子」，吳源藏／吳三郎都寫「次子」（照原表）。
8. 系統表下一頁：吳商次子（吳興作?）一支、派下編號 #33 起，以及吳廣裕是否有兄弟。
"""
(HERE / '吳玉麟派下族譜.md').write_text(md, encoding='utf-8')
print('ok', len(rows), 'people')
