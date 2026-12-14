# -*- coding: utf-8 -*-
"""野人哥超短线纪律表 — openpyxl 一次性建表"""
try:
    import openpyxl
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "openpyxl>=3.1.0"])
    import openpyxl

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.utils import get_column_letter


def xl_color(css_hex: str) -> str:
    value = css_hex.removeprefix("#").upper()
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB, got: {css_hex}")
    return "FF" + value


XL_PRIMARY = xl_color("#4472C4")
XL_HEADER_TXT = xl_color("#FFFFFF")
XL_LIGHT = xl_color("#D9E2F3")
XL_SECTION = xl_color("#EAF0FA")
XL_INPUT = xl_color("#FFF2CC")
XL_CALC = xl_color("#F2F2F2")
XL_RESULT = xl_color("#2F5597")
XL_BORDER = xl_color("#BFBFBF")
XL_TEXT = xl_color("#1A1A1A")
XL_SUB = xl_color("#595959")
XL_RED_F = xl_color("#FFC7CE"); XL_RED_T = xl_color("#9C0006")
XL_GRN_F = xl_color("#C6EFCE"); XL_GRN_T = xl_color("#006100")
XL_YEL_F = xl_color("#FFEB9C"); XL_YEL_T = xl_color("#9C6500")

thin = Side(style="thin", color=XL_BORDER)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
FN = "微软雅黑"

f_title = Font(name=FN, size=15, bold=True, color=XL_HEADER_TXT)
f_sub = Font(name=FN, size=10, color=XL_SUB)
f_head = Font(name=FN, size=11, bold=True, color=XL_HEADER_TXT)
f_sect = Font(name=FN, size=11, bold=True, color=XL_RESULT)
f_body = Font(name=FN, size=10, color=XL_TEXT)
f_lbl = Font(name=FN, size=10, bold=True, color=XL_TEXT)
f_res = Font(name=FN, size=12, bold=True, color=XL_HEADER_TXT)

a_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
a_left = Alignment(horizontal="left", vertical="center", wrap_text=True)


def fill(c):
    return PatternFill("solid", fgColor=c)


def paint(ws, row, c1, c2, color):
    for col in range(c1, c2 + 1):
        ws.cell(row=row, column=col).fill = fill(color)


def title(ws, row, text, end_col):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    paint(ws, row, 1, end_col, XL_PRIMARY)
    c = ws.cell(row=row, column=1, value=text)
    c.font = f_title; c.alignment = a_center
    ws.row_dimensions[row].height = 32


def subtitle(ws, row, text, end_col):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    c = ws.cell(row=row, column=1, value=text)
    c.font = f_sub; c.alignment = a_left
    ws.row_dimensions[row].height = 24


def section(ws, row, text, end_col):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    paint(ws, row, 1, end_col, XL_SECTION)
    c = ws.cell(row=row, column=1, value=text)
    c.font = f_sect; c.alignment = a_left
    ws.row_dimensions[row].height = 24


def header(ws, row, headers, color=XL_PRIMARY):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = f_head; c.fill = fill(color); c.alignment = a_center; c.border = BOX
    ws.row_dimensions[row].height = 26


def widths(ws, ws_widths):
    for j, w in enumerate(ws_widths, start=1):
        ws.column_dimensions[get_column_letter(j)].width = w


def note_row(ws, row, label, text, end_col=6, height=None):
    """说明行：B 标签，C..end_col 合并内容。"""
    c0 = ws.cell(row=row, column=2, value=label)
    c0.font = f_lbl; c0.alignment = a_left; c0.border = BOX
    ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=end_col)
    for col in range(3, end_col + 1):
        ws.cell(row=row, column=col).border = BOX
    c = ws.cell(row=row, column=3, value=text)
    c.font = f_body; c.alignment = a_left
    if height is None:
        height = max(22, 15 * (1 + len(text) // 42))
    ws.row_dimensions[row].height = height


wb = Workbook()
wb.properties.title = "野人哥超短线纪律表"

# ============================================================
# Sheet 0 — 使用说明
# ============================================================
ws = wb.active
ws.title = "00_使用说明"
widths(ws, [3, 20, 24, 24, 24, 24])
title(ws, 1, "野人哥超短线 · 执行纪律表", 6)
subtitle(ws, 2, "来源：野人哥交易笔记（粉丝整理，44 页 / 2.5 万字）结构化整理 · 不构成投资建议 · 仅适用 A 股 T+1 + 涨跌停 + 全程盯盘", 6)

section(ws, 4, "一、三条铁律（违反任一条，后面全部作废）", 6)
for r, (k, v) in enumerate([
    ("1 先定周期", "先定周期，再谈个股。选对周期比选对票重要；退潮期里所有买点都无效。"),
    ("2 只做模式内", "模式内的「错过」是合理成本；「做了模式外」是系统漏洞。听消息、跟群、看别人晒单临时起意，一律模式外。"),
    ("3 不知防守不开仓", "开仓前必须能说出锚定点在哪。说不出来，就是还没到能买的时候。"),
], start=5):
    note_row(ws, r, k, v)

section(ws, 9, "二、六步流程（顺序不可跳，任一步答不出→结论「不做」）", 6)
for r, (k, v) in enumerate([
    ("① 定周期", "最高几板？跌停几家？梯队/中军如何 → 冰点·启动·主升·高潮·退潮"),
    ("② 定主线", "同题材≥3~5只涨停？有身位差？有百亿中军？次日有溢价？四问过三。"),
    ("③ 定角色", "空间龙 / 中军 / 补涨 / 穿越 / 都不是 → 主做·小仓·不做"),
    ("④ 对买点", "四型买点逐条对，必须全部满足；对不上＝没有买点，不是「再看看」。"),
    ("⑤ 定仓位", "确定性四档：0 / 5%~10% / 20%~30% / ≤40%。"),
    ("⑥ 写防守", "写三个数字：入场价、锚、止损价；盈亏比≥3:1。"),
], start=10):
    note_row(ws, r, k, v, height=22)

section(ws, 17, "三、两个必须先知道的坑（整理者的批判性审查）", 6)
for r, (k, v) in enumerate([
    ("坑 1 两套互斥系统", "情绪周期超短（持仓1~3日，锚=分歧日低点）与均线趋势波段（持仓数周，锚=均线）不可混用。用 A 的理由买、用 B 的理由扛＝用 A 的入场承担 B 的风险。开仓前先声明这次用哪套。"),
    ("坑 2 数字无回测", "全书「回测」0 次；所有阈值（-7%、3:1、20%~40%）都是作者经验值，不是统计结论。把它们当默认参数，用你自己的交易日志校准。"),
], start=18):
    note_row(ws, r, k, v, height=46)

section(ws, 21, "四、速查导航与免责", 6)
for r, (k, v) in enumerate([
    ("01 盘前六步决策", "核心操作表：盘前照着逐项填写并判定，底部自动给综合结论。"),
    ("02 速查表", "周期→仓位、四型买点、四角色、止损纪律的判定速查。"),
    ("03 盈亏比计算", "输入入场价/止损价/压力位，自动算盈亏比并判做不做。"),
    ("04 盘中盘后纪律", "盘中预期对照、复盘 SOP、连亏降仓、出事了怎么办。"),
    ("免责", "对粉丝整理笔记的结构化整理，非投资建议。超短线是高风险投机，亏损责任在使用者本人。不用杠杆，不用生活必需的钱。"),
], start=22):
    note_row(ws, r, k, v)

# ============================================================
# Sheet 1 — 盘前六步决策（核心打卡表）
# ============================================================
ws = wb.create_sheet("01_盘前六步决策")
widths(ws, [12, 22, 42, 30, 22, 12, 14])
title(ws, 1, "盘前六步决策表（照着走，任一步不通过→不做）", 7)
subtitle(ws, 2, "填写「我的观察」→ 写「我的判定」→ 选「是否通过」。底部自动汇总结论。日期：________  标的：________", 7)
header(ws, 3, ["步骤", "这一步要回答", "判定依据（硬指标）", "我的观察（填写）", "我的判定", "是否通过", "速查页"])

steps = [
    ("① 定周期", "今天市场在哪个阶段？", "最高连板几板？跌停几家/核按钮？梯队（龙头+中位+低位+中军）完整吗？中军向上还是滞涨？", "", "", "", "02 速查A"),
    ("② 定主线", "有没有够格的主线？", "同题材≥3~5只涨停？有身位差（有人≥3板）？有百亿中军？次日有溢价？「四有」=高度·宽度·深度·回流，四问过三。", "", "", "", "02 速查A"),
    ("③ 定角色", "这票在线上是什么身份？", "空间龙（连板最高+小弟跟）/中军（百亿+沿均线）/补涨（≤龙头50~70%）/穿越（扛过冰点）/都不是（跌时没人跟）。", "", "", "", "02 速查C"),
    ("④ 对买点", "符合四型买点哪一型？", "主升首分歧低吸 / 弱转强 / 波段有效 / B点，条件必须全部满足。对不上任何一型＝没有买点。", "", "", "", "02 速查B"),
    ("⑤ 定仓位", "确定性几档、下多少？", "最高（首分歧/弱转强）20~30%可进40%；中20~30%；低（首板/B点）5~10%；零（退潮/看不懂）0。", "", "", "", "02 速查A"),
    ("⑥ 写防守", "锚在哪、亏多少走？", "写三个数字：入场价、锚（分歧日低点/大阳半分位/均线）、止损价。盈亏比=(压力位-入场)/(入场-止损)≥3？", "", "", "", "03 盈亏比计算"),
]
for i, rowvals in enumerate(steps):
    r = 4 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j == 1 else f_body
        c.alignment = a_center if j in (1, 6, 7) else a_left
        c.border = BOX
        if j == 4:
            c.fill = fill(XL_INPUT)
        if j == 6:
            c.fill = fill(XL_INPUT)
    ws.row_dimensions[r].height = 58

dv = DataValidation(type="list", formula1='"是,否"', allow_blank=True)
dv.prompt = "通过选「是」，不通过或说不出选「否」"
dv.error = "只能选 是 / 否"
ws.add_data_validation(dv)
dv.add("F4:F9")

ws.conditional_formatting.add("F4:F9", CellIsRule(operator="equal", formula=['"否"'], fill=fill(XL_RED_F), font=Font(color=XL_RED_T)))
ws.conditional_formatting.add("F4:F9", CellIsRule(operator="equal", formula=['"是"'], fill=fill(XL_GRN_F), font=Font(color=XL_GRN_T)))

ws.merge_cells("A10:E10")
c = ws.cell(row=10, column=1, value="综合结论（自动）")
c.font = f_lbl; c.alignment = a_left; c.border = BOX
c2 = ws.cell(row=10, column=6, value='=IF(COUNTBLANK(F4:F9)>0,"待完成",IF(COUNTIF(F4:F9,"否")>0,"不做","可做"))')
c2.font = Font(name=FN, size=12, bold=True, color=XL_HEADER_TXT)
c2.fill = fill(XL_PRIMARY); c2.alignment = a_center; c2.border = BOX
ws.cell(row=10, column=7, value="← 自动判定").font = f_sub
ws.cell(row=10, column=7).alignment = a_center
ws.row_dimensions[10].height = 34
ws.conditional_formatting.add("F10", CellIsRule(operator="equal", formula=['"不做"'], fill=fill(XL_RED_F), font=Font(name=FN, size=12, bold=True, color=XL_RED_T)))
ws.conditional_formatting.add("F10", CellIsRule(operator="equal", formula=['"可做"'], fill=fill(XL_GRN_F), font=Font(name=FN, size=12, bold=True, color=XL_GRN_T)))
ws.freeze_panes = "A4"

# ============================================================
# Sheet 2 — 速查表
# ============================================================
ws = wb.create_sheet("02_速查表")
widths(ws, [18, 44, 20, 40])
title(ws, 1, "纪律速查表（判定对照，照着勾）", 4)

section(ws, 3, "A · 周期 → 仓位（口诀：冰点试错 → 启动确认加 → 主升做分歧 → 高潮减 → 退潮空仓）", 4)
header(ws, 4, ["阶段", "识别硬指标", "仓位", "只做这个"])
dataA = [
    ("冰点", "高度压到2~3板，跌停≥10~20家，核按钮频现", "0 或 ≤5%", "空仓等信号，盯首个新题材首板"),
    ("启动", "新题材≥2~3只首板，跌停减少，老龙止跌", "5%~10%", "最早封板的先锋 / 潜在龙"),
    ("主升", "空间龙≥4~5板，梯队完整，中军放量，跌停<5", "20%~40%", "真龙首分歧低吸 / 弱转强"),
    ("高潮", "板块批量涨停，中位缩量秒板，后排垃圾补涨", "减至20%~30%", "只留最强，只减不加"),
    ("退潮", "高度标的被核，中位成排跌停，面率>30%", "0", "什么都不做"),
]
for i, rowvals in enumerate(dataA):
    r = 5 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j in (1, 3) else f_body
        c.alignment = a_center if j in (1, 3) else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 32

section(ws, 11, "B · 四型买点（全部满足才成立；对不上＝没有买点）", 4)
header(ws, 12, ["买点类型", "成立条件（全部满足）", "动作", "防守锚"])
dataB = [
    ("主升首分歧低吸（最优）", "龙头≥4~5板 + 梯队完整 + 首次爆量分歧未断板", "尾盘低吸 / 次日弱转强", "分歧日最低价"),
    ("弱转强确认", "昨日烂板 + 次日竞价高开2%~5%带量 + 9:20–9:25主力吃单", "打回封", "当日最低 -0.5%"),
    ("波段有效买点", "20日线走平拐头向上（向下时全部无效）+ 5/20金叉", "首根放量突破阳 / 回踩缩量止跌", "20日线"),
    ("B 点", "回撤15%~30% + 地量 + 急杀有承接收回均线", "极小仓试错", "当日最低 -0.5%"),
]
for i, rowvals in enumerate(dataB):
    r = 13 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j == 1 else f_body
        c.alignment = a_center if j == 1 else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 40

section(ws, 18, "C · 四角色判定（最容易被跳过、也是亏钱最集中的地方）", 4)
header(ws, 19, ["角色", "判据", "能不能做", "买卖点 / 锚"])
dataC = [
    ("空间龙（总龙头）", "连板最高 + 有带动性 + 板块梯队完整", "主做", "首分歧低吸 / 弱转强；锚=分歧日最低价"),
    ("中军", "百亿以上，机构游资共振，沿均线", "可做（波段口径）", "波段买点；锚=均线"),
    ("补涨龙", "龙头打出高度后低位启动，高度≤龙头50%~70%", "极小仓或放弃", "鱼尾前快进快出；缩量加速2~3板不追"),
    ("穿越龙", "旧周期退潮时扛住冰点，新周期率先领涨", "机会型", "共振日弱转强确认；掉队即走"),
    ("都不是（跟风杂毛）", "跌的时候没人跟", "不做", "—"),
]
for i, rowvals in enumerate(dataC):
    r = 20 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j in (1, 3) else f_body
        c.alignment = a_center if j in (1, 3) else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 38

section(ws, 26, "D · 止损与仓位纪律（硬数字：作者经验值，用自己的日志校准）", 4)
header(ws, 27, ["项目", "规则", "", ""])
ws.merge_cells("B27:D27")
rules = [
    ("单笔止损", "-5%~-7%，破锚无条件走，禁止补仓。"),
    ("移动保本", "盈利后止损上移至成本上方，永不让盈利变亏损。"),
    ("盈亏比", "≥3:1 才做（最低 2:1），算不出来就不做。"),
    ("持仓集中度", "持仓 2~3 只；单票≤35%，总仓≤70%。"),
    ("连亏降仓", "连亏 2~3 笔 → 降至试错仓或空仓 3~5 天。"),
    ("阶段回撤", "回撤 -10%~-15% → 停开新仓。"),
    ("减仓三级", "偏离均线过远/长上影→减半；破10日线反抽无力→清；破20日线→全清。"),
]
for i, (k, v) in enumerate(rules):
    r = 28 + i
    a = ws.cell(row=r, column=1, value=k)
    a.font = f_lbl; a.alignment = a_center; a.border = BOX
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    for col in range(2, 5):
        ws.cell(row=r, column=col).border = BOX
    c = ws.cell(row=r, column=2, value=v)
    c.font = f_body; c.alignment = a_left
    ws.row_dimensions[r].height = 26

# ============================================================
# Sheet 3 — 盈亏比计算器
# ============================================================
ws = wb.create_sheet("03_盈亏比计算")
widths(ws, [22, 18, 46])
title(ws, 1, "盈亏比计算器（先算清亏多少，再想赚多少）", 3)
subtitle(ws, 2, "只填浅黄「输入区」三个价格，蓝色结果区自动计算。规则：盈亏比≥3 才做。", 3)

section(ws, 4, "输入区（填写价格）", 3)
inp = [
    (5, "入场价（元）", 10.00, "计划买入价"),
    (6, "止损价 / 锚（元）", 9.40, "破位无条件走的价格，须低于入场价"),
    (7, "第一压力位（元）", 12.00, "第一目标位，用来算上行空间"),
]
for r, label, val, memo in inp:
    a = ws.cell(row=r, column=1, value=label)
    a.font = f_lbl; a.alignment = a_left; a.border = BOX
    b = ws.cell(row=r, column=2, value=val)
    b.font = f_body; b.alignment = a_center; b.border = BOX; b.fill = fill(XL_INPUT)
    b.number_format = '¥#,##0.00'
    d = ws.cell(row=r, column=3, value=memo)
    d.font = f_sub; d.alignment = a_left; d.border = BOX
    ws.row_dimensions[r].height = 24

section(ws, 9, "计算区（自动，勿手填）", 3)
calc = [
    (10, "每股风险（元）", '=IF(OR(B5="",B6=""),"",B5-B6)', "入场价 − 止损价"),
    (11, "每股空间（元）", '=IF(OR(B5="",B7=""),"",B7-B5)', "压力位 − 入场价"),
    (12, "盈亏比", '=IF(OR(B10="",B11="",B10<=0),"",B11/B10)', "空间 ÷ 风险；风险≤0 时留空"),
]
for r, label, formula, memo in calc:
    a = ws.cell(row=r, column=1, value=label)
    a.font = f_lbl; a.alignment = a_left; a.border = BOX
    b = ws.cell(row=r, column=2, value=formula)
    b.font = f_body; b.alignment = a_center; b.border = BOX; b.fill = fill(XL_CALC)
    b.number_format = '0.00'
    d = ws.cell(row=r, column=3, value=memo)
    d.font = f_sub; d.alignment = a_left; d.border = BOX
    ws.row_dimensions[r].height = 24

section(ws, 14, "结果区（自动判定）", 3)
a = ws.cell(row=15, column=1, value="结论")
a.font = f_lbl; a.alignment = a_left; a.border = BOX
b = ws.cell(row=15, column=2,
            value='=IF(B12="","待填写",IF(B12>=3,"达标 · 可做",IF(B12>=2,"勉强 · 仅最低线","不达标 · 不做")))')
b.font = Font(name=FN, size=12, bold=True, color=XL_HEADER_TXT)
b.fill = fill(XL_RESULT); b.alignment = a_center; b.border = BOX
ws.cell(row=15, column=3, value="盈亏比≥3 才做；2~3 仅最低线；<2 不做").font = f_sub
ws.cell(row=15, column=3).alignment = a_left
ws.row_dimensions[15].height = 30

a = ws.cell(row=16, column=1, value="止损位校验")
a.font = f_lbl; a.alignment = a_left; a.border = BOX
b = ws.cell(row=16, column=2, value='=IF(OR(B5="",B6=""),"",IF(B6>=B5,"止损须低于入场","止损位合理"))')
b.font = f_body; b.alignment = a_center; b.border = BOX; b.fill = fill(XL_CALC)
ws.cell(row=16, column=3, value="止损价 ≥ 入场价时，盈亏比无意义").font = f_sub
ws.cell(row=16, column=3).alignment = a_left
ws.row_dimensions[16].height = 24

ws.conditional_formatting.add("B12", CellIsRule(operator="greaterThanOrEqual", formula=["3"], fill=fill(XL_GRN_F), font=Font(color=XL_GRN_T, bold=True)))
ws.conditional_formatting.add("B12", CellIsRule(operator="lessThan", formula=["2"], fill=fill(XL_RED_F), font=Font(color=XL_RED_T, bold=True)))
ws.conditional_formatting.add("B15", CellIsRule(operator="equal", formula=['"达标 · 可做"'], fill=fill(XL_GRN_F), font=Font(color=XL_GRN_T, bold=True)))
ws.conditional_formatting.add("B15", CellIsRule(operator="equal", formula=['"不达标 · 不做"'], fill=fill(XL_RED_F), font=Font(color=XL_RED_T, bold=True)))
ws.conditional_formatting.add("B15", CellIsRule(operator="equal", formula=['"勉强 · 仅最低线"'], fill=fill(XL_YEL_F), font=Font(color=XL_YEL_T, bold=True)))

# ============================================================
# Sheet 4 — 盘中盘后纪律
# ============================================================
ws = wb.create_sheet("04_盘中盘后纪律")
widths(ws, [20, 34, 44, 24])
title(ws, 1, "盘中 / 盘后纪律（只做预期对照，不做新判断）", 4)

section(ws, 3, "A · 盘中预期对照表（买完之后，盘中只做这一件事）", 4)
header(ws, 4, ["实际走势", "判定", "动作", "口诀"])
dataA2 = [
    ("昨日烂板/分歧，今日高开2%~5%且带量快速上攻", "超预期（弱转强）", "持股不动，或打回封加仓", "该强不强则为弱"),
    ("昨日强板今日溢价1%~3%，或分歧日平开震荡换手", "符合预期", "看分时流畅度，持股或分批止盈", "强弱看「和预期比」"),
    ("昨日强板今日平/低开闷杀；板块大涨它独弱；竞价无量", "不及预期", "竞价或开盘速走，绝不补仓", "该弱不弱则为强"),
]
for i, rowvals in enumerate(dataA2):
    r = 5 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j == 2 else f_body
        c.alignment = a_center if j == 2 else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 46
ws.merge_cells("A8:D8")
c = ws.cell(row=8, column=1, value="盘中禁止：临时起意做模式外；破锚补仓摊成本；用「20日线还向上」给超短仓位找安慰。")
c.font = Font(name=FN, size=10, bold=True, color=XL_RED_T); c.alignment = a_left
ws.row_dimensions[8].height = 26

section(ws, 10, "B · 盘后复盘五步（30 分钟）", 4)
header(ws, 11, ["步骤", "做什么", "要点", "输出"])
dataB2 = [
    ("1 涨跌停归类", "把今日涨停/跌停按题材归类，数高度与家数", "记录最高几板、跌停家数、核按钮", "今日周期定性"),
    ("2 周期定性", "对照速查表 A，判冰点/启动/主升/高潮/退潮", "判不出来就按最保守处理", "一句话结论"),
    ("3 持仓校验", "逐只核对：角色对吗？买点还在吗？锚破了吗？", "破锚→记录离场；该强不强→标记", "持仓去留"),
    ("4 异动扫描", "扫描板块异动与新模式，只记录不追", "陌生票一律归为模式外", "观察清单"),
    ("5 交易日志", "记下每笔：理由/买点/锚/出入场价/对错", "交易日志四问 + 周月统计", "可校准的记录"),
]
for i, rowvals in enumerate(dataB2):
    r = 12 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j == 1 else f_body
        c.alignment = a_center if j == 1 else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 40
ws.merge_cells("A17:D17")
c = ws.cell(row=17, column=1, value="每周 / 每月统计四个数：模式内胜率 · 盈亏比 · 最大连亏 · 模式外亏损占比。用数据而非感觉评估系统。")
c.font = Font(name=FN, size=10, bold=True, color=XL_RESULT); c.alignment = a_left
ws.row_dimensions[17].height = 26

section(ws, 19, "C · 出事了怎么办（症状 → 对应流程）", 4)
header(ws, 20, ["症状", "对应流程", "", ""])
ws.merge_cells("B20:D20")
dataC2 = [
    ("破了锚，还在扛", "04 止损三条硬线；「锚定」死穴 —— 无条件走"),
    ("连续亏 2~3 笔", "05 动态降仓：降至试错仓或空仓 3~5 天"),
    ("想买一只说不清理由的票", "07 开盘前五问，第一问就会拦住"),
    ("不知道今天该不该做", "01 周期定位；判不出来就是不该做"),
    ("卖飞了很后悔，想追回来", "07 四类纠错：允许极小仓追回模式内的，禁止开陌生杂毛"),
]
for i, (k, v) in enumerate(dataC2):
    r = 21 + i
    a = ws.cell(row=r, column=1, value=k)
    a.font = f_lbl; a.alignment = a_left; a.border = BOX
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    for col in range(2, 5):
        ws.cell(row=r, column=col).border = BOX
    c = ws.cell(row=r, column=2, value=v)
    c.font = f_body; c.alignment = a_left
    ws.row_dimensions[r].height = 28

section(ws, 27, "D · 两套系统不可混用（开仓前先声明用 A 还是 B）", 4)
header(ws, 28, ["", "体系 A：情绪周期超短", "体系 B：均线趋势波段", ""])
dataD2 = [
    ("持仓", "1~3 个交易日", "数周至数月", ""),
    ("选股", "连板高度、梯队、人气", "均线形态、底部结构、量能", ""),
    ("防守锚", "分歧日最低 / 大阳半分位", "5日 / 20日 / 75日均线", ""),
    ("仓位", "按情绪周期 0→40%", "按形态确认度 5%→30%", ""),
    ("盯盘", "全程盯盘、盘中决策", "收盘后看即可", ""),
]
for i, rowvals in enumerate(dataD2):
    r = 29 + i
    for j, v in enumerate(rowvals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = f_lbl if j == 1 else f_body
        c.alignment = a_center if j == 1 else a_left
        c.border = BOX
    ws.row_dimensions[r].height = 26

OUT = "C:/Users/Daijianhao/Desktop/野人哥-Skill_需激活_X-0120/野人哥超短线纪律表.xlsx"
wb.save(OUT)
print("SAVED:", OUT)
print("SHEETS:", wb.sheetnames)
