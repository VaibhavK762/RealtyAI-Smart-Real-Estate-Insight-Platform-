import os
import sys
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def build_template_presentation():
    template_path = "documentations/Presentation format (2).pptx"
    prs = Presentation(template_path)

    # Reset extra slides to ensure exact 15-slide output without duplication
    sldIdLst = prs.slides._sldIdLst
    for i in range(len(prs.slides) - 1, 0, -1):
        rId = sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del sldIdLst[i]

    # Theme Color Definitions aligned with template aesthetics
    NAVY = RGBColor(15, 23, 42)          # #0F172A - Headers & Accents
    BLUE = RGBColor(30, 58, 138)         # #1E3A8A - Subheaders & Primary Titles
    TEAL = RGBColor(13, 148, 136)        # #0D9488 - Highlights
    DARK_TEXT = RGBColor(30, 41, 59)     # #1E293B - Justified Body Text
    MUTED_TEXT = RGBColor(100, 116, 139) # #64748B - Muted Captions
    CARD_BG = RGBColor(248, 250, 252)    # #F8FAFC - Card Background
    LIGHT_BLUE_BG = RGBColor(240, 246, 255) # Light Blue Accent Container
    CARD_BORDER = RGBColor(203, 213, 225)

    FONT_FAMILY = "Times New Roman"

    # Helper function to style a title shape
    def style_title(shape, title_text):
        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.1)
        tf.margin_top = Inches(0.05)
        p = tf.paragraphs[0]
        p.text = title_text
        p.alignment = PP_ALIGN.LEFT
        p.font.name = FONT_FAMILY
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = NAVY

    # Helper function to add slide page numbers on template slides
    def add_page_number(slide, current_page, total_pages=15):
        pg_box = slide.shapes.add_textbox(Inches(7.8), Inches(6.9), Inches(1.8), Inches(0.35))
        pg_tf = pg_box.text_frame
        pg_p = pg_tf.paragraphs[0]
        pg_p.text = f"Page {current_page} of {total_pages}"
        pg_p.alignment = PP_ALIGN.RIGHT
        pg_p.font.name = FONT_FAMILY
        pg_p.font.size = Pt(10)
        pg_p.font.bold = True
        pg_p.font.color.rgb = NAVY

        footer_box = slide.shapes.add_textbox(Inches(0.67), Inches(6.9), Inches(6.5), Inches(0.35))
        f_tf = footer_box.text_frame
        f_p = f_tf.paragraphs[0]
        f_p.text = "Jaypee University of Engineering & Technology, Guna  |  Department of CSE"
        f_p.alignment = PP_ALIGN.LEFT
        f_p.font.name = FONT_FAMILY
        f_p.font.size = Pt(9)
        f_p.font.color.rgb = MUTED_TEXT

    # Helper to add styled cards
    def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
        return card

    # Helper function to add formatted justified text box
    def add_formatted_textbox(slide, left, top, width, height, paragraphs_data):
        txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = txBox.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.08)
        tf.margin_right = Inches(0.08)
        tf.margin_top = Inches(0.08)
        tf.margin_bottom = Inches(0.08)

        for i, pdata in enumerate(paragraphs_data):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            
            p.text = pdata.get("text", "")
            p.alignment = pdata.get("align", PP_ALIGN.JUSTIFY)
            p.font.name = FONT_FAMILY
            p.font.size = Pt(pdata.get("size", 11))
            p.font.bold = pdata.get("bold", False)
            p.font.color.rgb = pdata.get("color", DARK_TEXT)
            if pdata.get("space_after"):
                p.space_after = Pt(pdata.get("space_after"))
            if pdata.get("space_before"):
                p.space_before = Pt(pdata.get("space_before"))

        return txBox

    # =========================================================================
    # SLIDE 1: TEMPLATE TITLE SLIDE
    # =========================================================================
    slide1 = prs.slides[0]
    
    for s in slide1.shapes:
        if s.name == "Title 1" and s.has_text_frame:
            tf = s.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = "Realty_AI: Smart Real Estate Insight Platform"
            p.font.name = FONT_FAMILY
            p.font.size = Pt(22)
            p.font.bold = True
            p.font.color.rgb = NAVY
            p.alignment = PP_ALIGN.CENTER
        
        elif s.name == "Subtitle 2" and s.has_text_frame:
            tf = s.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = "Jaypee University of Engineering & Technology, Guna"
            p.font.name = FONT_FAMILY
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = BLUE
            p.alignment = PP_ALIGN.CENTER
        
        elif s.name == "TextBox 3" and s.has_text_frame:
            tf = s.text_frame
            tf.word_wrap = True
            students = [
                ("by:", True, BLUE, 12),
                ("• Student 1 (Er No. 211B001)", False, DARK_TEXT, 11),
                ("• Student 2 (Er No. 211B002)", False, DARK_TEXT, 11),
                ("• Student 3 (Er No. 211B003)", False, DARK_TEXT, 11)
            ]
            for idx, (st_text, is_b, color, sz) in enumerate(students):
                p = tf.paragraphs[idx] if idx < len(tf.paragraphs) else tf.add_paragraph()
                p.text = st_text
                p.font.name = FONT_FAMILY
                p.font.size = Pt(sz)
                p.font.bold = is_b
                p.font.color.rgb = color

        elif s.name == "TextBox 4" and s.has_text_frame:
            tf = s.text_frame
            tf.word_wrap = True
            guides = [
                ("Under the supervision of:", True, BLUE, 12),
                ("", False, DARK_TEXT, 10),
                ("Faculty Supervisor / Guide Name", True, NAVY, 11)
            ]
            for idx, (g_text, is_b, color, sz) in enumerate(guides):
                p = tf.paragraphs[idx] if idx < len(tf.paragraphs) else tf.add_paragraph()
                p.text = g_text
                p.font.name = FONT_FAMILY
                p.font.size = Pt(sz)
                p.font.bold = is_b
                p.font.color.rgb = color

    add_page_number(slide1, 1, 15)

    content_layout = prs.slide_layouts[1]

    def build_slide(title_text, page_num):
        slide = prs.slides.add_slide(content_layout)

        # Clear default text in content placeholders
        for s in slide.shapes:
            if s.name.startswith("Content") and s.has_text_frame:
                s.text_frame.text = ""

        title_shape = None
        for s in slide.shapes:
            if s.name.startswith("Title") and s.has_text_frame:
                title_shape = s
                break
        
        if title_shape:
            style_title(title_shape, title_text)
        else:
            tb = slide.shapes.add_textbox(Inches(0.67), Inches(0.25), Inches(8.66), Inches(0.8))
            style_title(tb, title_text)

        add_page_number(slide, page_num, 15)
        return slide

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT (Why & What it Solves in Points)
    # =========================================================================
    slide2 = build_slide("2. Problem Statement: Why & What Realty_AI Solves", 2)
    
    add_card(slide2, 0.67, 1.25, 4.2, 5.4, LIGHT_BLUE_BG, BLUE)
    c1_title = slide2.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(3.94), Inches(0.4))
    c1_p = c1_title.text_frame.paragraphs[0]
    c1_p.text = "WHY THIS PROBLEM IS IMPORTANT"
    c1_p.font.name = FONT_FAMILY
    c1_p.font.size = Pt(13)
    c1_p.font.bold = True
    c1_p.font.color.rgb = BLUE

    why_data = [
        {"text": "• Inadequacy of Traditional Valuation Models:", "bold": True, "size": 11, "color": NAVY, "space_before": 4, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Traditional real estate models rely exclusively on static tabular features (e.g. square footage, room count), completely ignoring physical surrounding quality, solar arrays, green vegetation, pools, and satellite visual context.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• High Cost & Subjectivity of Manual Appraisals:", "bold": True, "size": 11, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Manual property inspection is expensive, time-consuming, geographically constrained, and prone to human cognitive bias or market inconsistency.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Disconnected Geospatial & Visual Intelligence:", "bold": True, "size": 11, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Buyers and financial institutions lack a unified intelligent platform merging interior structural parameters with satellite visual object detection and spatial liveability metrics.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide2, 0.8, 1.75, 3.94, 4.7, why_data)

    add_card(slide2, 5.13, 1.25, 4.2, 5.4, CARD_BG, TEAL)
    c2_title = slide2.shapes.add_textbox(Inches(5.26), Inches(1.35), Inches(3.94), Inches(0.4))
    c2_p = c2_title.text_frame.paragraphs[0]
    c2_p.text = "WHAT REALTY_AI SOLVES"
    c2_p.font.name = FONT_FAMILY
    c2_p.font.size = Pt(13)
    c2_p.font.bold = True
    c2_p.font.color.rgb = TEAL

    what_data = [
        {"text": "• Multi-Modal Automated Price Prediction:", "bold": True, "size": 11, "color": NAVY, "space_before": 4, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Fuses structured XGBoost regression (trained on Ames Housing data) with satellite computer vision (YOLOv8 + OpenCV HSV) to deliver instant multi-source property pricing.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Automated Aerial Feature Extraction:", "bold": True, "size": 11, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Instantly detects visual micro-amenities (pools, solar arrays, tennis courts, gardens, parking spaces, boats) directly from satellite imagery using deep learning.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Liveability Index & Proximity Engine:", "bold": True, "size": 11, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Calculates an automated 0–100 Liveability Index using Haversine distance and Fibonacci spiral radial search grids for healthcare, education, transport, and commercial access.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide2, 5.26, 1.75, 3.94, 4.7, what_data)

    # =========================================================================
    # SLIDE 3: INTRODUCTION & OBJECTIVES
    # =========================================================================
    slide3 = build_slide("1. Introduction & Project Objectives", 3)

    add_card(slide3, 0.67, 1.25, 8.66, 1.3, LIGHT_BLUE_BG, BLUE)
    intro_data = [
        {"text": "Executive Project Overview", "bold": True, "size": 12, "color": BLUE, "space_after": 2, "align": PP_ALIGN.LEFT},
        {"text": "Realty_AI is a multi-modal real estate intelligence platform bridging tabular property regression and satellite computer vision. By combining machine learning tree ensembles with object detection algorithms, Realty_AI delivers multi-dimensional market valuations, visual property auditing, and automated neighborhood walkability analysis.", "bold": False, "size": 10, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide3, 0.8, 1.32, 8.4, 1.15, intro_data)

    objs = [
        ("Objective 1: High-Precision Tabular ML", "Develop an XGBoost regression model trained on detailed structural features (quality, square footage, age) achieving R² > 0.90 and MAPE < 10%."),
        ("Objective 2: Aerial Vision Feature Discovery", "Deploy YOLOv8 CNN object detection and OpenCV HSV color space segmentation on satellite imagery to detect pools, solar panels, tennis courts, and parking."),
        ("Objective 3: Dynamic Spatial Liveability Engine", "Implement Haversine trigonometry and Fibonacci spiral sampling algorithms to locate surrounding infrastructure and compute an objective 0–100 Liveability Index."),
        ("Objective 4: Production Web Architecture", "Integrate a high-performance FastAPI ASGI backend with a modern React geospatial frontend featuring interactive Leaflet maps and real-time bounding box overlays.")
    ]

    for idx, (title, desc) in enumerate(objs):
        row = idx // 2
        col = idx % 2
        left = 0.67 + col * 4.43
        top = 2.7 + row * 2.05

        add_card(slide3, left, top, 4.23, 1.9, CARD_BG, TEAL)
        o_data = [
            {"text": title, "bold": True, "size": 11, "color": NAVY, "space_after": 4, "align": PP_ALIGN.LEFT},
            {"text": desc, "bold": False, "size": 10, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide3, left + 0.1, top + 0.1, 4.03, 1.7, o_data)

    # =========================================================================
    # SLIDE 4: LITERATURE REVIEW (PART 1)
    # =========================================================================
    slide4 = build_slide("3. Literature Review (Part 1): Existing Research", 4)

    lit_cards = [
        ("1. Hedonic Pricing Models", "Rosen (1974); Case & Shiller (1989)",
         "Foundational real estate economics literature established the Hedonic Pricing Model, decomposing property prices into structural, locational, and environmental characteristics using linear regression.",
         "Limitations: Confirmed structural area and neighborhood quality as primary price determinants, but failed to capture complex non-linear feature interactions."),
        
        ("2. Tree-Ensemble Tabular ML", "De Cock (2011); Chen & Guestrin (2016)",
         "Ames Housing dataset introduction and modern gradient boosting frameworks (XGBoost). Research proved decision tree ensembles outperform classical linear regression.",
         "Limitations: Achieved high precision on tabular parameters, but remained entirely blind to physical exterior visual attributes (roof conditions, solar panels)."),
        
        ("3. Satellite Computer Vision", "Jean et al. (2016); Law et al. (2019)",
         "Leveraged Deep Convolutional Neural Networks (CNNs) on satellite imagery to estimate economic indicators, poverty rates, and urban neighborhood characteristics.",
         "Limitations: Successfully proved that satellite imagery contains economic signals, but focused on broad regional classification rather than precise single-property valuation.")
    ]

    for idx, (title, author, body, findings) in enumerate(lit_cards):
        left = 0.67 + idx * 2.95
        add_card(slide4, left, 1.25, 2.76, 5.4, CARD_BG, BLUE)

        card_data = [
            {"text": title, "bold": True, "size": 11, "color": BLUE, "space_after": 2, "align": PP_ALIGN.LEFT},
            {"text": author, "bold": True, "size": 10, "color": TEAL, "space_after": 6, "align": PP_ALIGN.LEFT},
            {"text": body, "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
            {"text": findings, "bold": False, "size": 9.5, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide4, left + 0.1, 1.35, 2.56, 5.1, card_data)

    # =========================================================================
    # SLIDE 5: LITERATURE REVIEW (PART 2)
    # =========================================================================
    slide5 = build_slide("3. Literature Review (Part 2): Gaps & Solution", 5)

    add_card(slide5, 0.67, 1.25, 4.2, 5.4, LIGHT_BLUE_BG, BLUE)
    g1_title = slide5.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(3.94), Inches(0.4))
    g1_p = g1_title.text_frame.paragraphs[0]
    g1_p.text = "Gaps & Limitations in Existing Work"
    g1_p.font.name = FONT_FAMILY
    g1_p.font.size = Pt(13)
    g1_p.font.bold = True
    g1_p.font.color.rgb = BLUE

    gaps_data = [
        {"text": "1. Single-Modality Data Bottleneck:", "bold": True, "size": 11, "color": NAVY, "space_before": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "Commercial real estate tools rely purely on submitted tabular attributes, ignoring visual external assets like swimming pools, tennis courts, solar panels, and boat docks.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "2. Euclidean Distance Distortions:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Standard spatial API implementations use simple bounding boxes or Euclidean planar approximations, causing distance calculations to distort on spherical Earth coordinates.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "3. Lack of End-to-End Visual Valuation:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Academic satellite models stop at land-use classification without mapping visual findings to financial property valuations.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide5, 0.8, 1.75, 3.94, 4.7, gaps_data)

    add_card(slide5, 5.13, 1.25, 4.2, 5.4, CARD_BG, TEAL)
    g2_title = slide5.shapes.add_textbox(Inches(5.26), Inches(1.35), Inches(3.94), Inches(0.4))
    g2_p = g2_title.text_frame.paragraphs[0]
    g2_p.text = "How Realty_AI Bridges the Literature Gap"
    g2_p.font.name = FONT_FAMILY
    g2_p.font.size = Pt(13)
    g2_p.font.bold = True
    g2_p.font.color.rgb = TEAL

    solutions_data = [
        {"text": "1. Multi-Modal Intelligence Architecture:", "bold": True, "size": 11, "color": NAVY, "space_before": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "Combines structured tabular feature regression (XGBoost) with satellite computer vision (YOLOv8 + OpenCV HSV) into a unified inference pipeline.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "2. Spherical Trigonometry & Fibonacci Grids:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Implements Haversine formulas for exact great-circle distances and Fibonacci spiral radial sampling for uniform, non-redundant spatial neighborhood discovery.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "3. Direct Satellite-to-Price Valuation Engine:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Feeds detected satellite confidence scores directly into a Gradient Boosting Regressor to estimate property values directly from aerial imagery.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide5, 5.26, 1.75, 3.94, 4.7, solutions_data)

    # =========================================================================
    # SLIDE 6: WORK PLAN (TABLE ALIGNED WITH WEEKLY REPORTS)
    # =========================================================================
    slide6 = build_slide("4. Work Plan: Project Milestones & Timeline", 6)

    rows = 9
    cols = 4
    table_shape6 = slide6.shapes.add_table(rows, cols, Inches(0.67), Inches(1.25), Inches(8.66), Inches(5.4))
    table6 = table_shape6.table
    table6.columns[0].width = Inches(1.0)
    table6.columns[1].width = Inches(3.2)
    table6.columns[2].width = Inches(1.2)
    table6.columns[3].width = Inches(3.26)

    headers = ["Week #", "Planned Task / Milestone", "Status", "Deliverable / Output"]
    for i, h in enumerate(headers):
        cell = table6.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_FAMILY
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER

    work_plan_data = [
        ("Week 1", "Problem Definition & Requirements Gathering", "Completed", "System specification & architecture plan"),
        ("Week 2", "Ames Dataset Preprocessing & Engineering", "Completed", "Imputed tabular dataset & engineered features"),
        ("Week 3", "Tabular XGBoost Model Development", "Completed", "Trained model (R² = 0.9176, MAE = $15,757)"),
        ("Week 4", "Geospatial Routing & Amenities Engine", "Completed", "Haversine & Fibonacci spiral sampling engine"),
        ("Week 5", "Satellite Computer Vision (YOLOv8 + OpenCV)", "Completed", "YOLOv8 & HSV color mask feature extractors"),
        ("Week 6", "Satellite Price Regressor Training (GBR)", "Completed", "Gradient Boosting model for aerial valuation"),
        ("Week 7", "FastAPI Backend & React GIS Frontend", "Completed", "REST APIs & Leaflet map dashboard integration"),
        ("Week 8", "End-to-End System Testing & PPT Report", "Completed", "Final documentation & demonstration ready")
    ]

    for row_idx, row_data in enumerate(work_plan_data, start=1):
        bg_c = CARD_BG if row_idx % 2 == 1 else RGBColor(255, 255, 255)
        for col_idx, text in enumerate(row_data):
            cell = table6.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.name = FONT_FAMILY
            p.font.size = Pt(9.5)
            p.font.color.rgb = DARK_TEXT

            if col_idx == 0:
                p.alignment = PP_ALIGN.CENTER
                p.font.bold = True
            elif col_idx == 2:
                p.alignment = PP_ALIGN.CENTER
                p.font.bold = True
                p.font.color.rgb = TEAL
            else:
                p.alignment = PP_ALIGN.LEFT

    # =========================================================================
    # SLIDE 7: INDIVIDUAL CONTRIBUTION (TABLE)
    # =========================================================================
    slide7 = build_slide("5. Individual Contribution: Team Roles", 7)

    rows = 4
    cols = 4
    table_shape7 = slide7.shapes.add_table(rows, cols, Inches(0.67), Inches(1.35), Inches(8.66), Inches(5.2))
    table7 = table_shape7.table
    table7.columns[0].width = Inches(1.5)
    table7.columns[1].width = Inches(1.2)
    table7.columns[2].width = Inches(2.1)
    table7.columns[3].width = Inches(3.86)

    headers7 = ["Member Name", "Enrollment No.", "Primary Role", "Key Technical Contribution & Deliverable"]
    for i, h in enumerate(headers7):
        cell = table7.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_FAMILY
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER

    contrib_data = [
        ("Student 1", "211B001", "ML Lead & Backend Architect", "Engineered structured Ames Housing XGBoost regression model, feature synthesis (HouseAge, TotalSF), FastAPI lifespan model managers, and evaluation pipeline."),
        ("Student 2", "211B002", "CV & Geospatial Lead", "Implemented YOLOv8 deep learning object detection for aerial vehicles/boats, OpenCV HSV color segmentation for pools/solar panels, and satellite GBR price model."),
        ("Student 3", "211B003", "Full-Stack GIS Developer", "Developed React geospatial dashboard, Leaflet interactive map integration, Fibonacci spiral radial sampling algorithm, and automated Liveability Index calculation.")
    ]

    for row_idx, row_data in enumerate(contrib_data, start=1):
        bg_c = CARD_BG if row_idx % 2 == 1 else RGBColor(255, 255, 255)
        for col_idx, text in enumerate(row_data):
            cell = table7.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.name = FONT_FAMILY
            p.font.size = Pt(9.5)
            p.font.color.rgb = DARK_TEXT

            if col_idx == 1:
                p.alignment = PP_ALIGN.CENTER
                p.font.bold = True
            elif col_idx == 0:
                p.font.bold = True
                p.alignment = PP_ALIGN.LEFT
            else:
                p.alignment = PP_ALIGN.LEFT

    # =========================================================================
    # SLIDE 8: WORK DONE SO FAR - APPLICATION UI & USER FLOW
    # =========================================================================
    slide8 = build_slide("6. Work Done So Far: Application UI & User Flow", 8)

    add_card(slide8, 0.67, 1.25, 4.2, 5.4, LIGHT_BLUE_BG, BLUE)
    flow_title = slide8.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(3.94), Inches(0.4))
    flow_p = flow_title.text_frame.paragraphs[0]
    flow_p.text = "System User Flow & Execution Pipeline"
    flow_p.font.name = FONT_FAMILY
    flow_p.font.size = Pt(13)
    flow_p.font.bold = True
    flow_p.font.color.rgb = BLUE

    uf_data = [
        {"text": "Step 1: Geocoding & Location Selection", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.LEFT},
        {"text": "User searches an address or clicks coordinates on the interactive Leaflet map (geocoded via Nominatim API).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 2: Valuation Mode Selection", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "User selects either Tabular Feature Entry (living area, quality, age) or Satellite Imagery Analysis (ESRI tile fetch / photo upload).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 3: Multi-Modal Model Execution", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "FastAPI triggers ModelManager (XGBoost) or SatelliteModelManager (YOLOv8 + OpenCV HSV + GBR) in parallel.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 4: Spatial Amenity & Liveability Scoring", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "Fibonacci spiral grid search locates healthcare, schools, and transit, computing the Liveability Score (0-100).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide8, 0.8, 1.75, 3.94, 4.7, uf_data)

    add_card(slide8, 5.13, 1.25, 4.2, 5.4, CARD_BG, TEAL)
    ui_title = slide8.shapes.add_textbox(Inches(5.26), Inches(1.35), Inches(3.94), Inches(0.4))
    ui_p = ui_title.text_frame.paragraphs[0]
    ui_p.text = "Application UI & Interface Features"
    ui_p.font.name = FONT_FAMILY
    ui_p.font.size = Pt(13)
    ui_p.font.bold = True
    ui_p.font.color.rgb = TEAL

    ui_data = [
        {"text": "• Interactive Leaflet Map Dashboard:", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Provides smooth zoom, custom pin placement, satellite layer toggling, and live neighborhood radius visualization.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Visual Bounding Box Overlays:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Renders real-time bounding boxes over detected pools, tennis courts, solar panels, and parking spaces on aerial tiles.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Real-Time Model Analytics & Charts:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Displays price predictions alongside confidence scores, top 10 XGBoost feature importances, and amenity breakdown tables.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide8, 5.26, 1.75, 3.94, 4.7, ui_data)

    # =========================================================================
    # SLIDE 9: WORK DONE SO FAR - ML TECH STACK (ML ONLY)
    # =========================================================================
    slide9 = build_slide("6. Work Done So Far: Machine Learning Tech Stack", 9)

    ml_stacks = [
        ("Structured Tabular ML", "XGBoost Regressor",
         "• Extreme Gradient Boosting algorithm trained on Ames Housing dataset (500 estimators, max_depth=6).\n• Handles non-linear feature interactions and missing value imputations seamlessly.\n• Metrics: R² = 0.9176, MAE = $15,757.21 USD, MAPE = 9.52%."),
        
        ("Deep Learning Vision", "YOLOv8n (PyTorch)",
         "• Single-stage Convolutional Neural Network (CNN) for real-time aerial object detection.\n• Detects boats (COCO class 8) and vehicles/parking spaces (COCO classes 2, 5, 7).\n• Outputs normalized bounding box coordinates and detection confidence scores."),
        
        ("Computer Vision HSV", "OpenCV Color Segmentation",
         "• Converts aerial satellite images to HSV (Hue, Saturation, Value) color space.\n• Segments swimming pools (95-130 HSV), tennis courts, solar arrays, and gardens.\n• Contour extraction isolates largest continuous asset boundaries."),
        
        ("Geospatial & Valuation AI", "Scikit-Learn GBR & Spatial",
         "• Gradient Boosting Regressor (GBR): Maps satellite visual feature counts directly to economic house values ($20M base anchor).\n• Spatial Algorithms: Haversine distance formula & Fibonacci spiral sampling engine.")
    ]

    for idx, (cat, tech, details) in enumerate(ml_stacks):
        row = idx // 2
        col = idx % 2
        left = 0.67 + col * 4.43
        top = 1.25 + row * 2.7

        add_card(slide9, left, top, 4.23, 2.5, CARD_BG, BLUE if row == 0 else TEAL)
        
        s_data = [
            {"text": f"{cat}: {tech}", "bold": True, "size": 11, "color": NAVY, "space_after": 4, "align": PP_ALIGN.LEFT},
            {"text": details, "bold": False, "size": 9.5, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide9, left + 0.1, top + 0.1, 4.03, 2.3, s_data)

    # =========================================================================
    # SLIDE 10: WORK DONE SO FAR - AMENITIES ALGORITHMS & FORMULAS
    # =========================================================================
    slide10 = build_slide("6. Work Done So Far: Amenities Algorithms & Formulas", 10)

    add_card(slide10, 0.67, 1.25, 4.2, 2.55, LIGHT_BLUE_BG, BLUE)
    f1_data = [
        {"text": "1. Haversine Distance Formula", "bold": True, "size": 11, "color": BLUE, "space_after": 2, "align": PP_ALIGN.LEFT},
        {"text": "Calculates great-circle distances between coordinate pairs on a spherical Earth (R = 6,371,000 m):", "bold": False, "size": 9.5, "color": DARK_TEXT, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "a = sin²(Δφ / 2) + cos(φ₁) · cos(φ₂) · sin²(Δλ / 2)", "bold": True, "size": 10.5, "color": NAVY, "align": PP_ALIGN.CENTER},
        {"text": "d = 2 · R · atan2( √a, √(1 - a) )", "bold": True, "size": 10.5, "color": NAVY, "space_after": 2, "align": PP_ALIGN.CENTER},
        {"text": "where φ₁, φ₂ are latitudes in radians and Δφ, Δλ are lat/lon differences.", "bold": False, "size": 9, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 0.8, 1.32, 3.94, 2.35, f1_data)

    add_card(slide10, 5.13, 1.25, 4.2, 2.55, CARD_BG, TEAL)
    f2_data = [
        {"text": "2. Fibonacci Spiral Grid Sampling", "bold": True, "size": 11, "color": TEAL, "space_after": 2, "align": PP_ALIGN.LEFT},
        {"text": "Generates N uniformly spaced search points within radius R_km using Golden Ratio φ = (1 + √5)/2:", "bold": False, "size": 9.5, "color": DARK_TEXT, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "r_i = √( (i + 0.5) / N ) · R_m,   θ_i = 2π · i / φ²", "bold": True, "size": 10, "color": NAVY, "align": PP_ALIGN.CENTER},
        {"text": "Δlat_i = (r_i · cos(θ_i)) / 111,000", "bold": True, "size": 9.5, "color": NAVY, "space_after": 2, "align": PP_ALIGN.CENTER},
        {"text": "Eliminates clustering and guarantees uniform radial neighborhood sampling.", "bold": False, "size": 9, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 5.26, 1.32, 3.94, 2.35, f2_data)

    add_card(slide10, 0.67, 3.95, 8.66, 2.7, CARD_BG, NAVY)
    f3_data = [
        {"text": "3. Real Estate Liveability Index Formula (Score L ∈ [0, 100])", "bold": True, "size": 11, "color": NAVY, "space_after": 2, "align": PP_ALIGN.LEFT},
        {"text": "Evaluates amenity access across 5 essential categories (Healthcare, Education, Shopping, Transit, Leisure):", "bold": False, "size": 9.5, "color": DARK_TEXT, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Group Proximity Score S_g = 18 if d_min ≤ 500m;  14 if d_min ≤ 1000m;  9 if d_min ≤ 2000m;  5 if d_min > 2000m", "bold": True, "size": 9.5, "color": BLUE, "align": PP_ALIGN.CENTER},
        {"text": "Density Bonus B = min( |Amenities|, 10 ),   Total Liveability Score L = min( ∑ S_g + B,  100 )", "bold": True, "size": 10, "color": TEAL, "space_after": 2, "align": PP_ALIGN.CENTER},
        {"text": "Rating Categories: L ≥ 85: Walker's Paradise  |  70 ≤ L < 85: Very Walkable  |  50 ≤ L < 70: Somewhat Walkable  |  L < 50: Car-Dependent", "bold": True, "size": 9, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 0.8, 4.02, 8.4, 2.4, f3_data)

    # =========================================================================
    # SLIDE 11: WORK DONE SO FAR - DATASET DETAILS & RESULT ANALYSIS
    # =========================================================================
    slide11 = build_slide("6. Work Done So Far: Dataset & Result Analysis", 11)

    add_card(slide11, 0.67, 1.25, 4.2, 5.4, CARD_BG, BLUE)
    d_title = slide11.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(3.94), Inches(0.4))
    d_p = d_title.text_frame.paragraphs[0]
    d_p.text = "Dataset Specifications & Preprocessing"
    d_p.font.name = FONT_FAMILY
    d_p.font.size = Pt(13)
    d_p.font.bold = True
    d_p.font.color.rgb = BLUE

    ds_data = [
        {"text": "• Ames Housing Dataset:", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "2,930 property records containing 79 detailed structural attributes (living area square footage, overall quality, year built, basement configuration, garage capacity).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• ESRI World Imagery Tile Service:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "High-resolution RGB satellite tiles retrieved via Web Mercator projection at zoom level 17 for aerial computer vision analysis.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Feature Engineering Pipeline:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Engineered composite variables: HouseAge = 2010 - YearBuilt, YearsSinceRemod, TotalSF = TotalBsmtSF + GrLivArea, and TotalBaths = FullBath + 0.5 × HalfBath.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide11, 0.8, 1.75, 3.94, 4.7, ds_data)

    add_card(slide11, 5.13, 1.25, 4.2, 5.4, LIGHT_BLUE_BG, TEAL)
    m_title = slide11.shapes.add_textbox(Inches(5.26), Inches(1.35), Inches(3.94), Inches(0.4))
    m_p = m_title.text_frame.paragraphs[0]
    m_p.text = "Empirical Model Evaluation Results"
    m_p.font.name = FONT_FAMILY
    m_p.font.size = Pt(13)
    m_p.font.bold = True
    m_p.font.color.rgb = TEAL

    res_data = [
        {"text": "Structured XGBoost Regressor Metrics:", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.LEFT},
        {"text": "  • R² Score (Variance Explained):  0.9176 (91.76%)", "bold": True, "size": 10.5, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Mean Absolute Error (MAE):     $15,757.21 USD", "bold": True, "size": 10.5, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Root Mean Squared Error (RMSE): $24,180.45 USD", "bold": True, "size": 10.5, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Mean Absolute % Error (MAPE):   9.52%", "bold": True, "size": 10.5, "color": BLUE, "space_after": 8, "align": PP_ALIGN.LEFT},
        
        {"text": "Top Tabular Feature Importances:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "OverallQual (38.4%), GrLivArea (18.2%), TotalSF (12.1%), GarageCars (7.5%), YearBuilt (5.3%).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Satellite GBR Feature Price Weights:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Swimming Pool (+$2.5M), Tennis Court (+$1.8M), Garden (+$1.2M), Boat Dock (+$800k), Solar Panels (+$500k).", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide11, 5.26, 1.75, 3.94, 4.7, res_data)

    # =========================================================================
    # SLIDE 12: WORK TO BE DONE
    # =========================================================================
    slide12 = build_slide("7. Work to be Done: Roadmap & Enhancements", 12)

    tasks = [
        ("Task 1: Semantic Transformer Segmentation", "Upgrade OpenCV HSV color thresholding to fine-tuned vision transformers (e.g. SegFormer-B0 / SAM 2) for exact polygonal rooftop and building boundary extraction."),
        ("Task 2: Temporal Change Detection Pipeline", "Integrate historical satellite time-series imagery to track construction progress, roof degradation, and environmental vegetation changes over multi-year intervals."),
        ("Task 3: Multi-Modal Joint Embedding Network", "Design a unified deep multi-modal neural network that fuses tabular structural vectors with satellite CNN image embeddings into a single joint latent representation."),
        ("Task 4: Edge Model Quantization & Mobile GIS", "Quantize YOLOv8 and XGBoost models using ONNX Runtime and TensorRT to enable ultra-fast sub-50ms inference on mobile GIS applications.")
    ]

    for idx, (title, desc) in enumerate(tasks):
        left = 0.67 + idx * 2.2
        add_card(slide12, left, 1.25, 2.06, 5.4, CARD_BG, BLUE if idx % 2 == 0 else TEAL)

        t_data = [
            {"text": f"Phase {idx+1}", "bold": True, "size": 10, "color": TEAL, "space_after": 2, "align": PP_ALIGN.LEFT},
            {"text": title, "bold": True, "size": 11, "color": NAVY, "space_after": 6, "align": PP_ALIGN.LEFT},
            {"text": desc, "bold": False, "size": 9.5, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide12, left + 0.08, 1.35, 1.9, 5.1, t_data)

    # =========================================================================
    # SLIDE 13: CONCLUSION
    # =========================================================================
    slide13 = build_slide("8. Conclusion: Progress & Expected Outcomes", 13)

    add_card(slide13, 0.67, 1.25, 4.2, 5.4, LIGHT_BLUE_BG, BLUE)
    c_title1 = slide13.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(3.94), Inches(0.4))
    c_p1 = c_title1.text_frame.paragraphs[0]
    c_p1.text = "Summary of Accomplished Progress"
    c_p1.font.name = FONT_FAMILY
    c_p1.font.size = Pt(13)
    c_p1.font.bold = True
    c_p1.font.color.rgb = BLUE

    sum_data = [
        {"text": "• Multi-Modal Hybrid Architecture:", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Successfully developed Realty_AI, combining tabular XGBoost regression with satellite computer vision (YOLOv8 + OpenCV HSV) and geospatial routing.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• High Tabular Prediction Accuracy:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Structured XGBoost model achieved 91.76% explained variance (R² = 0.9176) and a low MAPE of 9.52% on the benchmark Ames Housing dataset.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Automated Aerial Feature Discovery:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Accurately detects physical micro-amenities (pools, solar arrays, tennis courts, parking) directly from satellite tiles and estimates financial valuations.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide13, 0.8, 1.75, 3.94, 4.7, sum_data)

    add_card(slide13, 5.13, 1.25, 4.2, 5.4, CARD_BG, TEAL)
    c_title2 = slide13.shapes.add_textbox(Inches(5.26), Inches(1.35), Inches(3.94), Inches(0.4))
    c_p2 = c_title2.text_frame.paragraphs[0]
    c_p2.text = "Expected Project Outcomes & Impact"
    c_p2.font.name = FONT_FAMILY
    c_p2.font.size = Pt(13)
    c_p2.font.bold = True
    c_p2.font.color.rgb = TEAL

    out_data = [
        {"text": "• Objective Valuation for Buyers & Appraisers:", "bold": True, "size": 11, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Provides home buyers, financial lenders, and real estate appraisers with transparent, multi-source property valuation reports.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Reduction in Appraisal Time & Expense:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Eliminates the requirement for costly, manual preliminary physical site visits by automating aerial feature audits.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Standardized Spatial Liveability Benchmark:", "bold": True, "size": 11, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Delivers a standardized 0-100 Liveability Index to evaluate neighborhood infrastructure quality objectively.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide13, 5.26, 1.75, 3.94, 4.7, out_data)

    # =========================================================================
    # SLIDE 14: REFERENCES (IEEE FORMAT)
    # =========================================================================
    slide14 = build_slide("9. References: Academic Citations (IEEE Format)", 14)

    add_card(slide14, 0.67, 1.25, 8.66, 5.4, CARD_BG, NAVY)
    
    ref_title = slide14.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(8.4), Inches(0.4))
    ref_p = ref_title.text_frame.paragraphs[0]
    ref_p.text = "IEEE Formatted Academic References"
    ref_p.font.name = FONT_FAMILY
    ref_p.font.size = Pt(13)
    ref_p.font.bold = True
    ref_p.font.color.rgb = NAVY

    ieee_refs = [
        {"text": "[1] D. De Cock, \"Ames, Iowa: Alternative to the Boston housing data as an end of semester regression project,\" Journal of Statistics Education, vol. 19, no. 3, 2011.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[2] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Min. (KDD), 2016, pp. 785–794.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[3] G. Jocher, A. Chaurasia, and J. Ramos, \"YOLO by Ultralytics,\" version 8.0, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[4] S. Law, B. Paige, and C. Russell, \"Take a look around: Using street view and satellite imagery to estimate house prices,\" Urban Studies, vol. 56, no. 16, pp. 3324–3345, 2019.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[5] N. Jean, M. Burke, M. Xie, W. M. Davis, D. Lobell, and S. Ermon, \"Combining satellite imagery and machine learning to predict poverty,\" Science, vol. 353, no. 6301, pp. 790–794, 2016.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[6] S. Rosen, \"Hedonic prices and implicit markets: Product differentiation in pure competition,\" Journal of Political Economy, vol. 82, no. 1, pp. 34–55, 1974.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[7] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120–125, 2000.", "bold": False, "size": 10, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide14, 0.8, 1.75, 8.4, 4.7, ieee_refs)

    # =========================================================================
    # SLIDE 15: TEMPLATE THANK YOU SLIDE
    # =========================================================================
    slide15 = prs.slides.add_slide(prs.slide_layouts[2])
    
    ty_box = slide15.shapes.add_textbox(Inches(1.5), Inches(2.5), Inches(7.0), Inches(2.0))
    ty_tf = ty_box.text_frame
    ty_tf.word_wrap = True
    
    p1 = ty_tf.paragraphs[0]
    p1.text = "Thank You"
    p1.font.name = FONT_FAMILY
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = NAVY
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(12)

    p2 = ty_tf.add_paragraph()
    p2.text = "Realty_AI Project Demonstration & Presentation"
    p2.font.name = FONT_FAMILY
    p2.font.size = Pt(16)
    p2.font.color.rgb = BLUE
    p2.alignment = PP_ALIGN.CENTER

    add_page_number(slide15, 15, 15)

    # Save directly to template path
    prs.save(template_path)

    # Save copies as requested
    prs.save("documentations/Realty_AI_Presentation.pptx")
    prs.save("Realty_AI_Presentation.pptx")

    print(f"SUCCESSFULLY mapped entire PPT into '{template_path}', 'documentations/Realty_AI_Presentation.pptx', and 'Realty_AI_Presentation.pptx'")

if __name__ == "__main__":
    build_template_presentation()
