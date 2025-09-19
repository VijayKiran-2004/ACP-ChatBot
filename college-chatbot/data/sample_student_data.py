"""
Sample Student Data Generator using Pandas
Demonstrates data processing capabilities for the hybrid chatbot
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_student_data():
    """Generate comprehensive sample student data using pandas"""
    
    # Generate student basic information
    student_ids = [f"S{i:04d}" for i in range(1, 1001)]
    names = [f"Student {i}" for i in range(1, 1001)]
    
    # Generate realistic attendance data
    attendance_data = np.random.normal(85, 10, 1000)
    attendance_data = np.clip(attendance_data, 0, 100)  # Clip between 0-100
    
    # Generate fee status
    fee_statuses = np.random.choice(['paid', 'pending', 'overdue'], 1000, p=[0.7, 0.25, 0.05])
    
    # Generate last login dates
    last_logins = [datetime.now() - timedelta(days=random.randint(0, 30)) for _ in range(1000)]
    
    # Create student DataFrame
    student_df = pd.DataFrame({
        'student_id': student_ids,
        'name': names,
        'attendance': attendance_data,
        'fee_status': fee_statuses,
        'last_login': last_logins,
        'department': np.random.choice(['Computer Science', 'Electronics', 'Mechanical', 'Civil', 'Electrical'], 1000),
        'year': np.random.choice([1, 2, 3, 4], 1000),
        'cgpa': np.random.normal(7.5, 1.2, 1000)
    })
    
    # Generate academic records
    academic_records = []
    for _, student in student_df.iterrows():
        for semester in range(1, 9):  # 8 semesters
            academic_records.append({
                'student_id': student['student_id'],
                'semester': semester,
                'subjects': random.randint(5, 7),
                'credits': random.randint(20, 30),
                'sgpa': np.random.normal(7.0, 1.5),
                'status': 'completed' if semester <= student['year'] * 2 else 'pending'
            })
    
    academic_df = pd.DataFrame(academic_records)
    
    # Generate fee records
    fee_records = []
    for _, student in student_df.iterrows():
        for year in range(1, student['year'] + 1):
            fee_records.append({
                'student_id': student['student_id'],
                'academic_year': f"202{3+year}",
                'total_fee': random.randint(50000, 150000),
                'paid_amount': random.randint(0, 150000),
                'due_date': datetime(2024, 7, 1) + timedelta(days=year*365),
                'status': 'paid' if random.random() > 0.3 else 'pending'
            })
    
    fee_df = pd.DataFrame(fee_records)
    
    # Generate query analytics data
    query_analytics = []
    query_types = ['navigation', 'faq', 'personal', 'general']
    platforms = ['web', 'whatsapp', 'telegram']
    
    for i in range(10000):  # 10k sample queries
        query_analytics.append({
            'query_id': f"Q{i:06d}",
            'timestamp': datetime.now() - timedelta(hours=random.randint(0, 24*30)),
            'query_type': random.choice(query_types),
            'platform': random.choice(platforms),
            'response_time': random.uniform(0.5, 5.0),
            'user_satisfaction': random.choice([1, 2, 3, 4, 5]),
            'resolved': random.choice([True, False])
        })
    
    analytics_df = pd.DataFrame(query_analytics)
    
    # Save DataFrames to CSV files
    student_df.to_csv('student_data.csv', index=False)
    academic_df.to_csv('academic_records.csv', index=False)
    fee_df.to_csv('fee_records.csv', index=False)
    analytics_df.to_csv('query_analytics.csv', index=False)
    
    print("Sample data generated successfully!")
    print(f"Students: {len(student_df)}")
    print(f"Academic records: {len(academic_df)}")
    print(f"Fee records: {len(fee_df)}")
    print(f"Query analytics: {len(analytics_df)}")
    
    return student_df, academic_df, fee_df, analytics_df

def analyze_student_data():
    """Demonstrate pandas analytics capabilities"""
    
    # Load data
    student_df = pd.read_csv('student_data.csv')
    academic_df = pd.read_csv('academic_records.csv')
    fee_df = pd.read_csv('fee_records.csv')
    analytics_df = pd.read_csv('query_analytics.csv')
    
    print("\n=== STUDENT DATA ANALYSIS ===")
    
    # Basic statistics
    print(f"Total Students: {len(student_df)}")
    print(f"Average Attendance: {student_df['attendance'].mean():.2f}%")
    print(f"Fee Status Distribution:")
    print(student_df['fee_status'].value_counts())
    
    # Department-wise analysis
    print(f"\nDepartment-wise Attendance:")
    dept_attendance = student_df.groupby('department')['attendance'].agg(['mean', 'count'])
    print(dept_attendance)
    
    # Year-wise analysis
    print(f"\nYear-wise Average CGPA:")
    year_cgpa = student_df.groupby('year')['cgpa'].mean()
    print(year_cgpa)
    
    # Academic performance analysis
    print(f"\n=== ACADEMIC ANALYSIS ===")
    academic_summary = academic_df.groupby('student_id').agg({
        'sgpa': 'mean',
        'credits': 'sum',
        'semester': 'max'
    }).rename(columns={'sgpa': 'avg_sgpa', 'semester': 'current_semester'})
    
    print(f"Academic Summary (Top 10 students):")
    print(academic_summary.nlargest(10, 'avg_sgpa'))
    
    # Fee analysis
    print(f"\n=== FEE ANALYSIS ===")
    fee_summary = fee_df.groupby('student_id').agg({
        'total_fee': 'sum',
        'paid_amount': 'sum'
    })
    fee_summary['outstanding'] = fee_summary['total_fee'] - fee_summary['paid_amount']
    
    print(f"Students with Outstanding Fees:")
    outstanding = fee_summary[fee_summary['outstanding'] > 0]
    print(f"Count: {len(outstanding)}")
    print(f"Total Outstanding Amount: ₹{outstanding['outstanding'].sum():,.2f}")
    
    # Query analytics
    print(f"\n=== QUERY ANALYTICS ===")
    print(f"Total Queries: {len(analytics_df)}")
    print(f"Average Response Time: {analytics_df['response_time'].mean():.2f} seconds")
    print(f"Average Satisfaction: {analytics_df['user_satisfaction'].mean():.2f}/5")
    
    print(f"\nQuery Type Distribution:")
    print(analytics_df['query_type'].value_counts())
    
    print(f"\nPlatform Usage:")
    print(analytics_df['platform'].value_counts())
    
    # Time-based analysis
    analytics_df['timestamp'] = pd.to_datetime(analytics_df['timestamp'])
    analytics_df['hour'] = analytics_df['timestamp'].dt.hour
    
    print(f"\nPeak Usage Hours:")
    hourly_usage = analytics_df.groupby('hour').size()
    print(hourly_usage.nlargest(5))

if __name__ == "__main__":
    # Generate sample data
    student_df, academic_df, fee_df, analytics_df = generate_sample_student_data()
    
    # Perform analysis
    analyze_student_data()
