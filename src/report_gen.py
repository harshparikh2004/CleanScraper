from fpdf import FPDF
import datetime

class PDFReport(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(30, 41, 59) 
        self.cell(0, 10, 'CleanScraper : Data Extraction Report', 0, 1, 'L')
        self.ln(2)
        
        self.set_draw_color(226, 232, 240) 
        self.set_line_width(0.5)
        self.line(10, 22, 200, 22)
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f'Page {self.page_no()} | CleanScraper Automated Engine', 0, 0, 'R')

def create_pdf(url, data, score):
    pdf = PDFReport()
    pdf.add_page()
    
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, f"Target URL: {url}", 0, 1)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, f"Extraction Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1)
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 42)
    if score > 80:
        pdf.set_text_color(16, 185, 129) 
    elif score > 50:
        pdf.set_text_color(245, 158, 11) 
    else:
        pdf.set_text_color(225, 29, 72) 
        
    pdf.cell(0, 15, f"{score}", 0, 1, 'L')
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, "OPTIMIZATION SCORE", 0, 1, 'L')
    pdf.ln(10)

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 10, "Extracted Metrics", 0, 1)
    
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(226, 232, 240)
    pdf.cell(95, 8, "Parameter", 'B', 0, 'L', 1)
    pdf.cell(95, 8, "Value", 'B', 1, 'L', 1)
    
    metrics = [
        ("HTTP Response", str(data['status_code'])),
        ("Render Time", f"{data['load_time']}s"),
        ("Media Assets", str(len(data['images']))),
        ("Discovered Hyperlinks", str(data['internal_links_count'])),
        ("Title Element", "Valid" if data['title'] != "Missing" else "NULL"),
        ("Meta Description", "Valid" if data['meta_desc'] != "Missing" else "NULL"),
    ]
    
    pdf.set_font("Helvetica", "", 9)
    for metric, value in metrics:
        pdf.cell(95, 8, metric, 'B')
        pdf.cell(95, 8, value, 'B', 1)
        
    pdf.ln(10)
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, "Security & Accessibility Audit", 0, 1)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(71, 85, 105)
    
    missing_alt = len([img for img in data['images'] if not img['alt']])
    pdf.multi_cell(0, 6, f"Accessibility Protocol: Identified {missing_alt} media assets missing semantic tags (alt-text).")
    pdf.ln(4)
    
    pdf.multi_cell(0, 6, "Security Header Telemetry:")
    for header, is_present in data.get('security', {}).items():
        status = "Secure" if is_present else "Vulnerable (Missing)"
        pdf.multi_cell(0, 6, f"- {header}: {status}")
    
    return pdf.output(dest='S').encode('latin-1')