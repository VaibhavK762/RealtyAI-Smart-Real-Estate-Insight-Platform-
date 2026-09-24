import os
import sys
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation(output_path="documentations/Realty_AI_Presentation.pptx"):
    prs = Presentation()
    # Set 16:9 widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette Definitions
    NAVY = RGBColor(15, 23, 42)        # #0F172A - Primary Title & Dark Background
    TEAL = RGBColor(13, 148, 136)      # #0D9488 - Accent / Highlights
    BLUE = RGBColor(30, 58, 138)       # #1E3A8A - Header Subtitles & Structural Elements
    DARK_TEXT = RGBColor(30, 41, 59)   # #1E293B - Body Text
    MUTED_TEXT = RGBColor(100, 116, 139)# #64748B - Secondary Details
    CARD_BG = RGBColor(248, 250, 252)  # #F8FAFC - Card Background
    CARD_BORDER = RGBColor(226, 232, 240) # #E2E8F0
    WHITE = RGBColor(255, 255, 255)
    LIGHT_BLUE_BG = RGBColor(240, 246, 255)

    FONT_FAMILY = "Times New Roman"

    # Helper function to add standard slide background, header, and footer with page number
    def add_base_slide(slide_num, title_text, category_text="Realty_AI Major Project Presentation"):
        blank_slide_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_slide_layout)

        # Top Header Banner Shape
        header_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
        header_box.fill.solid()
        header_box.fill.fore_color.rgb = NAVY
        header_box.line.fill.background()

        # Category Accent Text
        cat_tf = header_box.text_frame
        cat_tf.margin_left = Inches(0.8)
        cat_tf.margin_top = Inches(0.12)
        cat_tf.word_wrap = True
        p0 = cat_tf.paragraphs[0]
        p0.text = category_text.upper()
        p0.alignment = PP_ALIGN.LEFT
        p0.font.name = FONT_FAMILY
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = TEAL

        # Slide Main Title Text
        p1 = cat_tf.add_paragraph()
        p1.text = title_text
        p1.alignment = PP_ALIGN.LEFT
        p1.font.name = FONT_FAMILY
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = WHITE

        # Bottom Footer Banner Line
        footer_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.05), Inches(13.333), Inches(0.05))
        footer_line.fill.solid()
        footer_line.fill.fore_color.rgb = TEAL
        footer_line.line.fill.background()

        # Footer Text (Left)
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.1), Inches(8), Inches(0.35))
        ft_tf = footer_box.text_frame
        ft_tf.margin_top = Inches(0)
        ft_p = ft_tf.paragraphs[0]
        ft_p.text = "Jaypee University of Engineering & Technology, Guna  |  Department of Computer Science & Engineering"
        ft_p.alignment = PP_ALIGN.LEFT
        ft_p.font.name = FONT_FAMILY
        ft_p.font.size = Pt(9)
        ft_p.font.color.rgb = MUTED_TEXT

        # Slide Page Number (Right)
        page_box = slide.shapes.add_textbox(Inches(10.5), Inches(7.1), Inches(2), Inches(0.35))
        pg_tf = page_box.text_frame
        pg_tf.margin_top = Inches(0)
        pg_p = pg_tf.paragraphs[0]
        pg_p.text = f"Page {slide_num} of 14"
        pg_p.alignment = PP_ALIGN.RIGHT
        pg_p.font.name = FONT_FAMILY
        pg_p.font.size = Pt(10)
        pg_p.font.bold = True
        pg_p.font.color.rgb = NAVY

        return slide

    # Helper function to add a card shape
    def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
        return card

    # Helper to add formatted justified text box
    def add_formatted_textbox(slide, left, top, width, height, paragraphs_data):
        txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = txBox.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.1)
        tf.margin_right = Inches(0.1)
        tf.margin_top = Inches(0.1)
        tf.margin_bottom = Inches(0.1)

        for i, pdata in enumerate(paragraphs_data):
            if i == 0:
                p = tf.paragraphs[0]
            else:
                p = tf.add_paragraph()
            
            p.text = pdata.get("text", "")
            p.alignment = pdata.get("align", PP_ALIGN.JUSTIFY)
            p.font.name = FONT_FAMILY
            p.font.size = Pt(pdata.get("size", 13))
            p.font.bold = pdata.get("bold", False)
            p.font.color.rgb = pdata.get("color", DARK_TEXT)
            if pdata.get("space_after"):
                p.space_after = Pt(pdata.get("space_after"))
            if pdata.get("space_before"):
                p.space_before = Pt(pdata.get("space_before"))
            if pdata.get("bullet", False):
                p.level = pdata.get("level", 0)

        return txBox

    # =========================================================================
    # SLIDE 1: TITLE SLIDE (Template Layout matching Presentation format)
    # =========================================================================
    blank_layout = prs.slide_layouts[6]
    slide1 = prs.slides.add_slide(blank_layout)

    # Title Background Styling
    top_bg = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(4.2))
    top_bg.fill.solid()
    top_bg.fill.fore_color.rgb = NAVY
    top_bg.line.fill.background()

    accent_stripe = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(4.15), Inches(13.333), Inches(0.1))
    accent_stripe.fill.solid()
    accent_stripe.fill.fore_color.rgb = TEAL
    accent_stripe.line.fill.background()

    # Title & Subtitle Box
    t_box = slide1.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.733), Inches(3.2))
    t_tf = t_box.text_frame
    t_tf.word_wrap = True
    
    tp0 = t_tf.paragraphs[0]
    tp0.text = "Realty_AI: Smart Real Estate Insight & Valuation Platform"
    tp0.font.name = FONT_FAMILY
    tp0.font.size = Pt(28)
    tp0.font.bold = True
    tp0.font.color.rgb = WHITE
    tp0.alignment = PP_ALIGN.LEFT
    tp0.space_after = Pt(12)

    tp1 = t_tf.add_paragraph()
    tp1.text = "A Multi-Modal Hybrid System Fusing Tabular XGBoost Regression with Satellite Computer Vision (YOLOv8 + OpenCV) & Geospatial Intelligence"
    tp1.font.name = FONT_FAMILY
    tp1.font.size = Pt(16)
    tp1.font.color.rgb = RGBColor(203, 213, 225)
    tp1.alignment = PP_ALIGN.LEFT
    tp1.space_after = Pt(20)

    tp2 = t_tf.add_paragraph()
    tp2.text = "Jaypee University of Engineering & Technology, Guna"
    tp2.font.name = FONT_FAMILY
    tp2.font.size = Pt(18)
    tp2.font.bold = True
    tp2.font.color.rgb = TEAL
    tp2.alignment = PP_ALIGN.LEFT

    # Lower Metadata Section (Students & Guide)
    m_box1 = slide1.shapes.add_textbox(Inches(0.8), Inches(4.5), Inches(5.5), Inches(2.3))
    m_tf1 = m_box1.text_frame
    m_tf1.word_wrap = True
    mp1 = m_tf1.paragraphs[0]
    mp1.text = "Prepared By:"
    mp1.font.name = FONT_FAMILY
    mp1.font.size = Pt(14)
    mp1.font.bold = True
    mp1.font.color.rgb = BLUE
    mp1.space_after = Pt(6)

    students = [
        "Student 1 (Er No. 211B001)",
        "Student 2 (Er No. 211B002)",
        "Student 3 (Er No. 211B003)"
    ]
    for s in students:
        sp = m_tf1.add_paragraph()
        sp.text = f"•  {s}"
        sp.font.name = FONT_FAMILY
        sp.font.size = Pt(13)
        sp.font.color.rgb = DARK_TEXT

    m_box2 = slide1.shapes.add_textbox(Inches(6.8), Inches(4.5), Inches(5.5), Inches(2.3))
    m_tf2 = m_box2.text_frame
    m_tf2.word_wrap = True
    mp2 = m_tf2.paragraphs[0]
    mp2.text = "Under the Supervision of:"
    mp2.font.name = FONT_FAMILY
    mp2.font.size = Pt(14)
    mp2.font.bold = True
    mp2.font.color.rgb = BLUE
    mp2.space_after = Pt(6)

    gp = m_tf2.add_paragraph()
    gp.text = "•  Faculty Supervisor / Guide Name"
    gp.font.name = FONT_FAMILY
    gp.font.size = Pt(13)
    gp.font.bold = True
    gp.font.color.rgb = DARK_TEXT

    gp_sub = m_tf2.add_paragraph()
    gp_sub.text = "   Department of Computer Science & Engineering"
    gp_sub.font.name = FONT_FAMILY
    gp_sub.font.size = Pt(12)
    gp_sub.font.color.rgb = MUTED_TEXT

    # Footer Page Number
    p1_num = slide1.shapes.add_textbox(Inches(10.5), Inches(7.05), Inches(2), Inches(0.35))
    p1_tf = p1_num.text_frame
    p1_p = p1_tf.paragraphs[0]
    p1_p.text = "Page 1 of 14"
    p1_p.alignment = PP_ALIGN.RIGHT
    p1_p.font.name = FONT_FAMILY
    p1_p.font.size = Pt(10)
    p1_p.font.bold = True
    p1_p.font.color.rgb = NAVY

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT (Explicit user request: Page 1 content slide, why & what it solves in points, justified Times New Roman)
    # =========================================================================
    slide2 = add_base_slide(2, "2. Problem Statement: Why & What Realty_AI Solves")

    # Card 1: Why Important
    add_card(slide2, 0.8, 1.4, 5.6, 5.4, LIGHT_BLUE_BG, BLUE)
    c1_title = slide2.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.2), Inches(0.5))
    c1_tf = c1_title.text_frame
    c1_p = c1_tf.paragraphs[0]
    c1_p.text = "WHY THIS PROBLEM IS IMPORTANT"
    c1_p.font.name = FONT_FAMILY
    c1_p.font.size = Pt(15)
    c1_p.font.bold = True
    c1_p.font.color.rgb = BLUE
    c1_p.alignment = PP_ALIGN.LEFT

    why_data = [
        {"text": "• Inadequacy of Traditional Valuation Models:", "bold": True, "size": 13, "color": NAVY, "space_before": 6, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Traditional real estate appraisal relies exclusively on static tabular forms (e.g. square footage, room count), completely ignoring physical surrounding quality, solar installations, green vegetation, swimming pools, and satellite visual context.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 10, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• High Cost & Subjectivity of Manual Appraisals:", "bold": True, "size": 13, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Manual property inspection is expensive, time-consuming, geographically constrained, and prone to human cognitive bias or inconsistent market evaluations.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 10, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Disconnected Geospatial & Visual Information:", "bold": True, "size": 13, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Home buyers and financial institutions currently lack a unified intelligent platform that merges interior structural parameters with automated satellite computer vision and spatial amenity liveability metrics.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide2, 1.0, 2.0, 5.2, 4.6, why_data)

    # Card 2: What Realty_AI Solves
    add_card(slide2, 6.8, 1.4, 5.7, 5.4, CARD_BG, TEAL)
    c2_title = slide2.shapes.add_textbox(Inches(7.0), Inches(1.5), Inches(5.3), Inches(0.5))
    c2_tf = c2_title.text_frame
    c2_p = c2_tf.paragraphs[0]
    c2_p.text = "WHAT REALTY_AI SOLVES"
    c2_p.font.name = FONT_FAMILY
    c2_p.font.size = Pt(15)
    c2_p.font.bold = True
    c2_p.font.color.rgb = TEAL
    c2_p.alignment = PP_ALIGN.LEFT

    what_data = [
        {"text": "• Multi-Modal Automated Price Prediction:", "bold": True, "size": 13, "color": NAVY, "space_before": 6, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Fuses structured XGBoost regression (trained on Ames Housing data) with satellite computer vision (YOLOv8 + OpenCV HSV color masks) to deliver instant, objective multi-source property pricing.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 10, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Automated Aerial Feature Extraction:", "bold": True, "size": 13, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Instantly detects visual micro-amenities (swimming pools, solar arrays, tennis courts, gardens, parking spaces, boats) directly from ESRI World Imagery satellite tiles using deep learning.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 10, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Mathematical Liveability Index & Proximity Engine:", "bold": True, "size": 13, "color": NAVY, "space_after": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Calculates an automated Liveability Score (0–100) using Haversine distance equations and Fibonacci spiral radial search grids to map nearby healthcare, education, transport, and commercial access.", "bold": False, "size": 12, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide2, 7.0, 2.0, 5.3, 4.6, what_data)

    # =========================================================================
    # SLIDE 3: INTRODUCTION & OBJECTIVES
    # =========================================================================
    slide3 = add_base_slide(3, "1. Introduction & Project Objectives")

    # Overview Box
    add_card(slide3, 0.8, 1.4, 11.733, 1.6, LIGHT_BLUE_BG, BLUE)
    intro_data = [
        {"text": "Executive Project Overview", "bold": True, "size": 14, "color": BLUE, "space_after": 4, "align": PP_ALIGN.LEFT},
        {"text": "Realty_AI is a state-of-the-art hybrid real estate intelligence platform designed to bridge the gap between traditional tabular property regression and satellite-based geospatial computer vision. By combining machine learning decision trees with object detection algorithms, Realty_AI delivers multi-dimensional market valuations, visual property auditing, and automated neighborhood walkability analysis.", "bold": False, "size": 12, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide3, 1.0, 1.5, 11.333, 1.4, intro_data)

    # Objectives Grid (4 Cards)
    objs = [
        ("Objective 1: High-Precision Tabular ML", "Develop an XGBoost regression model trained on detailed structural features (quality, square footage, age, amenities) achieving an R² score > 0.90 and MAPE < 10%."),
        ("Objective 2: Aerial Vision Feature Discovery", "Deploy YOLOv8 CNN object detection and OpenCV HSV color space segmentation on ESRI satellite imagery to detect pools, solar panels, tennis courts, and parking."),
        ("Objective 3: Dynamic Spatial Liveability Engine", "Implement Haversine trigonometry and Fibonacci spiral sampling algorithms to locate surrounding infrastructure and compute an objective 0–100 Liveability Index."),
        ("Objective 4: Production Web Architecture", "Integrate a high-performance FastAPI ASGI backend with a modern React geospatial frontend featuring interactive Leaflet maps and real-time bounding box overlays.")
    ]

    for idx, (title, desc) in enumerate(objs):
        row = idx // 2
        col = idx % 2
        left = 0.8 + col * 5.95
        top = 3.2 + row * 1.85

        add_card(slide3, left, top, 5.78, 1.7, CARD_BG, TEAL)
        o_data = [
            {"text": title, "bold": True, "size": 13, "color": NAVY, "space_after": 4, "align": PP_ALIGN.LEFT},
            {"text": desc, "bold": False, "size": 11, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide3, left + 0.15, top + 0.15, 5.48, 1.4, o_data)

    # =========================================================================
    # SLIDE 4: LITERATURE REVIEW (PART 1)
    # =========================================================================
    slide4 = add_base_slide(4, "3. Literature Review (Part 1): Summary of Existing Work")

    lit_cards = [
        ("1. Hedonic Pricing Models", "Rosen (1974); Case & Shiller (1989)",
         "Foundational real estate economics literature established the Hedonic Pricing Model, decomposing property prices into structural, locational, and environmental characteristics. Traditional approaches utilized Ordinary Least Squares (OLS) linear regression.",
         "Key Findings & Limitations: Confirmed structural area and neighborhood quality as primary price determinants, but failed to capture complex non-linear feature interactions and spatial dependencies."),
        
        ("2. Tree-Ensemble Tabular ML", "De Cock (2011); Chen & Guestrin (2016)",
         "Introduction of the Ames Housing dataset and modern gradient boosting frameworks (XGBoost, LightGBM). Research demonstrated that decision tree ensembles outperform classical linear regression by modeling higher-order feature interactions.",
         "Key Findings & Limitations: Achieved high precision on tabular parameters, but remained entirely blind to physical exterior visual attributes (roof conditions, solar panels, landscaping)."),
        
        ("3. Satellite Computer Vision", "Jean et al. (2016); Law et al. (2019)",
         "Leveraged Deep Convolutional Neural Networks (CNNs) on high-resolution satellite imagery to estimate economic indicators, poverty rates, and urban neighborhood characteristics from spatial structures.",
         "Key Findings & Limitations: Successfully proved that satellite imagery contains strong economic signals, but focused primarily on broad regional classification rather than precise single-property valuation.")
    ]

    for idx, (title, author, body, findings) in enumerate(lit_cards):
        left = 0.8 + idx * 3.95
        add_card(slide4, left, 1.4, 3.8, 5.4, CARD_BG, BLUE)

        card_data = [
            {"text": title, "bold": True, "size": 13, "color": BLUE, "space_after": 2, "align": PP_ALIGN.LEFT},
            {"text": author, "bold": True, "size": 11, "color": TEAL, "space_after": 8, "align": PP_ALIGN.LEFT},
            {"text": body, "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
            {"text": findings, "bold": False, "size": 10, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide4, left + 0.15, 1.55, 3.5, 5.1, card_data)

    # =========================================================================
    # SLIDE 5: LITERATURE REVIEW (PART 2)
    # =========================================================================
    slide5 = add_base_slide(5, "3. Literature Review (Part 2): Limitations & Realty_AI Solution")

    # Left: Limitations Box
    add_card(slide5, 0.8, 1.4, 5.6, 5.4, LIGHT_BLUE_BG, BLUE)
    g1_title = slide5.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.2), Inches(0.4))
    g1_tf = g1_title.text_frame
    g1_p = g1_tf.paragraphs[0]
    g1_p.text = "Gaps & Limitations in Existing Solutions"
    g1_p.font.name = FONT_FAMILY
    g1_p.font.size = Pt(15)
    g1_p.font.bold = True
    g1_p.font.color.rgb = BLUE

    gaps_data = [
        {"text": "1. Single-Modality Data Bottleneck:", "bold": True, "size": 12, "color": NAVY, "space_before": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "Commercial real estate tools rely purely on submitted tabular attributes, completely ignoring visual external assets like swimming pools, tennis courts, solar panels, and boat docks.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "2. Euclidean Distance Distortions:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Standard spatial API implementations use simple bounding boxes or Euclidean planar approximations, causing distance calculations to distort on spherical Earth coordinates.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "3. Lack of End-to-End Visual Valuation:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Academic satellite models stop at land-use classification without mapping visual findings to financial property valuations.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide5, 1.0, 1.95, 5.2, 4.7, gaps_data)

    # Right: How Realty_AI Solves It Box
    add_card(slide5, 6.8, 1.4, 5.7, 5.4, CARD_BG, TEAL)
    g2_title = slide5.shapes.add_textbox(Inches(7.0), Inches(1.5), Inches(5.3), Inches(0.4))
    g2_tf = g2_title.text_frame
    g2_p = g2_tf.paragraphs[0]
    g2_p.text = "How Realty_AI Bridges the Literature Gap"
    g2_p.font.name = FONT_FAMILY
    g2_p.font.size = Pt(15)
    g2_p.font.bold = True
    g2_p.font.color.rgb = TEAL

    solutions_data = [
        {"text": "1. Multi-Modal Intelligence Architecture:", "bold": True, "size": 12, "color": NAVY, "space_before": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "Combines structured tabular feature regression (XGBoost) with satellite computer vision (YOLOv8 + OpenCV HSV) into a unified inference pipeline.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "2. Spherical Trigonometry & Fibonacci Grids:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Implements Haversine formulas for exact great-circle distances and Fibonacci spiral radial sampling for uniform, non-redundant spatial neighborhood discovery.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "3. Direct Satellite-to-Price Valuation Engine:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Feeds detected satellite confidence scores directly into a Gradient Boosting Regressor to estimate property values directly from aerial imagery.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide5, 7.0, 1.95, 5.3, 4.7, solutions_data)

    # =========================================================================
    # SLIDE 6: WORK PLAN (TABLE ALIGNED WITH WEEKLY REPORTS)
    # =========================================================================
    slide6 = add_base_slide(6, "4. Work Plan: Project Milestones & Weekly Timeline")

    rows = 9
    cols = 4
    left = Inches(0.8)
    top = Inches(1.4)
    width = Inches(11.733)
    height = Inches(5.3)

    table_shape = slide6.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    table.columns[0].width = Inches(1.2)
    table.columns[1].width = Inches(4.5)
    table.columns[2].width = Inches(1.6)
    table.columns[3].width = Inches(4.433)

    headers = ["Week #", "Planned Task / Milestone", "Status", "Deliverable / Output"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_FAMILY
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE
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
        bg_c = CARD_BG if row_idx % 2 == 1 else WHITE
        for col_idx, text in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.name = FONT_FAMILY
            p.font.size = Pt(10)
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
    slide7 = add_base_slide(7, "5. Individual Contribution: Team Roles & Deliverables")

    rows = 4
    cols = 4
    left = Inches(0.8)
    top = Inches(1.5)
    width = Inches(11.733)
    height = Inches(5.2)

    table_shape7 = slide7.shapes.add_table(rows, cols, left, top, width, height)
    table7 = table_shape7.table
    table7.columns[0].width = Inches(2.2)
    table7.columns[1].width = Inches(1.5)
    table7.columns[2].width = Inches(2.8)
    table7.columns[3].width = Inches(5.233)

    headers7 = ["Member Name", "Enrollment No.", "Primary Role", "Key Technical Contribution & Deliverable"]
    for i, h in enumerate(headers7):
        cell = table7.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_FAMILY
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    contrib_data = [
        ("Student 1", "211B001", "ML Lead & Backend Architect", "Engineered structured Ames Housing XGBoost regression model, feature synthesis (HouseAge, TotalSF), FastAPI lifespan model managers, and model evaluation pipeline."),
        ("Student 2", "211B002", "Computer Vision & Geospatial Lead", "Implemented YOLOv8 deep learning object detection for aerial vehicles/boats, OpenCV HSV color segmentation for pools/solar panels, and satellite GBR price model."),
        ("Student 3", "211B003", "Full-Stack GIS & UI Developer", "Developed React geospatial dashboard, Leaflet interactive map integration, Fibonacci spiral radial sampling algorithm, and automated Liveability Index calculation.")
    ]

    for row_idx, row_data in enumerate(contrib_data, start=1):
        bg_c = CARD_BG if row_idx % 2 == 1 else WHITE
        for col_idx, text in enumerate(row_data):
            cell = table7.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.name = FONT_FAMILY
            p.font.size = Pt(10)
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
    slide8 = add_base_slide(8, "6. Work Done So Far: Application UI & User Flow")

    # Left: User Flow Steps
    add_card(slide8, 0.8, 1.4, 5.6, 5.4, LIGHT_BLUE_BG, BLUE)
    flow_title = slide8.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.2), Inches(0.4))
    flow_tf = flow_title.text_frame
    flow_p = flow_tf.paragraphs[0]
    flow_p.text = "System User Flow & Execution Pipeline"
    flow_p.font.name = FONT_FAMILY
    flow_p.font.size = Pt(15)
    flow_p.font.bold = True
    flow_p.font.color.rgb = BLUE

    uf_data = [
        {"text": "Step 1: Geocoding & Location Selection", "bold": True, "size": 12, "color": NAVY, "space_before": 2, "align": PP_ALIGN.LEFT},
        {"text": "User searches an address or clicks coordinates on the interactive Leaflet map (geocoded via Nominatim API).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 2: Valuation Mode Selection", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "User selects either Tabular Feature Entry (living area, quality, age) or Satellite Imagery Analysis (ESRI tile fetch / photo upload).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 3: Multi-Modal Model Execution", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "FastAPI triggers ModelManager (XGBoost) or SatelliteModelManager (YOLOv8 + OpenCV HSV + GBR) in parallel.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Step 4: Spatial Amenity & Liveability Scoring", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.LEFT},
        {"text": "Fibonacci spiral grid search locates healthcare, schools, and transit, computing the Liveability Score (0-100).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide8, 1.0, 1.95, 5.2, 4.7, uf_data)

    # Right: Application UI Features Box
    add_card(slide8, 6.8, 1.4, 5.7, 5.4, CARD_BG, TEAL)
    ui_title = slide8.shapes.add_textbox(Inches(7.0), Inches(1.5), Inches(5.3), Inches(0.4))
    ui_tf = ui_title.text_frame
    ui_p = ui_tf.paragraphs[0]
    ui_p.text = "Application UI & Interface Features"
    ui_p.font.name = FONT_FAMILY
    ui_p.font.size = Pt(15)
    ui_p.font.bold = True
    ui_p.font.color.rgb = TEAL

    ui_data = [
        {"text": "• Interactive Leaflet Map Dashboard:", "bold": True, "size": 12, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Provides smooth zoom, custom pin placement, satellite layer toggling, and live neighborhood radius visualization.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Visual Bounding Box Overlays:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Renders real-time bounding boxes over detected pools, tennis courts, solar panels, and parking spaces on aerial tiles.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Real-Time Model Analytics & Charts:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Displays price predictions alongside confidence scores, top 10 XGBoost feature importances, and amenity breakdown tables.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide8, 7.0, 1.95, 5.3, 4.7, ui_data)

    # =========================================================================
    # SLIDE 9: WORK DONE SO FAR - ML TECH STACK (ML ONLY)
    # =========================================================================
    slide9 = add_base_slide(9, "6. Work Done So Far: Machine Learning & AI Tech Stack")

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
        left = 0.8 + col * 5.95
        top = 1.4 + row * 2.7

        add_card(slide9, left, top, 5.78, 2.5, CARD_BG, BLUE if row == 0 else TEAL)
        
        s_data = [
            {"text": f"{cat}: {tech}", "bold": True, "size": 13, "color": NAVY, "space_after": 4, "align": PP_ALIGN.LEFT},
            {"text": details, "bold": False, "size": 11, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide9, left + 0.15, top + 0.15, 5.48, 2.2, s_data)

    # =========================================================================
    # SLIDE 10: WORK DONE SO FAR - AMENITIES ALGORITHMS & FORMULAS
    # =========================================================================
    slide10 = add_base_slide(10, "6. Work Done So Far: Amenities Algorithms & Mathematical Formulas")

    # Box 1: Haversine Formula
    add_card(slide10, 0.8, 1.4, 5.6, 2.55, LIGHT_BLUE_BG, BLUE)
    f1_data = [
        {"text": "1. Haversine Distance Trigonometry Formula", "bold": True, "size": 13, "color": BLUE, "space_after": 4, "align": PP_ALIGN.LEFT},
        {"text": "Calculates great-circle distances between coordinate pairs on a spherical Earth (R = 6,371,000 m):", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "a = sin²(Δφ / 2) + cos(φ₁) · cos(φ₂) · sin²(Δλ / 2)", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.CENTER},
        {"text": "d = 2 · R · atan2( √a, √(1 - a) )", "bold": True, "size": 12, "color": NAVY, "space_after": 4, "align": PP_ALIGN.CENTER},
        {"text": "where φ₁, φ₂ are latitudes in radians and Δφ, Δλ are latitude/longitude differences.", "bold": False, "size": 10, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 1.0, 1.5, 5.2, 2.35, f1_data)

    # Box 2: Fibonacci Spiral Grid Sampling Formula
    add_card(slide10, 6.8, 1.4, 5.7, 2.55, CARD_BG, TEAL)
    f2_data = [
        {"text": "2. Fibonacci Spiral Grid Radial Sampling Algorithm", "bold": True, "size": 13, "color": TEAL, "space_after": 4, "align": PP_ALIGN.LEFT},
        {"text": "Generates N uniformly spaced search points within radius R_km using Golden Ratio φ = (1 + √5)/2:", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "r_i = √( (i + 0.5) / N ) · R_m,   θ_i = 2π · i / φ²", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.CENTER},
        {"text": "Δlat_i = (r_i · cos(θ_i)) / 111,000,   Δlon_i = (r_i · sin(θ_i)) / (111,000 · cos(lat))", "bold": True, "size": 11, "color": NAVY, "space_after": 4, "align": PP_ALIGN.CENTER},
        {"text": "Eliminates clustering and guarantees uniform radial neighborhood sampling.", "bold": False, "size": 10, "color": MUTED_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 7.0, 1.5, 5.3, 2.35, f2_data)

    # Box 3: Real Estate Liveability Index Formula
    add_card(slide10, 0.8, 4.1, 11.733, 2.7, CARD_BG, NAVY)
    f3_data = [
        {"text": "3. Real Estate Liveability Index Formula (Score L ∈ [0, 100])", "bold": True, "size": 13, "color": NAVY, "space_after": 4, "align": PP_ALIGN.LEFT},
        {"text": "Evaluates amenity access across 5 essential categories (Healthcare, Education, Shopping, Transit, Leisure):", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
        {"text": "Group Proximity Score S_g = 18 if d_min ≤ 500m;  14 if d_min ≤ 1000m;  9 if d_min ≤ 2000m;  5 if d_min > 2000m", "bold": True, "size": 11, "color": BLUE, "align": PP_ALIGN.CENTER},
        {"text": "Density Bonus B = min( |Amenities|, 10 ),   Total Liveability Score L = min( ∑ S_g + B,  100 )", "bold": True, "size": 12, "color": TEAL, "space_after": 4, "align": PP_ALIGN.CENTER},
        {"text": "Rating Categories: L ≥ 85: Walker's Paradise  |  70 ≤ L < 85: Very Walkable  |  50 ≤ L < 70: Somewhat Walkable  |  L < 50: Car-Dependent", "bold": True, "size": 10, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
    ]
    add_formatted_textbox(slide10, 1.0, 4.25, 11.333, 2.4, f3_data)

    # =========================================================================
    # SLIDE 11: WORK DONE SO FAR - DATASET DETAILS & RESULT ANALYSIS
    # =========================================================================
    slide11 = add_base_slide(11, "6. Work Done So Far: Dataset Details & Result Analysis")

    # Left: Dataset Specs
    add_card(slide11, 0.8, 1.4, 5.6, 5.4, CARD_BG, BLUE)
    d_title = slide11.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.2), Inches(0.4))
    d_tf = d_title.text_frame
    d_p = d_tf.paragraphs[0]
    d_p.text = "Dataset Specifications & Preprocessing"
    d_p.font.name = FONT_FAMILY
    d_p.font.size = Pt(15)
    d_p.font.bold = True
    d_p.font.color.rgb = BLUE

    ds_data = [
        {"text": "• Ames Housing Dataset:", "bold": True, "size": 12, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "2,930 property records containing 79 detailed structural attributes (living area square footage, overall quality, year built, basement configuration, garage capacity).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• ESRI World Imagery Tile Service:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "High-resolution RGB satellite tiles retrieved via Web Mercator projection at zoom level 17 for aerial computer vision analysis.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Feature Engineering Pipeline:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Engineered composite variables: HouseAge = 2010 - YearBuilt, YearsSinceRemod, TotalSF = TotalBsmtSF + GrLivArea, and TotalBaths = FullBath + 0.5 × HalfBath.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide11, 1.0, 1.95, 5.2, 4.7, ds_data)

    # Right: Empirical Model Performance Metrics
    add_card(slide11, 6.8, 1.4, 5.7, 5.4, LIGHT_BLUE_BG, TEAL)
    m_title = slide11.shapes.add_textbox(Inches(7.0), Inches(1.5), Inches(5.3), Inches(0.4))
    m_tf = m_title.text_frame
    m_p = m_tf.paragraphs[0]
    m_p.text = "Empirical Model Evaluation Results"
    m_p.font.name = FONT_FAMILY
    m_p.font.size = Pt(15)
    m_p.font.bold = True
    m_p.font.color.rgb = TEAL

    res_data = [
        {"text": "Structured XGBoost Regressor Metrics:", "bold": True, "size": 13, "color": NAVY, "space_before": 2, "align": PP_ALIGN.LEFT},
        {"text": "  • R² Score (Variance Explained):  0.9176 (91.76%)", "bold": True, "size": 12, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Mean Absolute Error (MAE):     $15,757.21 USD", "bold": True, "size": 12, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Root Mean Squared Error (RMSE): $24,180.45 USD", "bold": True, "size": 12, "color": BLUE, "align": PP_ALIGN.LEFT},
        {"text": "  • Mean Absolute % Error (MAPE):   9.52%", "bold": True, "size": 12, "color": BLUE, "space_after": 10, "align": PP_ALIGN.LEFT},
        
        {"text": "Top Tabular Feature Importances:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "OverallQual (38.4%), GrLivArea (18.2%), TotalSF (12.1%), GarageCars (7.5%), YearBuilt (5.3%).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "Satellite GBR Feature Price Weights:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Swimming Pool (+$2.5M), Tennis Court (+$1.8M), Garden (+$1.2M), Boat Dock (+$800k), Solar Panels (+$500k).", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide11, 7.0, 1.95, 5.3, 4.7, res_data)

    # =========================================================================
    # SLIDE 12: WORK TO BE DONE
    # =========================================================================
    slide12 = add_base_slide(12, "7. Work to be Done: Future Roadmap & Enhancements")

    tasks = [
        ("Task 1: Semantic Transformer Segmentation", "Upgrade OpenCV HSV color thresholding to fine-tuned vision transformers (e.g. SegFormer-B0 / SAM 2) for exact polygonal rooftop and building boundary extraction under varying solar conditions."),
        ("Task 2: Temporal Change Detection Pipeline", "Integrate historical satellite time-series imagery to track construction progress, roof degradation, and environmental vegetation changes over multi-year intervals."),
        ("Task 3: Multi-Modal Joint Embedding Network", "Design a unified deep multi-modal neural network that fuses tabular structural vectors with satellite CNN image embeddings into a single joint latent representation."),
        ("Task 4: Edge Model Quantization & Mobile GIS", "Quantize YOLOv8 and XGBoost models using ONNX Runtime and TensorRT to enable ultra-fast sub-50ms inference on mobile GIS applications.")
    ]

    for idx, (title, desc) in enumerate(tasks):
        left = 0.8 + idx * 2.98
        add_card(slide12, left, 1.4, 2.85, 5.4, CARD_BG, BLUE if idx % 2 == 0 else TEAL)

        t_data = [
            {"text": f"Phase {idx+1}", "bold": True, "size": 11, "color": TEAL, "space_after": 2, "align": PP_ALIGN.LEFT},
            {"text": title, "bold": True, "size": 13, "color": NAVY, "space_after": 8, "align": PP_ALIGN.LEFT},
            {"text": desc, "bold": False, "size": 11, "color": DARK_TEXT, "align": PP_ALIGN.JUSTIFY}
        ]
        add_formatted_textbox(slide12, left + 0.12, 1.55, 2.61, 5.1, t_data)

    # =========================================================================
    # SLIDE 13: CONCLUSION
    # =========================================================================
    slide13 = add_base_slide(13, "8. Conclusion: Summary of Progress & Outcomes")

    # Left: Progress Summary
    add_card(slide13, 0.8, 1.4, 5.6, 5.4, LIGHT_BLUE_BG, BLUE)
    c_title1 = slide13.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(5.2), Inches(0.4))
    c_tf1 = c_title1.text_frame
    c_p1 = c_tf1.paragraphs[0]
    c_p1.text = "Summary of Accomplished Progress"
    c_p1.font.name = FONT_FAMILY
    c_p1.font.size = Pt(15)
    c_p1.font.bold = True
    c_p1.font.color.rgb = BLUE

    sum_data = [
        {"text": "• Successful Multi-Modal Hybrid Architecture:", "bold": True, "size": 12, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Successfully developed Realty_AI, combining tabular XGBoost regression with satellite computer vision (YOLOv8 + OpenCV HSV) and geospatial routing.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• High Tabular Prediction Accuracy:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Structured XGBoost model achieved 91.76% explained variance (R² = 0.9176) and a low MAPE of 9.52% on the benchmark Ames Housing dataset.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Automated Aerial Feature Discovery:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Accurately detects physical micro-amenities (pools, solar arrays, tennis courts, parking) directly from satellite tiles and estimates financial valuations.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide13, 1.0, 1.95, 5.2, 4.7, sum_data)

    # Right: Expected Outcomes & Impact
    add_card(slide13, 6.8, 1.4, 5.7, 5.4, CARD_BG, TEAL)
    c_title2 = slide13.shapes.add_textbox(Inches(7.0), Inches(1.5), Inches(5.3), Inches(0.4))
    c_tf2 = c_title2.text_frame
    c_p2 = c_tf2.paragraphs[0]
    c_p2.text = "Expected Project Outcomes & Impact"
    c_p2.font.name = FONT_FAMILY
    c_p2.font.size = Pt(15)
    c_p2.font.bold = True
    c_p2.font.color.rgb = TEAL

    out_data = [
        {"text": "• Objective Automated Valuation for Buyers & Appraisers:", "bold": True, "size": 12, "color": NAVY, "space_before": 2, "align": PP_ALIGN.JUSTIFY},
        {"text": "Provides home buyers, financial lenders, and real estate appraisers with transparent, multi-source property valuation reports.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Reduction in Appraisal Time & Expense:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Eliminates the requirement for costly, manual preliminary physical site visits by automating aerial feature audits.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 8, "align": PP_ALIGN.JUSTIFY},
        
        {"text": "• Standardized Spatial Liveability Benchmark:", "bold": True, "size": 12, "color": NAVY, "align": PP_ALIGN.JUSTIFY},
        {"text": "Delivers a standardized 0-100 Liveability Index to evaluate neighborhood infrastructure quality objectively.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide13, 7.0, 1.95, 5.3, 4.7, out_data)

    # =========================================================================
    # SLIDE 14: REFERENCES (IEEE FORMAT)
    # =========================================================================
    slide14 = add_base_slide(14, "9. References: Academic Citations (IEEE Format)")

    add_card(slide14, 0.8, 1.4, 11.733, 5.4, CARD_BG, NAVY)
    
    ref_title = slide14.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.333), Inches(0.4))
    ref_tf = ref_title.text_frame
    ref_p = ref_tf.paragraphs[0]
    ref_p.text = "IEEE Formatted Academic References"
    ref_p.font.name = FONT_FAMILY
    ref_p.font.size = Pt(15)
    ref_p.font.bold = True
    ref_p.font.color.rgb = NAVY

    ieee_refs = [
        {"text": "[1] D. De Cock, \"Ames, Iowa: Alternative to the Boston housing data as an end of semester regression project,\" Journal of Statistics Education, vol. 19, no. 3, 2011.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[2] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov. Data Min. (KDD), 2016, pp. 785–794.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[3] G. Jocher, A. Chaurasia, and J. Ramos, \"YOLO by Ultralytics,\" version 8.0, 2023. [Online]. Available: https://github.com/ultralytics/ultralytics.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[4] S. Law, B. Paige, and C. Russell, \"Take a look around: Using street view and satellite imagery to estimate house prices,\" Urban Studies, vol. 56, no. 16, pp. 3324–3345, 2019.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[5] N. Jean, M. Burke, M. Xie, W. M. Davis, D. Lobell, and S. Ermon, \"Combining satellite imagery and machine learning to predict poverty,\" Science, vol. 353, no. 6301, pp. 790–794, 2016.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[6] S. Rosen, \"Hedonic prices and implicit markets: Product differentiation in pure competition,\" Journal of Political Economy, vol. 82, no. 1, pp. 34–55, 1974.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 6, "align": PP_ALIGN.JUSTIFY},
        {"text": "[7] G. Bradski, \"The OpenCV Library,\" Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120–125, 2000.", "bold": False, "size": 11, "color": DARK_TEXT, "space_after": 4, "align": PP_ALIGN.JUSTIFY},
    ]
    add_formatted_textbox(slide14, 1.0, 1.95, 11.333, 4.7, ieee_refs)

    # Save presentation
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    
    # Save a copy at root level as well
    root_path = "Realty_AI_Presentation.pptx"
    prs.save(root_path)

    print(f"SUCCESS: Presentation created at '{output_path}' and '{root_path}'")

if __name__ == "__main__":
    create_presentation()
