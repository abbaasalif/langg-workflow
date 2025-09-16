"""
Script to create mockup reports and process document for testing
"""
import os
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import random


def create_sample_charts():
    """Create sample matplotlib charts"""
    print("📊 Creating sample charts...")
    
    # Create sample data
    dates = [datetime.now() - timedelta(days=i) for i in range(30)]
    values = np.random.randn(30).cumsum() + 100
    
    # Chart 1: Line chart with date
    plt.figure(figsize=(10, 6))
    plt.plot(dates, values, marker='o', linewidth=2, markersize=4)
    plt.title('Sales Performance Report 2024-09-16', fontsize=14, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Sales ($)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('data/reports/sales_report_2024-09-16.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 2: Bar chart
    categories = ['Q1', 'Q2', 'Q3', 'Q4']
    values = [120, 135, 142, 158]
    
    plt.figure(figsize=(8, 6))
    bars = plt.bar(categories, values, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
    plt.title('Quarterly Revenue Report 2024-09-15', fontsize=14, fontweight='bold')
    plt.xlabel('Quarter', fontsize=12)
    plt.ylabel('Revenue (Million $)', fontsize=12)
    
    # Add value labels on bars
    for bar, value in zip(bars, values):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                f'${value}M', ha='center', va='bottom', fontweight='bold')
    
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig('data/reports/quarterly_revenue_2024-09-15.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 3: Pie chart
    labels = ['Desktop', 'Mobile', 'Tablet', 'Other']
    sizes = [45, 35, 15, 5]
    colors = ['#FF9999', '#66B3FF', '#99FF99', '#FFCC99']
    
    plt.figure(figsize=(8, 8))
    wedges, texts, autotexts = plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', 
                                      startangle=90, textprops={'fontsize': 12})
    plt.title('Device Usage Analytics 2024-09-14', fontsize=14, fontweight='bold')
    
    # Make percentage text bold
    for autotext in autotexts:
        autotext.set_fontweight('bold')
        autotext.set_fontsize(11)
    
    plt.axis('equal')
    plt.tight_layout()
    plt.savefig('data/reports/device_analytics_2024-09-14.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("✅ Created 3 sample charts")


def create_sample_pdfs():
    """Create sample PDF reports"""
    print("📄 Creating sample PDF reports...")
    
    # PDF 1: Monthly Report
    c = canvas.Canvas('data/reports/monthly_summary_2024-09-16.pdf', pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, "Monthly Business Summary Report")
    c.drawString(100, height - 120, "September 2024")
    
    # Content
    c.setFont("Helvetica", 12)
    y_position = height - 160
    
    content = [
        "Executive Summary:",
        "• Total revenue increased by 15% compared to last month",
        "• Customer acquisition rate improved by 8%",
        "• New product launch contributed 25% to total sales",
        "",
        "Key Metrics:",
        "• Revenue: $2.5M (+15%)",
        "• Customers: 1,250 (+8%)",
        "• Conversion Rate: 3.2% (+0.3%)",
        "",
        "Recommendations:",
        "• Continue current marketing strategy",
        "• Focus on customer retention programs",
        "• Expand product line based on market feedback"
    ]
    
    for line in content:
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.save()
    
    # PDF 2: Technical Report
    c = canvas.Canvas('data/reports/technical_analysis_2024-09-15.pdf', pagesize=letter)
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, "Technical Analysis Report")
    c.drawString(100, height - 120, "System Performance Review")
    
    c.setFont("Helvetica", 12)
    y_position = height - 160
    
    tech_content = [
        "System Overview:",
        "• Server uptime: 99.9%",
        "• Average response time: 150ms",
        "• Database performance: Optimal",
        "",
        "Performance Metrics:",
        "• CPU Usage: 65% (Normal)",
        "• Memory Usage: 78% (Normal)",
        "• Disk Space: 45% (Normal)",
        "",
        "Issues Identified:",
        "• Minor memory leaks in legacy modules",
        "• Database query optimization needed",
        "",
        "Action Items:",
        "• Schedule maintenance window",
        "• Update legacy modules",
        "• Implement query caching"
    ]
    
    for line in tech_content:
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.save()
    
    print("✅ Created 2 sample PDF reports")


def create_process_document():
    """Create the process document that defines folder rules"""
    print("📋 Creating process document...")
    
    c = canvas.Canvas('data/process_document.pdf', pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawString(100, height - 80, "Google Drive Upload Process Document")
    c.drawString(100, height - 100, "Report Organization Rules")
    
    # Content
    c.setFont("Helvetica", 12)
    y_position = height - 140
    
    content = [
        "FOLDER ORGANIZATION RULES:",
        "",
        "1. Reports with date in filename:",
        "   - Go to /Reports/YYYY/MM/ folder",
        "   - Example: sales_report_2024-09-16.pdf → /Reports/2024/09/",
        "",
        "2. Charts and visualizations:",
        "   - Go to /Charts/ folder",
        "   - Include date prefix in filename",
        "   - Supported formats: PNG, JPG, GIF",
        "",
        "3. PDF documents:",
        "   - Go to /Documents/ folder",
        "   - Maintain original filename",
        "   - Create monthly subfolders if needed",
        "",
        "4. Python source files:",
        "   - Go to /Source/ folder",
        "   - Include creation date in folder structure",
        "",
        "5. Default rule:",
        "   - Any unmatched files go to /Reports/ folder",
        "",
        "UPLOAD PRIORITIES:",
        "1. High priority: PDF reports with dates",
        "2. Medium priority: Charts and visualizations",
        "3. Low priority: Source files and other documents",
        "",
        "NAMING CONVENTIONS:",
        "- Use YYYY-MM-DD format for dates",
        "- Include report type in filename",
        "- Avoid special characters in filenames",
        "",
        "FOLDER CREATION:",
        "- Create folders automatically if they don't exist",
        "- Maintain hierarchy: Year → Month → Day (if applicable)",
        "- Use consistent naming across all folders"
    ]
    
    for line in content:
        if line.startswith("FOLDER ORGANIZATION RULES:") or line.startswith("UPLOAD PRIORITIES:") or line.startswith("NAMING CONVENTIONS:") or line.startswith("FOLDER CREATION:"):
            c.setFont("Helvetica-Bold", 12)
        else:
            c.setFont("Helvetica", 12)
        
        c.drawString(100, y_position, line)
        y_position -= 15
        
        # Add page break if needed
        if y_position < 100:
            c.showPage()
            y_position = height - 100
            c.setFont("Helvetica", 12)
    
    c.save()
    print("✅ Created process document")


def create_sample_python_files():
    """Create sample Python files for chart generation"""
    print("🐍 Creating sample Python files...")
    
    # Sample chart generation script
    chart_script = '''"""
Sample chart generation script
Generated on: 2024-09-16
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta

def generate_sales_chart():
    """Generate a sample sales chart"""
    dates = [datetime.now() - timedelta(days=i) for i in range(30)]
    values = np.random.randn(30).cumsum() + 100
    
    plt.figure(figsize=(10, 6))
    plt.plot(dates, values, marker='o', linewidth=2)
    plt.title('Sales Performance Report')
    plt.xlabel('Date')
    plt.ylabel('Sales ($)')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('sales_chart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Chart generated successfully!")

if __name__ == "__main__":
    generate_sales_chart()
'''
    
    with open('data/reports/chart_generator_2024-09-16.py', 'w') as f:
        f.write(chart_script)
    
    # Sample Jupyter notebook
    notebook_content = '''{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Data Analysis Report\\n",
    "Generated on: 2024-09-15\\n",
    "\\n",
    "This notebook contains analysis of quarterly performance data."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\\n",
    "import matplotlib.pyplot as plt\\n",
    "import numpy as np\\n",
    "\\n",
    "# Load data\\n",
    "data = pd.read_csv('quarterly_data.csv')\\n",
    "print(data.head())"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}'''
    
    with open('data/reports/quarterly_analysis_2024-09-15.ipynb', 'w') as f:
        f.write(notebook_content)
    
    print("✅ Created 2 sample Python files")


def main():
    """Create all mockup files"""
    print("🚀 Creating mockup reports and process document...")
    
    # Ensure directories exist
    os.makedirs('data/reports', exist_ok=True)
    
    # Create all mockup files
    create_sample_charts()
    create_sample_pdfs()
    create_sample_python_files()
    create_process_document()
    
    print("\n✅ All mockup files created successfully!")
    print("\nFiles created:")
    print("📊 Charts:")
    print("   - sales_report_2024-09-16.png")
    print("   - quarterly_revenue_2024-09-15.png")
    print("   - device_analytics_2024-09-14.png")
    print("\n📄 PDF Reports:")
    print("   - monthly_summary_2024-09-16.pdf")
    print("   - technical_analysis_2024-09-15.pdf")
    print("\n🐍 Python Files:")
    print("   - chart_generator_2024-09-16.py")
    print("   - quarterly_analysis_2024-09-15.ipynb")
    print("\n📋 Process Document:")
    print("   - process_document.pdf")


if __name__ == "__main__":
    main()