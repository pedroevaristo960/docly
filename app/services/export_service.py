"""
Serviço de exportação de faturas em PDF e Excel.
"""

import io
from xml.sax.saxutils import escape
from decimal import Decimal
from datetime import datetime
from typing import List, Optional

from app.models.invoice import Invoice
from app.models.invoice_item import InvoiceItem
from app.models.company import Company


def _totals_by_currency(invoices: List[Invoice]) -> dict[str, Decimal]:
    """Somar moedas diferentes não faz sentido: um total por moeda."""
    totals: dict[str, Decimal] = {}
    for invoice in invoices:
        key = invoice.currency or "-"
        totals[key] = totals.get(key, Decimal(0)) + invoice.total
    return totals


class ExportService:
    """Serviço para exportar faturas em diferentes formatos."""

    @staticmethod
    def format_currency(value: Decimal | float | None) -> str:
        """Formata valor monetário."""
        if value is None:
            return "-"
        return f"{float(value):.2f}"

    @staticmethod
    def format_date(dt: datetime | None) -> str:
        """Formata data em formato legível."""
        if dt is None:
            return "-"
        return dt.strftime("%d/%m/%Y")

    @staticmethod
    async def export_to_excel(invoices: List[Invoice], company: Optional[Company] = None) -> bytes:
        """
        Exporta faturas para Excel.
        
        Args:
            invoices: Lista de faturas
            company: Companhia (opcional, para cabeçalho)
        
        Returns:
            Bytes do arquivo Excel
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
        except ImportError:
            raise ImportError("openpyxl não instalado. Execute: pip install openpyxl")

        wb = Workbook()
        ws = wb.active
        ws.title = "Faturas"

        # Estilos
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        title_font = Font(bold=True, size=14)
        currency_format = "#,##0.00"
        date_format = "dd/mm/yyyy"
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin")
        )

        row = 1

        # Título
        if company:
            ws[f"A{row}"] = company.name
            ws[f"A{row}"].font = title_font
            row += 2

        # Cabeçalhos
        headers = ["ID", "Empresa", "Fornecedor", "Nº Fatura", "Data Emissão", 
                   "Vencimento", "Subtotal", "Imposto", "Desconto", "Total", "Status", "Moeda"]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        row += 1

        # Dados
        for invoice in invoices:
            ws.cell(row=row, column=1, value=invoice.id)
            ws.cell(row=row, column=2, value=invoice.company_id)
            ws.cell(row=row, column=3, value=invoice.supplier_name or "-")
            ws.cell(row=row, column=4, value=invoice.invoice_number or "-")
            ws.cell(row=row, column=5, value=ExportService.format_date(invoice.issue_date))
            ws.cell(row=row, column=6, value=ExportService.format_date(invoice.due_date))
            ws.cell(row=row, column=7, value=float(invoice.subtotal or 0))
            ws.cell(row=row, column=8, value=float(invoice.tax or 0))
            ws.cell(row=row, column=9, value=float(invoice.discount or 0))
            ws.cell(row=row, column=10, value=float(invoice.total))
            ws.cell(row=row, column=11, value=str(invoice.status.value if hasattr(invoice.status, "value") else invoice.status))
            ws.cell(row=row, column=12, value=invoice.currency or "-")

            # Formatar colunas monetárias
            for col in [7, 8, 9, 10]:
                ws.cell(row=row, column=col).number_format = currency_format
            
            # Formatar datas
            for col in [5, 6]:
                ws.cell(row=row, column=col).number_format = date_format

            # Borders
            for col in range(1, len(headers) + 1):
                ws.cell(row=row, column=col).border = border
                ws.cell(row=row, column=col).alignment = Alignment(horizontal="right" if col > 2 else "left")

            # Texto vindo de documentos externos nunca pode ser lido como fórmula.
            for col in (3, 4):
                ws.cell(row=row, column=col).data_type = "s"

            row += 1

        # Linha de totais
        row += 1
        for currency, total in _totals_by_currency(invoices).items():
            ws.cell(row=row, column=9, value="TOTAL:").font = Font(bold=True)
            total_cell = ws.cell(row=row, column=10, value=float(total))
            total_cell.font = Font(bold=True)
            total_cell.number_format = currency_format
            total_cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
            ws.cell(row=row, column=12, value=currency).font = Font(bold=True)
            row += 1

        # Ajustar largura de colunas
        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 10
        ws.column_dimensions["C"].width = 20
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 15
        ws.column_dimensions["F"].width = 15
        ws.column_dimensions["G"].width = 12
        ws.column_dimensions["H"].width = 12
        ws.column_dimensions["I"].width = 12
        ws.column_dimensions["J"].width = 12
        ws.column_dimensions["K"].width = 12

        # Salvar em bytes
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        return output.getvalue()

    @staticmethod
    async def export_to_pdf(invoices: List[Invoice], company: Optional[Company] = None) -> bytes:
        """
        Exporta faturas para PDF.
        
        Args:
            invoices: Lista de faturas
            company: Companhia (opcional, para cabeçalho)
        
        Returns:
            Bytes do arquivo PDF
        """
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch, cm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        except ImportError:
            raise ImportError("reportlab não instalado. Execute: pip install reportlab")

        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=A4, topMargin=1*cm, bottomMargin=1*cm)
        elements = []
        styles = getSampleStyleSheet()

        # Título
        if company:
            title_style = ParagraphStyle(
                "CustomTitle",
                parent=styles["Heading1"],
                fontSize=18,
                textColor=colors.HexColor("#1F4E78"),
                spaceAfter=6,
                fontName="Helvetica-Bold"
            )
            elements.append(Paragraph(f"{escape(company.name)} - Relatório de Faturas", title_style))
            elements.append(Spacer(1, 0.2*inch))

        # Data geração
        date_style = ParagraphStyle(
            "DateStyle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.grey,
            alignment=2  # Right aligned
        )
        elements.append(Paragraph(f"Gerado em: {datetime.now().strftime('%d/%m/%Y às %H:%M')}", date_style))
        elements.append(Spacer(1, 0.15*inch))

        cell_style = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=9, alignment=1)

        # Tabela de dados
        data = [["ID", "Fornecedor", "Nº Fatura", "Data", "Total", "Status"]]
        
        for invoice in invoices:
            data.append([
                str(invoice.id),
                Paragraph(escape(invoice.supplier_name or "-"), cell_style),
                Paragraph(escape(invoice.invoice_number or "-"), cell_style),
                ExportService.format_date(invoice.issue_date),
                f"{ExportService.format_currency(invoice.total)} {invoice.currency or ''}".strip(),
                str(invoice.status.value if hasattr(invoice.status, "value") else invoice.status),
            ])

        table = Table(data, colWidths=[1.2*cm, 5*cm, 3.2*cm, 2.2*cm, 3.6*cm, 2.6*cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F5F5")]),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
        ]))

        elements.append(table)

        # Rodapé com total
        elements.append(Spacer(1, 0.3*inch))
        footer_style = ParagraphStyle(
            "FooterStyle",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.HexColor("#1F4E78"),
            fontName="Helvetica-Bold",
            alignment=2
        )
        for currency, total in _totals_by_currency(invoices).items():
            elements.append(
                Paragraph(f"<b>Total: {ExportService.format_currency(total)} {escape(currency)}</b>", footer_style)
            )

        # Gerar PDF
        doc.build(elements)
        output.seek(0)

        return output.getvalue()
