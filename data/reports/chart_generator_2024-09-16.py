"""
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
