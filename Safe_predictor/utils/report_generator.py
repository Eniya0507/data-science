from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import matplotlib.pyplot as plt
import io
import base64

class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        
    def generate_report(self, data, report_type, date_range, include_charts=True, include_recommendations=True):
        """Generate PDF report"""
        
        filename = f"SafeDrive_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Title
        title_style = ParagraphStyle('CustomTitle', parent=self.styles['Heading1'], 
                                   fontSize=24, spaceAfter=30, alignment=1)
        story.append(Paragraph("SafeDrive 🚗 - Accident Risk Report", title_style))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['Heading2']))
        
        total_accidents = len(data)
        high_risk_count = len(data[data['risk_level'] == 'High'])
        avg_risk = data['risk_score'].mean()
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Accidents Analyzed', str(total_accidents)],
            ['High Risk Incidents', str(high_risk_count)],
            ['Average Risk Score', f"{avg_risk:.2f}"],
            ['Report Period', f"{date_range[0]} to {date_range[1]}"]
        ]
        
        summary_table = Table(summary_data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Risk Analysis
        story.append(Paragraph("Risk Analysis by Category", self.styles['Heading2']))
        
        risk_by_weather = data.groupby('weather').size().to_dict()
        risk_by_time = data.groupby('time_of_day').size().to_dict()
        
        weather_data = [['Weather Condition', 'Accident Count']]
        for weather, count in risk_by_weather.items():
            weather_data.append([weather, str(count)])
        
        weather_table = Table(weather_data)
        weather_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(weather_table)
        story.append(Spacer(1, 20))
        
        # Safety Recommendations
        if include_recommendations:
            story.append(Paragraph("Safety Recommendations", self.styles['Heading2']))
            
            recommendations = [
                "• Avoid driving during foggy conditions when possible",
                "• Reduce speed by 20% during rainy weather",
                "• Plan routes to avoid high-traffic areas during peak hours",
                "• Use alternative routes during night hours (10 PM - 6 AM)",
                "• Check weather conditions before starting your journey",
                "• Maintain larger following distances in poor weather"
            ]
            
            for rec in recommendations:
                story.append(Paragraph(rec, self.styles['Normal']))
            
            story.append(Spacer(1, 20))
        
        # Build PDF
        doc.build(story)
        return filename

class ChartGenerator:
    @staticmethod
    def create_risk_chart(data):
        """Create risk distribution chart"""
        
        plt.figure(figsize=(10, 6))
        risk_counts = data['risk_level'].value_counts()
        colors_map = {'Low': 'green', 'Medium': 'orange', 'High': 'red'}
        colors_list = [colors_map[level] for level in risk_counts.index]
        
        plt.pie(risk_counts.values, labels=risk_counts.index, colors=colors_list, autopct='%1.1f%%')
        plt.title('Risk Level Distribution')
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight')
        img_buffer.seek(0)
        
        return img_buffer
    
    @staticmethod
    def create_hourly_chart(data):
        """Create hourly accident chart"""
        
        plt.figure(figsize=(12, 6))
        hourly_data = data.groupby('hour').size()
        
        plt.bar(hourly_data.index, hourly_data.values, color='skyblue')
        plt.xlabel('Hour of Day')
        plt.ylabel('Number of Accidents')
        plt.title('Accidents by Hour of Day')
        plt.xticks(range(0, 24))
        
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight')
        img_buffer.seek(0)
        
        return img_buffer