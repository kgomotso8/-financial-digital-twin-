import os
import io
from typing import Dict, Any, List, Optional
from datetime import datetime

# PDF generation via reportlab
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

# Word document generation via python-docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

class DocumentExportEngine:
    """
    Enterprise Document Export & Generation Engine.
    Produces high-fidelity, professional PDF and Microsoft Word (.docx) documents
    for South African Financial Digital Twin assessments, FPI Advisor reviews,
    and client-uploaded document analysis summaries.
    """

    @classmethod
    def generate_pdf_report(
        cls,
        title: str,
        client_id: str,
        sections: List[Dict[str, Any]],
        executive_summary: str,
        footer_note: str = "Confidential | Prepared by KGRINXT Financial Digital Twin | FPI & POPIA Compliant"
    ) -> bytes:
        """
        Builds an executive PDF document in memory and returns bytes.
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        story = []
        styles = getSampleStyleSheet()

        # Custom Styles
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontSize=20,
            leading=24,
            textColor=colors.HexColor('#0f2b48'),
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            'DocSubtitle',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#555555'),
            spaceAfter=14
        )
        section_heading_style = ParagraphStyle(
            'SectionHeading',
            parent=styles['Heading2'],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor('#1f3a56'),
            spaceBefore=12,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=9.5,
            leading=13.5,
            textColor=colors.HexColor('#222222'),
            spaceAfter=6
        )
        callout_style = ParagraphStyle(
            'Callout',
            parent=styles['Normal'],
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor('#0b3d20'),
            spaceAfter=8
        )

        # Header Title Block
        story.append(Paragraph(title, title_style))
        story.append(Paragraph(f"Client Reference: <b>{client_id}</b> | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (SAST)", subtitle_style))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0f2b48'), spaceAfter=12))

        # Executive Summary Box
        summary_table_data = [[
            Paragraph(f"<b>EXECUTIVE ADVISORY SUMMARY:</b><br/>{executive_summary}", callout_style)
        ]]
        summary_box = Table(summary_table_data, colWidths=[530])
        summary_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#eef7f2')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#2d7a4f')),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(summary_box)
        story.append(Spacer(1, 14))

        # Render Content Sections
        for sec in sections:
            story.append(Paragraph(sec.get("heading", "Section"), section_heading_style))
            
            # Text body
            if "content" in sec and sec["content"]:
                story.append(Paragraph(sec["content"], body_style))
            
            # Optional Key-Value table
            if "table_data" in sec and sec["table_data"]:
                table_raw = sec["table_data"]
                # Format cells into Paragraphs
                formatted_table = []
                for row_idx, row in enumerate(table_raw):
                    formatted_row = []
                    for col in row:
                        cell_p = Paragraph(f"<b>{col}</b>" if row_idx == 0 else str(col), body_style)
                        formatted_row.append(cell_p)
                    formatted_table.append(formatted_row)
                
                t = Table(formatted_table, colWidths=[200, 330])
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e8f0')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                    ('PADDING', (0, 0), (-1, -1), 5),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                story.append(t)
                story.append(Spacer(1, 8))

        # Footer
        story.append(Spacer(1, 16))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#94a3b8'), spaceAfter=8))
        story.append(Paragraph(f"<font size='8' color='#64748b'>{footer_note}</font>", subtitle_style))

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

    @classmethod
    def generate_docx_report(
        cls,
        title: str,
        client_id: str,
        sections: List[Dict[str, Any]],
        executive_summary: str,
        footer_note: str = "Confidential | Prepared by KGRINXT Financial Digital Twin | FPI & POPIA Compliant"
    ) -> bytes:
        """
        Builds a styled Microsoft Word (.docx) document in memory and returns bytes.
        """
        doc = Document()

        # Page margins
        for section in doc.sections:
            section.top_margin = Inches(0.7)
            section.bottom_margin = Inches(0.7)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)

        # Title
        p_title = doc.add_paragraph()
        run_title = p_title.add_run(title)
        run_title.font.name = 'Calibri'
        run_title.font.size = Pt(20)
        run_title.font.bold = True
        run_title.font.color.rgb = RGBColor(15, 43, 72)
        p_title.paragraph_format.space_after = Pt(2)

        # Subtitle
        p_sub = doc.add_paragraph()
        run_sub = p_sub.add_run(f"Client ID: {client_id}  |  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (SAST)")
        run_sub.font.size = Pt(9.5)
        run_sub.font.color.rgb = RGBColor(100, 116, 139)
        p_sub.paragraph_format.space_after = Pt(14)

        # Executive Summary Box Table
        table_summary = doc.add_table(rows=1, cols=1)
        table_summary.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table_summary.cell(0, 0)
        cell.width = Inches(6.8)
        p_box = cell.paragraphs[0]
        run_box_lbl = p_box.add_run("EXECUTIVE ADVISORY SUMMARY:\n")
        run_box_lbl.bold = True
        run_box_lbl.font.color.rgb = RGBColor(45, 122, 79)
        run_box_body = p_box.add_run(executive_summary)
        run_box_body.font.size = Pt(9.5)

        doc.add_paragraph().paragraph_format.space_after = Pt(10)

        # Render sections
        for sec in sections:
            h = doc.add_heading(level=2)
            run_h = h.add_run(sec.get("heading", "Section"))
            run_h.font.color.rgb = RGBColor(31, 58, 86)
            run_h.font.size = Pt(13)
            h.paragraph_format.space_before = Pt(12)
            h.paragraph_format.space_after = Pt(4)

            if "content" in sec and sec["content"]:
                p_cnt = doc.add_paragraph()
                run_cnt = p_cnt.add_run(sec["content"])
                run_cnt.font.size = Pt(10)
                p_cnt.paragraph_format.space_after = Pt(6)

            if "table_data" in sec and sec["table_data"]:
                t_data = sec["table_data"]
                t = doc.add_table(rows=len(t_data), cols=len(t_data[0]))
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                for r_idx, row in enumerate(t_data):
                    for c_idx, val in enumerate(row):
                        cell_tc = t.cell(r_idx, c_idx)
                        p_tc = cell_tc.paragraphs[0]
                        run_tc = p_tc.add_run(str(val))
                        run_tc.font.size = Pt(9)
                        if r_idx == 0:
                            run_tc.bold = True
                doc.add_paragraph().paragraph_format.space_after = Pt(8)

        # Footer Note
        p_foot = doc.add_paragraph()
        run_foot = p_foot.add_run(f"\n{footer_note}")
        run_foot.font.size = Pt(8)
        run_foot.font.italic = True
        run_foot.font.color.rgb = RGBColor(148, 163, 184)

        buf = io.BytesIO()
        doc.save(buf)
        docx_bytes = buf.getvalue()
        buf.close()
        return docx_bytes
