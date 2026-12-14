try:
    import openpyxl
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", "openpyxl>=3.1.0"])
    import openpyxl

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def xl_color(css_hex: str) -> str:
    value = css_hex.removeprefix("#").upper()
    if len(value) != 6:
        raise ValueError(f"Expected #RRGGBB, got: {css_hex}")
    return "FF" + value


XL_PRIMARY = xl_color("#4472C4")
XL_PRIMARY_DARK = xl_color("#2F5597")
XL_WHITE = xl_color("#FFFFFF")
XL_TEXT = xl_color("#1A1A1A")
XL_LIGHT = xl_color("#D9E2F3")
XL_LIGHTER = xl_color("#F2F5FB")
XL_BORDER = xl_color("#BFBFBF")
XL_RED_BG = xl_color("#FFC7CE")
XL_RED_TX = xl_color("#9C0006")
XL_YEL_BG = xl_color("#FFEB9C")
XL_YEL_TX = xl_color("#9C6500")
XL_GRN_BG = xl_color("#C6EFCE")
XL_GRN_TX = xl_color("#006100")
XL_GRAY_TX = xl_color("#595959")

thin = Side(style="thin", color=XL_BORDER)
med = Side(style="medium", color=XL_PRIMARY_DARK)
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()
wb.properties.title = "野人哥四票周一操作速查表"
ws = wb.active
ws.title = "周一操作速查"
ws.sheet_view.showGridLines = False

COLS = 7
LAST = get_column_letter(COLS)  # G

# 列宽
widths = {"A": 7, "B": 17, "C": 20, "D": 34, "E": 32, "F": 17, "G": 48}
for c, w in widths.items():
    ws.column_dimensions[c].width = w


def band(row, text, fill=XL_PRIMARY, fcolor=XL_WHITE, size=12):
    ws.merge_cells(f"A{row}:{LAST}{row}")
    cell = ws[f"A{row}"]
    cell.value = text
    cell.font = Font(name="微软雅黑", size=size, bold=True, color=fcolor)
    cell.fill = PatternFill("solid", fgColor=fill)
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 26


def note(row, text, size=10, color=XL_GRAY_TX, italic=True, height=None):
    ws.merge_cells(f"A{row}:{LAST}{row}")
    cell = ws[f"A{row}"]
    cell.value = text
    cell.font = Font(name="微软雅黑", size=size, color=color, italic=italic)
    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    if height:
        ws.row_dimensions[row].height = height


# ===== 标题区 =====
ws.merge_cells("A1:G1")
t = ws["A1"]
t.value = "野人哥四票 · 周一操作速查表"
t.font = Font(name="微软雅黑", size=16, bold=True, color=XL_PRIMARY_DARK)
t.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 34

note(2, "口径：2026-12-11（周五）收盘公开行情快照｜周末休市，周一 12-14 以实时竞价与量能为准｜按体系「情绪周期超短」推演，非投资建议", size=10, height=22)

# ===== 一、全局硬线 =====
band(4, "一、全局硬线（凌驾个股，触发即执行）")
hardlines = [
    ("1", "单笔亏损 -5%~-7% → 无条件砍，严禁补仓摊成本（作者点名第一大亏损根源）。"),
    ("2", "破锚即走，不等反抽——下方各票「锚位」是当日最低价/启动前收盘，破位无条件走。"),
    ("3", "一旦盈利 → 止损上移到成本价上方，不让盈利单变亏损单。"),
    ("4", "凌驾条件：真龙一鸣 A 字杀 ／ 最高板西安饮食被核 ／ 面率 >30% → 四只全清，跳过所有分档。"),
]
for i, (n, txt) in enumerate(hardlines):
    r = 5 + i
    ws[f"A{r}"] = n
    ws[f"A{r}"].font = Font(name="微软雅黑", size=11, bold=True, color=XL_RED_TX)
    ws[f"A{r}"].alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells(f"B{r}:G{r}")
    ws[f"B{r}"] = txt
    ws[f"B{r}"].font = Font(name="微软雅黑", size=11, color=XL_TEXT)
    ws[f"B{r}"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    for col in range(1, COLS + 1):
        ws.cell(row=r, column=col).fill = PatternFill("solid", fgColor=XL_LIGHTER)
        ws.cell(row=r, column=col).border = box
    ws.row_dimensions[r].height = 24

# ===== 二、四票操作速查 =====
band(10, "二、四票操作速查（按周一处理优先级排序：先弱后强）")

headers = ["顺序", "股票(代码)", "角色定位", "12-11 快照", "周一核心动作", "锚位/止损", "竞价三档应对（9:20 后看真实匹配价）"]
for j, h in enumerate(headers, start=1):
    c = ws.cell(row=11, column=j, value=h)
    c.font = Font(name="微软雅黑", size=10.5, bold=True, color=XL_WHITE)
    c.fill = PatternFill("solid", fgColor=XL_PRIMARY)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = Border(left=thin, right=thin, top=med, bottom=med)
ws.row_dimensions[11].height = 30

stocks = [
    {
        "ord": "①", "name": "惠发食品\n(603536)", "role": "跟风杂毛\n板块最弱",
        "snap": "收 9.14，+6.16% 未涨停（冲高 9.35 回落）；主力净流入仅 410 万，散户占 41%",
        "act": "方向已定＝卖。开盘走，不等反抽；先卖最弱，把仓位/注意力集中到真龙。",
        "anchor": "8.51\n(12-11 最低)",
        "auction": "高开>2%：借量出，9:20 后挂单；平开/小高开：开盘半小时内出，反抽不过均价线即走；低开/平开无承接：竞价直接卖，9:20–9:25 挂低价确保成交。真龙 A 字杀→立即清。",
        "bg": XL_RED_BG, "tx": XL_RED_TX,
    },
    {
        "ord": "②", "name": "百洋股份\n(002696)", "role": "警戒级\n腰斩反抽+机构净卖",
        "snap": "收 7.77，+10.06%，4 天 3 板；换手 16.14%（巨大分歧）；机构专用净卖出约 645 万",
        "act": "警戒级→先减半仓，留一半看次日量能。鱼粉涨价对饲料业务实为成本压力，题材逻辑拧着。",
        "anchor": "7.34\n(12-11 最低)",
        "auction": "强（高开 2%+ 缩量反包、9:20 买盘不撤）：减半暂缓、可保留；中（平开/量一般）：执行减半；弱（低开/放量滞涨/破 7.34）：清仓不等反抽。",
        "bg": XL_YEL_BG, "tx": XL_YEL_TX,
    },
    {
        "ord": "③", "name": "一鸣食品\n(605179)", "role": "食品方向\n高度板(4天3板)",
        "snap": "收 23.71，+10.02%，4 天 3 板；9:32 秒板；主力 +8483 万；PE 246 倍（纯情绪）",
        "act": "持有，但不加权。开板爆量不涨→减；破 5 日线→清。只做龙头分歧，不做加速。",
        "anchor": "22.30\n(12-11 最低)",
        "auction": "只做分歧不做加速：缩量加速/秒板不加仓；开板爆量不涨即减；跌破分时均价线反抽无力走。真龙不主动砍，但只按锚位管。",
        "bg": XL_GRN_BG, "tx": XL_GRN_TX,
    },
    {
        "ord": "④", "name": "峨眉山A\n(000888)", "role": "旅游方向\n空间龙(3板)",
        "snap": "收 14.42，+9.99%，3 板；换手 3.33%（缩量锁仓）；龙虎榜游资+机构买入；MA20=10.87",
        "act": "相对最强，持有+移动止损，不加仓。缩量加速是鱼尾特征，止损上移到成本上方。",
        "anchor": "13.11\n(启动前收盘)",
        "auction": "不追加重仓；开板不回封→走；破 13.11 无条件走。四只里最后处理，但鱼尾不恋战。",
        "bg": XL_GRN_BG, "tx": XL_GRN_TX,
    },
]

for i, s in enumerate(stocks):
    r = 12 + i
    vals = [s["ord"], s["name"], s["role"], s["snap"], s["act"], s["anchor"], s["auction"]]
    for j, v in enumerate(vals, start=1):
        c = ws.cell(row=r, column=j, value=v)
        c.font = Font(name="微软雅黑", size=10.5, color=XL_TEXT)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        c.border = box
    # 顺序列
    ws[f"A{r}"].font = Font(name="微软雅黑", size=14, bold=True, color=s["tx"])
    ws[f"A{r}"].alignment = Alignment(horizontal="center", vertical="center")
    ws[f"A{r}"].fill = PatternFill("solid", fgColor=s["bg"])
    # 股票列（按处理优先级着色）
    ws[f"B{r}"].font = Font(name="微软雅黑", size=11, bold=True, color=s["tx"])
    ws[f"B{r}"].fill = PatternFill("solid", fgColor=s["bg"])
    ws[f"B{r}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws[f"C{r}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws[f"F{r}"].font = Font(name="微软雅黑", size=10.5, bold=True, color=XL_RED_TX)
    ws[f"F{r}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws[f"F{r}"].fill = PatternFill("solid", fgColor=XL_LIGHTER)
    ws.row_dimensions[r].height = 96

note(16, "颜色＝处理优先级（非涨跌）：红=先走、黄=减半、绿=持有管理。锚位为市场参考价，按你的成本价另算 -5%~-7% 硬线。", size=9.5, height=20)

# ===== 三、竞价时间点 =====
band(18, "三、竞价时间点与「低开」判定（9:20 后才是真的）")
auction_rows = [
    ("9:15–9:20", "可挂可撤，虚拟价会变（虚高诱多不作数）——不能据此判低开。"),
    ("9:20–9:25", "不可撤单，真实匹配价≈最终开盘价——判「低开」和挂单就在这里：匹配价低于昨收即低开；挂低价确保成交。"),
    ("9:25", "一次性撮合，开盘价定格。基准：惠发昨收 9.14、百洋 7.77、一鸣 23.71、峨眉山 14.42。"),
    ("低开无承接", "要三条叠加：低开幅度 + 买盘未匹配量是否堆积 + 匹配价是否继续下移。三条都弱＝竞价直接卖。"),
    ("等拉高再卖？", "负期望：赌对低开 2% 多赚约 2%，赌错破锚亏 3%~5%，且惠发最弱、更可能低开低走。折中：竞价先走一半，剩一半设反抽目标（昨收/均价取低），到不了无条件走。"),
]
for i, (k, v) in enumerate(auction_rows):
    r = 19 + i
    ws[f"A{r}"] = k
    ws[f"A{r}"].font = Font(name="微软雅黑", size=10.5, bold=True, color=XL_PRIMARY_DARK)
    ws[f"A{r}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.merge_cells(f"B{r}:G{r}")
    ws[f"B{r}"] = v
    ws[f"B{r}"].font = Font(name="微软雅黑", size=10.5, color=XL_TEXT)
    ws[f"B{r}"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    for col in range(1, COLS + 1):
        ws.cell(row=r, column=col).border = box
        if i % 2 == 0:
            ws.cell(row=r, column=col).fill = PatternFill("solid", fgColor=XL_LIGHTER)
    ws.row_dimensions[r].height = 30 if i != 4 else 46

# ===== 底部备注 =====
note(25, "数据来源：2026-12-11 周五收盘公开行情；数字为作者经验值、全书 0 次回测，用你自己的交易日志校准。本表为粉丝笔记的结构化推演，不构成投资建议，决策与责任在你。", size=9.5, color=XL_GRAY_TX, height=30)

# ===== 打印设置（横向一页） =====
ws.print_area = f"A1:G25"
ws.page_setup.orientation = "landscape"
ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 1
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_options.horizontalCentered = True
ws.page_margins.left = 0.3
ws.page_margins.right = 0.3
ws.page_margins.top = 0.4
ws.page_margins.bottom = 0.4

wb.save("C:/Users/Daijianhao/Desktop/野人哥-Skill_需激活_X-0120/野人哥四票周一操作速查表.xlsx")
print("saved")
