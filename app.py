import streamlit as st
import pandas as pd
import csv
import mysql.connector
from mysql.connector import Error

# ============================================
# CONFIGURATION & CONSTANTS
# ============================================
SUBJECTS = [
    "Telugu",
    "Hindi",
    "English",
    "Maths",
    "Science",
    "Social",
    "Computers",
    "Physical Education",
    "Art",
    "Social Studies",
    "Chemistry",
    "Physics",
    "Biology",
    "Literature",
    "Geography",
    "Economics",
    "Accounts",
    "Marathi",
    "Coding",
    "GK"
]
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "RSNA8531",
    "database": "student_db"
}

# ============================================
# GRADE ASSIGNMENT FUNCTION
# ============================================
def assign_grade(avg_marks):
    """Assign grade based on average marks"""
    if avg_marks >= 90:
        return "A+"
    elif avg_marks >= 80:
        return "A"
    elif avg_marks >= 70:
        return "B+"
    elif avg_marks >= 60:
        return "B"
    elif avg_marks >= 50:
        return "C"
    elif avg_marks >= 35:
        return "D"
    else:
        return "F"

# ============================================
# DATABASE FUNCTIONS
# ============================================
def connect_db():
    """Connect to MySQL database"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"Database Connection Error: {e}")
        return None

def read_from_database():
    """Read student data from MySQL database"""
    try:
        conn = connect_db()
        if conn is None:
            return None
        
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        
        student_data = []
        for row in rows:
            roll_no = int(row[0])
            name = str(row[1])
            # Columns 2 onwards are marks for different subjects
            subject_marks = [int(x) for x in row[2:]]
            total_marks = sum(subject_marks)
            avg_marks = total_marks // len(subject_marks) if subject_marks else 0
            
            student_data.append({
                'roll_no': roll_no,
                'name': name,
                'subject_marks': subject_marks,
                'total_marks': total_marks,
                'avg_marks': avg_marks
            })
        
        conn.close()
        return student_data
    
    except Error as e:
        st.error(f"Database Error: {e}")
        return None

# ============================================
# CSV FUNCTIONS
# ============================================
def read_from_csv(csv_file):
    """Read student data from CSV file with multiple subjects"""
    try:
        df = pd.read_csv(csv_file)
        student_data = []
        
        for _, row in df.iterrows():
            roll_no = int(row.iloc[0])
            name = row.iloc[1].strip()
            
            # Get all marks from column 2 onwards
            subject_marks = []
            for i in range(2, len(row)):
                try:
                    mark = int(row.iloc[i])
                    if 0 <= mark <= 100:
                        subject_marks.append(mark)
                except (ValueError, TypeError):
                    continue
            
            if subject_marks:
                total_marks = sum(subject_marks)
                avg_marks = total_marks // len(subject_marks)
                
                student_data.append({
                    'roll_no': roll_no,
                    'name': name,
                    'subject_marks': subject_marks,
                    'total_marks': total_marks,
                    'avg_marks': avg_marks
                })
        
        return student_data if student_data else None
    
    except Exception as e:
        st.error(f"Error reading CSV: {str(e)}")
        return None

# ============================================
# ANALYSIS FUNCTION
# ============================================
def analyze_students(student_data):
    """Analyze student data and return statistics"""
    if not student_data:
        return None
    
    avg_marks_list = [student['avg_marks'] for student in student_data]
    
    highest_marks = max(avg_marks_list)
    lowest_marks = min(avg_marks_list)
    class_average = sum(avg_marks_list) / len(avg_marks_list)
    
    # Find topper and lowest scorer
    topper = next((s for s in student_data if s['avg_marks'] == highest_marks), None)
    lowest_scorer = next((s for s in student_data if s['avg_marks'] == lowest_marks), None)
    
    # Sort by average marks
    sorted_students = sorted(student_data, key=lambda x: x['avg_marks'], reverse=True)
    
    return {
        'sorted_students': sorted_students,
        'highest_marks': highest_marks,
        'lowest_marks': lowest_marks,
        'class_average': class_average,
        'topper': topper,
        'lowest_scorer': lowest_scorer,
        'total_students': len(student_data)
    }

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="Student Marks Analyzer",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 30px;
    }
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Title
st.markdown('<h1 class="header">🎓 Student Performance Analyzer</h1>', unsafe_allow_html=True)
st.markdown("*Analyze student performance across multiple subjects*")
st.markdown("---")

# ============================================
# SIDEBAR - INPUT METHOD SELECTION
# ============================================
st.sidebar.title("📊 Input Method")
input_method = st.sidebar.radio(
    "Select how to input student data:",
    ["Manual Entry", "Upload CSV File", "Load from Database"]
)

student_data = []

# ============================================
# METHOD 1: MANUAL ENTRY
# ============================================
if input_method == "Manual Entry":
    st.sidebar.subheader("Manual Student Entry")
    
    # Subject Configuration
    st.sidebar.write("### Configure Subjects")
    num_subjects = st.sidebar.number_input("Number of subjects:", min_value=1, max_value=20, value=5)
    
    # Input custom subject names
    custom_subjects = []
    subject_cols = st.sidebar.columns(num_subjects)
    
    for j in range(num_subjects):
        with subject_cols[j % num_subjects]:
            subject_name = st.text_input(
                f"Subject {j+1} Name",
                value=SUBJECTS[j] if j < len(SUBJECTS) else f"Subject {j+1}",
                key=f"subject_name_{j}"
            )
            custom_subjects.append(subject_name if subject_name else f"Subject {j+1}")
    
    st.sidebar.write("---")
    
    # Student Data Input
    num_students = st.sidebar.number_input("Number of students:", min_value=1, max_value=50, value=1)
    
    student_data = []
    
    for i in range(num_students):
        st.sidebar.write(f"### Student {i+1}")
        
        col1, col2 = st.sidebar.columns(2)
        with col1:
            roll_no = st.number_input(f"Roll No {i+1}:", min_value=1, key=f"roll_{i}", step=1)
        with col2:
            name = st.text_input(f"Name {i+1}:", key=f"name_{i}")
        
        subject_marks = []
        subject_cols = st.sidebar.columns(num_subjects)
        
        for j in range(num_subjects):
            with subject_cols[j % num_subjects]:
                mark = st.number_input(
                    f"{custom_subjects[j]}",
                    min_value=0,
                    max_value=100,
                    key=f"mark_{i}_{j}",
                    step=1
                )
                subject_marks.append(mark)
        
        if name and subject_marks:
            total_marks = sum(subject_marks)
            avg_marks = total_marks // num_subjects
            
            student_data.append({
                'roll_no': roll_no,
                'name': name,
                'subject_marks': subject_marks,
                'total_marks': total_marks,
                'avg_marks': avg_marks,
                'subjects': custom_subjects
            })

# ============================================
# METHOD 2: CSV UPLOAD
# ============================================
elif input_method == "Upload CSV File":
    st.sidebar.subheader("Upload CSV File")
    st.sidebar.info("""
    **CSV Format Required:**
    ```
    Roll No,Name,Math,Science,English,History,Computer
    1,Alice,85,90,88,92,87
    2,Bob,75,80,85,78,82
    ```
    """)
    
    uploaded_file = st.sidebar.file_uploader("Choose a CSV file", type="csv")
    if uploaded_file is not None:
        student_data = read_from_csv(uploaded_file)

# ============================================
# METHOD 3: DATABASE
# ============================================
elif input_method == "Load from Database":
    st.sidebar.subheader("MySQL Database Configuration")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        db_host = st.text_input("Host:", value="localhost", key="db_host")
        db_user = st.text_input("User:", value="root", key="db_user")
    
    with col2:
        db_pass = st.text_input("Password:", value="RSNA8531", type="password", key="db_pass")
        db_name = st.text_input("Database:", value="student_db", key="db_name")
    
    if st.sidebar.button("Connect to Database"):
        with st.spinner("Connecting to database..."):
            temp_config = {
                "host": db_host,
                "user": db_user,
                "password": db_pass,
                "database": db_name
            }
            try:
                conn = mysql.connector.connect(**temp_config)
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM students")
                rows = cursor.fetchall()
                
                student_data = []
                for row in rows:
                    roll_no = int(row[0])
                    name = str(row[1])
                    subject_marks = [int(x) for x in row[2:]]
                    total_marks = sum(subject_marks)
                    avg_marks = total_marks // len(subject_marks) if subject_marks else 0
                    
                    student_data.append({
                        'roll_no': roll_no,
                        'name': name,
                        'subject_marks': subject_marks,
                        'total_marks': total_marks,
                        'avg_marks': avg_marks
                    })
                
                conn.close()
                st.sidebar.success(f"✓ Loaded {len(student_data)} students from database!")
            
            except Error as e:
                st.sidebar.error(f"Connection Error: {e}")

# ============================================
# MAIN ANALYSIS & DISPLAY
# ============================================
if student_data:
    analysis = analyze_students(student_data)
    
    if analysis:
        # ===== STATISTICS SECTION =====
        st.subheader("📈 Class Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Students", analysis['total_students'])
        with col2:
            st.metric("Class Average", f"{analysis['class_average']:.2f}")
        with col3:
            st.metric("Highest Avg", analysis['highest_marks'])
        with col4:
            st.metric("Lowest Avg", analysis['lowest_marks'])
        
        st.markdown("---")
        
        # ===== TOPPER SECTION =====
        st.subheader("🏆 Topper & Lowest Scorer")
        col1, col2 = st.columns(2)
        
        with col1:
            if analysis['topper']:
                topper = analysis['topper']
                st.success(f"**🏆 Topper: {topper['name']}**")
                st.write(f"Roll No: {topper['roll_no']}")
                st.write(f"Total Marks: {topper['total_marks']}")
                st.write(f"Average Marks: {topper['avg_marks']}")
                st.write(f"Grade: **{assign_grade(topper['avg_marks'])}**")
        
        with col2:
            if analysis['lowest_scorer']:
                lowest = analysis['lowest_scorer']
                st.warning(f"**📉 Lowest Scorer: {lowest['name']}**")
                st.write(f"Roll No: {lowest['roll_no']}")
                st.write(f"Total Marks: {lowest['total_marks']}")
                st.write(f"Average Marks: {lowest['avg_marks']}")
                st.write(f"Grade: **{assign_grade(lowest['avg_marks'])}**")
        
        st.markdown("---")
        
        # ===== DETAILED REPORT =====
        st.subheader("📝 Detailed Student Report (Sorted by Average Marks)")
        
        report_data = []
        num_subjects = len(analysis['sorted_students'][0]['subject_marks']) if analysis['sorted_students'] else 0
        
        # Get custom subject names from first student if available
        custom_subject_names = []
        if analysis['sorted_students'] and 'subjects' in analysis['sorted_students'][0]:
            custom_subject_names = analysis['sorted_students'][0]['subjects']
        else:
            custom_subject_names = [SUBJECTS[j] if j < len(SUBJECTS) else f"Subject {j+1}" for j in range(num_subjects)]
        
        for student in analysis['sorted_students']:
            row = {
                'Roll No': student['roll_no'],
                'Name': student['name'],
                'Total Marks': student['total_marks'],
                'Average Marks': student['avg_marks'],
                'Grade': assign_grade(student['avg_marks'])
            }
            
            # Add individual subject marks with custom names
            for j, mark in enumerate(student['subject_marks']):
                subject_name = custom_subject_names[j] if j < len(custom_subject_names) else f"Subject {j+1}"
                row[subject_name] = mark
            
            report_data.append(row)
        
        df = pd.DataFrame(report_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # ===== GRADE DISTRIBUTION =====
        st.subheader("📊 Grade Distribution")
        grade_counts = {}
        for student in analysis['sorted_students']:
            grade = assign_grade(student['avg_marks'])
            grade_counts[grade] = grade_counts.get(grade, 0) + 1
        
        col1, col2 = st.columns([2, 1])
        with col1:
            grade_df = pd.DataFrame(list(grade_counts.items()), columns=['Grade', 'Count']).set_index('Grade')
            st.bar_chart(grade_df)
        
        with col2:
            st.write("**Grade Summary**")
            for grade in ['A+', 'A', 'B+', 'B', 'C', 'D', 'F']:
                count = grade_counts.get(grade, 0)
                if count > 0:
                    st.write(f"{grade}: {count} students")
        
        st.markdown("---")
        
        # ===== SUBJECT-WISE ANALYSIS =====
        st.subheader("📚 Subject-wise Analysis")
        
        num_subjects = len(analysis['sorted_students'][0]['subject_marks']) if analysis['sorted_students'] else 0
        
        # Get custom subject names from first student if available
        custom_subject_names = []
        if analysis['sorted_students'] and 'subjects' in analysis['sorted_students'][0]:
            custom_subject_names = analysis['sorted_students'][0]['subjects']
        else:
            custom_subject_names = [SUBJECTS[j] if j < len(SUBJECTS) else f"Subject {j+1}" for j in range(num_subjects)]
        
        subject_stats = {}
        
        for j in range(num_subjects):
            subject_name = custom_subject_names[j] if j < len(custom_subject_names) else f"Subject {j+1}"
            marks_in_subject = [s['subject_marks'][j] for s in analysis['sorted_students'] if j < len(s['subject_marks'])]
            
            if marks_in_subject:
                subject_stats[subject_name] = {
                    'Average': sum(marks_in_subject) / len(marks_in_subject),
                    'Highest': max(marks_in_subject),
                    'Lowest': min(marks_in_subject)
                }
        
        subject_df = pd.DataFrame(subject_stats).T
        st.dataframe(subject_df, use_container_width=True)
        
        st.markdown("---")
        
        # ===== DOWNLOAD OPTIONS =====
        st.subheader("📥 Download Reports")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📊 Download Detailed Report (CSV)",
                data=csv_data,
                file_name="student_detailed_report.csv",
                mime="text/csv"
            )
        
        with col2:
            summary_csv = subject_df.to_csv()
            st.download_button(
                label="📚 Download Subject-wise Report (CSV)",
                data=summary_csv,
                file_name="subject_wise_analysis.csv",
                mime="text/csv"
            )

else:
    st.info("👈 Please select an input method and enter/upload student data to start analyzing!")

st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: gray; font-size: 12px;">
    🎓 Student Performance Analyzer | Multi-Subject Analysis | CSV & Database Support
    </div>
    """, unsafe_allow_html=True)
