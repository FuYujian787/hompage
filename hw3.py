#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
英伟达年度股东大会PDF翻译 - 精确识别并遮挡英文
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import fitz
from PIL import Image, ImageDraw
import io
import os

# 颜色
NVIDIA_GREEN = RGBColor(0x76, 0xB9, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
BLACK_RGB = (0, 0, 0)

def get_text_blocks(pdf_path, page_num):
    """精确获取PDF页面中所有文本块的坐标"""
    doc = fitz.open(pdf_path)
    page = doc[page_num]
    
    # 获取页面上所有文本块
    blocks = page.get_text("blocks")
    
    doc.close()
    return blocks

def process_page_precise(pdf_path, folder, page_num):
    """精确处理单个页面：只遮挡文本区域"""
    if not os.path.exists(folder):
        os.makedirs(folder)
    
    doc = fitz.open(pdf_path)
    page = doc[page_num]
    
    # 渲染图片
    zoom = 2.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    draw = ImageDraw.Draw(img)
    
    # 获取文本块并遮挡
    blocks = page.get_text("blocks")
    for block in blocks:
        # block格式: [x0, y0, x1, y1, "text", block_no, block_type]
        x0, y0, x1, y1 = block[:4]
        # 转换为像素坐标并稍微扩大一点确保覆盖
        padding = 2
        x1_pixel = int(x1 * zoom) + padding
        y1_pixel = int(y1 * zoom) + padding
        x0_pixel = int(x0 * zoom) - padding
        y0_pixel = int(y0 * zoom) - padding
        
        # 绘制黑色矩形覆盖文本
        draw.rectangle([x0_pixel, y0_pixel, x1_pixel, y1_pixel], fill=BLACK_RGB)
    
    img.save(os.path.join(folder, f"p{page_num+1}.png"))
    doc.close()

# PPT
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

def add_bg(slide, path):
    slide.shapes.add_picture(path, Inches(0), Inches(0), 
                            width=prs.slide_width, height=prs.slide_height)

def add_txt(slide, txt, l, t, w, h, fs=14, bld=False, col=WHITE, alg=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    p = tb.text_frame.paragraphs[0]
    p.text = txt
    p.font.size = Pt(fs)
    p.font.bold = bld
    p.font.color.rgb = col
    p.font.name = "Arial"
    p.alignment = alg
    return tb

def add_paras(slide, lines, l, t, w, h, fs=11):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(fs)
        p.font.color.rgb = WHITE
        p.font.name = "Arial"
        p.space_after = Pt(4)

pdf = "d:/Documents/web程序设计/input.pdf"
out_folder = "d:/Documents/web程序设计/pdf_images"
lyt = prs.slide_layouts[6]

# ========== 第1页：封面 ==========
process_page_precise(pdf, out_folder, 0)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p1.png")

# 直接添加中文，不添加任何装饰
add_txt(slide, "年度股东大会", 0.5, 3.0, 12, 1.5, 60, True, alg=PP_ALIGN.CENTER)
add_txt(slide, "2025年6月25日", 0.5, 4.5, 12, 0.8, 32, alg=PP_ALIGN.CENTER)

# ========== 第2页：前瞻性声明 ==========
process_page_precise(pdf, out_folder, 1)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p2.png")
add_txt(slide, "前瞻性声明", 0.5, 0.3, 5, 0.8, 28, True)
add_paras(slide, [
    "本演示文稿中的某些事项，包括但不限于以下陈述：对NVIDIA产品、服务和技术增长、性能和收益的期望，以及相关趋势和驱动因素；对NVIDIA产品、服务和技术供需的期望，以及相关事项包括库存、生产和分销；我们的财务状况；预测的市场增长和趋势、市场机会、需求和增长驱动因素；我们的财务和业务展望；对NVIDIA第三方安排的期望，包括与合作伙伴的协作；第三方采用我们的产品和技术的期望；对技术发展和相关趋势及驱动因素的期望；对AI及相关行业的期望；以及其他非历史事实的陈述，",
    '均为1933年《证券法》第27A条和1934年《证券交易法》第21E条含义内的前瞻性陈述，这些陈述受上述条款创建的"安全港"保护，基于管理层的信念和假设以及管理层目前可获得的信息，并受风险和不确定性的影响，可能导致结果与预期存在重大差异。',
    "可能导致实际结果与预期存在重大差异的重要因素包括：全球经济和政治状况；NVIDIA依赖第三方制造、组装、封装和测试NVIDIA产品；技术发展和竞争的影响；新产品和技术的开发或NVIDIA现有产品和技术的增强；市场对NVIDIA产品或合作伙伴产品的接受度；设计、制造或软件缺陷；消费者偏好或需求的变化；行业标准和接口的变化；NVIDIA产品或技术集成到系统中时性能意外下降；以及适用的法律法规变化，以及NVIDIA不时向证券交易委员会（SEC）提交的最新报告（包括但不限于10-K表格年度报告和10-Q表格季度报告）中详述的其他因素。SEC报告副本发布在公司网站上，可从NVIDIA免费获取。这些前瞻性陈述并非未来业绩的保证，仅截至本演示文稿日期有效，除法律要求外，NVIDIA不承担更新这些前瞻性陈述以反映未来事件或情况的任何义务。",
    "本文描述的产品和功能许多仍处于不同阶段，将在可用时提供。本文中的陈述无意也不应被解释为承诺、保证或法律义务，所述产品的任何特性或功能的开发、发布和时间安排可能会发生变化，完全由NVIDIA自行决定。NVIDIA对未能交付或延迟交付本文所述的任何产品、特性或功能不承担任何责任。"
], 0.5, 1.1, 12, 5.8, 10)

# ========== 第3页：欢迎 ==========
process_page_precise(pdf, out_folder, 2)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p3.png")
add_txt(slide, "欢迎", 0, 2.8, 13.333, 1.5, 60, True, alg=PP_ALIGN.CENTER)

# ========== 第4页：议程 ==========
process_page_precise(pdf, out_folder, 3)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p4.png")

# 直接添加中文，不添加绿色背景
add_txt(slide, "议程", 6.8, 0.6, 5, 1, 48, True)
items = [("1.", "会议开幕及程序事项"), ("2.", "提案及投票"), ("3.", "Jensen Huang，创始人兼CEO，业务更新"), ("4.", "投票初步结果及休会"), ("5.", "问答环节")]
y = 1.6
for n, t in items:
    add_txt(slide, n, 6.8, y, 0.8, 0.7, 26, False, NVIDIA_GREEN)
    add_txt(slide, t, 7.5, y, 5.5, 0.7, 26)
    y += 1.0

# ========== 第5页：管理层提案 ==========
process_page_precise(pdf, out_folder, 4)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p5.png")
add_txt(slide, "管理层提案", 0, 0.4, 13.333, 1, 44, True, alg=PP_ALIGN.CENTER)
props = [("提案 1", "选举13名董事，任期至2026年年度股东大会"), ("提案 2", "批准2025财年高管薪酬（如委托声明书中披露）"), ("提案 3", "批准普华永道作为2026财年独立注册会计师事务所"), ("提案 4", "批准修订并重述公司章程，删除所有超级多数条款")]
y = 1.4
for n, t in props:
    add_txt(slide, n, 0.6, y, 1.8, 0.6, 22, True, NVIDIA_GREEN)
    add_txt(slide, t, 2.4, y, 10, 0.6, 22)
    y += 1.15

# ========== 第6页：股东提案5 ==========
process_page_precise(pdf, out_folder, 5)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p6.png")
add_txt(slide, "股东提案", 0.5, 0.4, 5, 1, 36, True)
add_txt(slide, "提案 5", 0.5, 1.5, 2, 0.6, 26, True, NVIDIA_GREEN)
add_txt(slide, "批准股东提案，取消召开特别股东大会的持股期限要求", 0.5, 2.2, 12, 1.3, 22)
add_txt(slide, "主要提案人", 0.5, 3.8, 4, 0.5, 18, True)
add_txt(slide, "John Chevedden", 0.5, 4.3, 12, 0.5, 18)

# ========== 第7页：股东提案6 ==========
process_page_precise(pdf, out_folder, 6)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p7.png")
add_txt(slide, "股东提案", 0.5, 0.4, 5, 1, 36, True)
add_txt(slide, "提案 6", 0.5, 1.5, 2, 0.6, 26, True, NVIDIA_GREEN)
add_txt(slide, "批准股东提案，采用新的董事选举辞职治理政策", 0.5, 2.2, 12, 1.3, 22)
add_txt(slide, "主要提案人", 0.5, 3.8, 4, 0.5, 18, True)
add_txt(slide, "纽约市木匠养老基金", 0.5, 4.3, 12, 0.5, 18)

# ========== 第8页：股东提案7 ==========
process_page_precise(pdf, out_folder, 7)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p8.png")
add_txt(slide, "股东提案", 0.5, 0.4, 5, 1, 36, True)
add_txt(slide, "提案 7", 0.5, 1.5, 2, 0.6, 26, True, NVIDIA_GREEN)
add_txt(slide, "批准股东提案，修改现有员工数据报告", 0.5, 2.2, 12, 1.3, 22)
add_txt(slide, "主要提案人", 0.5, 3.8, 4, 0.5, 18, True)
add_txt(slide, "Trillium ESG全球股票基金", 0.5, 4.3, 12, 0.5, 18)

# ========== 第9页：业务更新 ==========
process_page_precise(pdf, out_folder, 8)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p9.png")
add_txt(slide, "业务更新", 0, 2.8, 13.333, 1.5, 54, True, alg=PP_ALIGN.CENTER)

# ========== 第10页：NVIDIA转型 ==========
process_page_precise(pdf, out_folder, 9)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p10.png")
add_txt(slide, "NVIDIA转型", 0, 2.3, 13.333, 1.5, 44, True, alg=PP_ALIGN.CENTER)
add_txt(slide, "从GPU芯片到AI基础设施", 0, 3.8, 13.333, 1, 28, alg=PP_ALIGN.CENTER)

# ========== 第11页：新的工业革命 ==========
process_page_precise(pdf, out_folder, 10)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p11.png")
add_txt(slide, "一场新的工业革命", 0, 0.3, 13.333, 1.2, 44, True, alg=PP_ALIGN.CENTER)

# ========== 第12页：FY25业绩 ==========
process_page_precise(pdf, out_folder, 11)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p12.png")
add_txt(slide, "FY25 业绩", 0, 0.3, 13.333, 1.2, 40, True, alg=PP_ALIGN.CENTER)

# 表格
tbl = slide.shapes.add_table(5, 4, Inches(1.5), Inches(1.3), Inches(10.5), Inches(3.5)).table
for i, w in enumerate([3.5, 2.5, 2.5, 2.5]):
    tbl.columns[i].width = Inches(w)
data = [["", "FY24", "FY25", "同比"], ["收入", "$60.9B", "$130.5B", "增长 114%"], ["毛利率", "72.7%", "75.0%", "增长 2.3 个百分点"], ["营业收入", "$33.0B", "$81.5B", "增长 147%"], ["摊薄每股收益*", "$1.19", "$2.94", "增长 147%"]]
for i, row in enumerate(data):
    for j, txt in enumerate(row):
        c = tbl.cell(i, j)
        c.text = txt
        for p in c.text_frame.paragraphs:
            p.font.size = Pt(15)
            p.font.name = "Arial"
            if i == 0:
                p.font.bold = True
                p.font.color.rgb = WHITE
                p.alignment = PP_ALIGN.CENTER
            else:
                p.font.color.rgb = WHITE
                p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
for j in range(4):
    tbl.cell(0, j).fill.solid()
    tbl.cell(0, j).fill.fore_color.rgb = RGBColor(0x66, 0x66, 0x66)
for r in tbl.rows:
    for c in r.cells:
        c.fill.solid()
        c.fill.fore_color.rgb = BLACK
        c.vertical_anchor = MSO_ANCHOR.MIDDLE

add_txt(slide, "（GAAP）", 0, 5.0, 13.333, 0.5, 14, alg=PP_ALIGN.CENTER)
add_txt(slide, "*所有每股金额均已追溯调整，以反映2024年6月7日生效的十比一股票分割", 0.5, 6.3, 12.5, 0.4, 9, alg=PP_ALIGN.CENTER)

# ========== 第13页：空白页 ==========
process_page_precise(pdf, out_folder, 12)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p13.png")

# ========== 第14页：GB300 NVL72 ==========
process_page_precise(pdf, out_folder, 13)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p14.png")
add_txt(slide, "GB300 NVL72", 7.3, 0.4, 5, 0.5, 20)
add_txt(slide, "Grace Blackwell NVL72", 7.3, 3.0, 5.5, 1, 38, True)
add_txt(slide, '"一台会思考的机器"', 7.3, 4.1, 5.5, 0.8, 28)

# ========== 第15页：统一架构 ==========
process_page_precise(pdf, out_folder, 14)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p15.png")
add_txt(slide, "统一架构——从云端AI、企业AI、个人AI到边缘AI", 0.5, 0.2, 12, 0.7, 18)

# ========== 第16页：空白页 ==========
process_page_precise(pdf, out_folder, 15)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p16.png")

# ========== 第17页：工业革命总结 ==========
process_page_precise(pdf, out_folder, 16)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p17.png")
add_txt(slide, "一场新的工业革命", 0, 0.3, 13.333, 1.2, 44, True, alg=PP_ALIGN.CENTER)

# ========== 第18页：投票初步结果 ==========
process_page_precise(pdf, out_folder, 17)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p18.png")
add_txt(slide, "投票初步结果", 0, 2.2, 13.333, 1.2, 48, True, alg=PP_ALIGN.CENTER)
add_txt(slide, "及休会", 0, 3.5, 13.333, 0.8, 32, alg=PP_ALIGN.CENTER)

# ========== 第19页：问答环节 ==========
process_page_precise(pdf, out_folder, 18)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p19.png")
add_txt(slide, "问答环节", 0, 2.8, 13.333, 1.5, 54, True, alg=PP_ALIGN.CENTER)

# ========== 第20页：空白页 ==========
process_page_precise(pdf, out_folder, 19)
slide = prs.slides.add_slide(lyt)
add_bg(slide, f"{out_folder}/p20.png")

# 保存
prs.save("d:/Documents/web程序设计/hw3.pptx")
print("完成！")
