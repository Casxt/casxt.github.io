"""Redraw the beverage research figures from the distributed CSV data."""

import argparse
import csv
import io
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, ticker
from matplotlib.lines import Line2D
from PIL import Image


PALETTE = {
    "农夫山泉": "#176844", "华润饮料": "#136080", "康师傅": "#ac4e24",
    "Bear": "#a95131", "Base": "#216b83", "Bull": "#3b7d4c",
    "纯净水": "#156281", "天然水": "#22794e", "天然矿泉水": "#935495",
    "其他饮用水": "#976019", "合计": "#273d4b", "中大瓶": "#23704f",
    "小瓶": "#156281", "桶装": "#a14e27", "历史": "#324758",
}
COMPANIES = ("华润饮料", "农夫山泉", "康师傅")
SURFACE, INK, MUTED, GRID = "#fbfcfa", "#173248", "#4e6370", "#d5e0e0"
STYLES = ("o", "s", "^", "D", "v", "p")


def set_font(argument):
    if argument:
        font_manager.fontManager.addfont(argument)
        family = font_manager.FontProperties(fname=argument).get_name()
    else:
        installed = {font.name for font in font_manager.fontManager.ttflist}
        family = next((name for name in ("Noto Sans CJK SC", "Heiti TC", "Microsoft YaHei", "SimHei")
                       if name in installed), None)
        if not family:
            raise SystemExit("Install a CJK font or use --font /path/to/font.ttc.")
    plt.rcParams.update({"font.family": family, "axes.unicode_minus": False,
                         "font.size": 14, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})


def load(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def values(data, figure, series, phase):
    return {int(row["period"]): float(row["value"]) for row in data
            if row["figure"] == figure and row["series"] == series and row["phase"] == phase}


def add_year_axis(ax, years, percentages):
    ax.set_xticks(years, [str(year) for year in years])
    ax.tick_params(axis="both", length=0, labelsize=12)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, min_n_ticks=4))
    if percentages:
        ax.yaxis.set_major_formatter(ticker.PercentFormatter(100, decimals=0))


def style(ax):
    ax.set_facecolor(SURFACE)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=.7)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)


def base_figure(title, subtitle, footer, height=4.8):
    fig, ax = plt.subplots(figsize=(8, height))
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=.12, right=.95, top=.69, bottom=.19)
    fig.text(.08, .94, title, va="top", fontsize=23, color=INK)
    fig.text(.08, .85, subtitle, va="top", fontsize=13.5, color=MUTED)
    fig.text(.08, .075, footer, va="top", fontsize=11, color=MUTED)
    style(ax)
    return fig, ax


def finish(fig, destination):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=135, facecolor=SURFACE)
    buffer.seek(0)
    with Image.open(buffer) as image:
        image.convert("RGB").save(destination, format="WEBP", lossless=True, method=6)
    plt.close(fig)


def plot_values(ax, points, color, marker, line):
    ax.plot(list(points), list(points.values()), color=color, marker=marker, linestyle=line,
            markerfacecolor=SURFACE, markeredgewidth=1.3, linewidth=2.25, markersize=5.2)


def line_figure(data, destination, metric, title, subtitle, footer, series=COMPANIES,
                historical=True, forecast=True, upper=None, lower=0, years=None):
    fig, ax = base_figure(title, subtitle, footer)
    years = years or ([2022, 2025, 2028, 2031, 2034, 2036] if forecast else [2022, 2023, 2024, 2025])
    last_actual, first_year = 2025, years[0]
    add_year_axis(ax, years, percentages=True)
    if forecast and historical:
        ax.axvspan(last_actual + .5, years[-1] + .35, color="#e9f1ef", zorder=0)
    if lower < 0:
        ax.axhline(0, color="#80939c", linewidth=1.1)
    handles = []
    for index, name in enumerate(series):
        color, marker = PALETTE[name], STYLES[index]
        observed = values(data, metric, name, "actual")
        predicted = values(data, metric, name, "forecast")
        if historical and observed:
            plot_values(ax, observed, color, marker, "-")
        if forecast and predicted:
            anchor = {last_actual: observed[last_actual]} if last_actual in observed else {}
            plot_values(ax, anchor | predicted, color, marker, "--" if historical else "-")
        handles.append(Line2D([], [], color=color, marker=marker, linestyle="none", label=name,
                              markerfacecolor=SURFACE, markersize=7))
    fig.legend(handles=handles, ncol=min(5, len(handles)), loc="upper left", bbox_to_anchor=(.068, .805),
               frameon=False, columnspacing=1.1, handletextpad=.15, fontsize=12)
    ax.set_xlim(first_year - .25, years[-1] + .35)
    ax.set_ylim(lower, upper)
    finish(fig, destination)


def profit_figure(data, destination):
    fig, axes = plt.subplots(nrows=3, sharex=True, figsize=(8, 9.6))
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=.12, right=.95, top=.78, bottom=.12, hspace=.52)
    fig.text(.08, .96, "归母利润的三种情景", va="top", fontsize=23, color=INK)
    fig.text(.08, .908, "人民币亿元｜2021–25 实际，2026–31 情景，分图纵轴不同", va="top", fontsize=13.5, color=MUTED)
    figure_keys = ("历史", "Bear", "Base", "Bull")
    figure_labels = ("实际", "悲观", "基准", "乐观")
    figure_lines = ("-", ":", "--", "-.")
    fig.legend(handles=[Line2D([], [], color=PALETTE[key], linestyle=line, label=label, linewidth=2.5)
                        for key, label, line in zip(figure_keys, figure_labels, figure_lines)],
               ncol=4, loc="upper left", bbox_to_anchor=(.068, .88), frameon=False, fontsize=12)
    for ax, name in zip(axes, COMPANIES):
        style(ax)
        ax.set_title(name, loc="left", color=INK, fontsize=15, pad=6)
        ax.axvspan(2025.5, 2031.3, color="#e9f1ef", zorder=0)
        actual = values(data, "profit", name, "actual")
        plot_values(ax, actual, PALETTE["历史"], "o", "-")
        for key, line in zip(figure_keys[1:], figure_lines[1:]):
            predicted = {2025: actual[2025]} | {
                y: val for y, val in values(data, "profit", name, key).items() if y <= 2031
            }
            plot_values(ax, predicted, PALETTE[key], None, line)
        ax.set_xlim(2020.75, 2031.3)
        ax.set_ylim(bottom=0)
        add_year_axis(ax, [2021, 2023, 2025, 2027, 2029, 2031], percentages=False)
    fig.text(.08, .055, "资料：公司财报及本文预测，基准日 2026-11-27。", va="top", fontsize=11, color=MUTED)
    finish(fig, destination)


def optional_figures(data, output):
    available = {row["figure"] for row in data}
    if "company_water_yoy" in available:
        line_figure(data, output / "company-water-revenue-growth.webp", "company_water_yoy",
                    "包装水厂家收入同比", "实线为年度实绩，虚线为基准预测｜单位 %",
                    "资料：公司年报、业绩会材料及本文预测。康师傅水仅画已披露历史。",
                    years=[2021, 2023, 2025, 2027, 2030, 2033, 2036], lower=-25, upper=45)
    if "water_sizes" in available:
        line_figure(data, output / "cr-water-size-growth.webp", "water_sizes", "华润各规格包装水收入同比",
                    "小瓶不超过 1L；中大瓶 1–15L；桶装 18.9L｜单位 %",
                    "资料：华润招股书、全年业绩；同季实际另见正文。",
                    series=("小瓶", "中大瓶", "桶装"), forecast=False, lower=-30, upper=30,
                    years=[2022, 2023, 2024, 2025])
    if "industry_growth" in available:
        line_figure(data, output / "water-category-growth-scenario.webp", "industry_growth",
                    "分水种零售额增长情景", "2027–2031 基准假设的同比增速｜单位 %",
                    "来源：本文情景。分组按零售额加权，2026 指数起点为 100。",
                    series=("纯净水", "天然水", "天然矿泉水", "其他饮用水", "合计"),
                    historical=False, years=[2027, 2028, 2029, 2030, 2031], lower=-2, upper=6)
    if "industry_cagr" in available:
        bar_figure(data, output / "water-category-historical-growth.webp", "industry_cagr",
                   "全国分水种历史零售增速", "两份招股书中的年均零售额增速｜单位 %",
                   "注：2018–23 的其他与天然水合并，天然水无独立观察。",
                   ("2014–19", "2018–23"),
                   ("包装水", "纯净水", "天然水", "天然矿泉水", "其他饮用水"), (-13, 35))
    if "retail_share" in available:
        bar_figure(data, output / "water-retail-sample-share.webp", "retail_share",
                   "包装水线下样本份额", "2024 年 11 月至 2025 年 10 月｜零售额份额约数 %",
                   "来源：马上赢 MSY150 公开散点图读数。范围为样本门店。",
                   ("滚动12个月",), ("农夫山泉", "怡宝", "景田", "娃哈哈", "康师傅", "今麦郎"), (0, 35))
    if "entry_price_index" in available:
        bar_figure(data, output / "holding-return-threshold.webp", "entry_price_index",
                   "目标回报对应的买价", "2026-11-27 收盘价为 100｜基准与按时全额股息",
                   "来源：本文估值模型。股息示例扣税 20%，于 2031 年末退出。",
                   ("11% 年化", "15% 年化"), COMPANIES, (0, 115), reference=100)


def bar_figure(data, destination, figure, title, subtitle, footer, phases, ordered_groups, limits, reference=None):
    fig, ax = base_figure(title, subtitle, footer)
    fig.subplots_adjust(left=.25, right=.94, top=.70, bottom=.17)
    ax.grid(visible=False, axis="y")
    ax.grid(axis="x", color=GRID, linewidth=.7)
    ax.set_yticks(range(len(ordered_groups)), ordered_groups, fontsize=13)
    ax.invert_yaxis()
    ax.tick_params(axis="both", length=0, labelsize=12)
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=5))
    ax.xaxis.set_major_formatter(ticker.PercentFormatter(100, decimals=0))
    ax.set_xlim(*limits)
    base = {group: i for i, group in enumerate(ordered_groups)}
    width = .27 if len(phases) > 1 else .53
    handles = []
    if limits[0] < 0:
        ax.axvline(0, color="#80939c", linewidth=1.1)
    if reference is not None:
        ax.axvline(reference, color="#80939c", linewidth=1.1, linestyle="--")
        ax.text(reference + 1, -.58, "收盘", color=MUTED, fontsize=10)
    for index, phase in enumerate(phases):
        color = ("#156281", "#b26c2d")[index]
        offset = (index - (len(phases) - 1) / 2) * (width + .06)
        subset = [row for row in data if row["figure"] == figure and row["phase"] == phase]
        for row in subset:
            y, quantity = base[row["series"]] + offset, float(row["value"])
            ax.barh(y, quantity, height=width, color=color)
            direction = 1 if quantity >= 0 else -1
            ax.text(quantity + direction * (limits[1] - limits[0]) * .013, y,
                    f"{quantity:.1f}", ha="left" if direction == 1 else "right",
                    va="center", color=INK, fontsize=12.5)
        handles.append(Line2D([], [], color=color, linewidth=4, label=phase))
    if len(handles) > 1:
        fig.legend(handles=handles, ncol=len(handles), loc="upper left", bbox_to_anchor=(.07, .81),
                   frameon=False, fontsize=12)
    finish(fig, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(__file__).with_name("figure-data.csv"))
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--font", default=os.environ.get("BEVERAGE_CHART_FONT"))
    args = parser.parse_args()
    set_font(args.font)
    data = load(args.data)
    line_figure(data, args.output / "return-on-equity.webp", "roe", "归母 ROE",
                "实线为年度实绩，虚线为基准留存情景｜单位 %",
                "资料：公司财报及本文基准预测，基准日 2026-11-27。", upper=55)
    line_figure(data, args.output / "asset-side-roic.webp", "roic_asset_proxy", "资产侧 ROIC 代理",
                "实线为年度实绩，虚线为基准预测｜单位 %",
                "资料：公司财报及预测。康师傅历史全年缺严格贸易营运资本。", upper=85)
    line_figure(data, args.output / "financing-side-roic.webp", "roic_financing_proxy", "融资侧 ROIC 历史敏感性",
                "现金及已识别非经营资产广扣｜年度实绩，单位 %",
                "资料：公司财报。华润 2022–23 年一端分母非正，留空。",
                forecast=False, upper=185)
    profit_figure(data, args.output / "profit-scenarios.webp")
    optional_figures(data, args.output)


if __name__ == "__main__":
    main()
