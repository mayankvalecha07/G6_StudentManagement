import streamlit as st
import sqlite3
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

# Database connection
conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    course TEXT,
    email TEXT
)
""")
conn.commit()

# Insert dummy records only if database is empty
cursor.execute("SELECT COUNT(*) FROM students")
count = cursor.fetchone()[0]

if count == 0:
    dummy_students = [
        ("Rahul Sharma", 20, "BCA", "rahul@gmail.com"),
        ("Priya Verma", 21, "B.Tech", "priya@gmail.com"),
        ("Aman Kumar", 22, "BBA", "aman@gmail.com"),
        ("Simran Kaur", 20, "BCA", "simran@gmail.com")
    ]

    cursor.executemany("""
        INSERT INTO students (name, age, course, email)
        VALUES (?, ?, ?, ?)
    """, dummy_students)

    conn.commit()


# Main heading
st.title("🎓 Student Record Management System")
st.write("Manage student information easily using CRUD operations.")

st.divider()

# TOP NAVIGATION - FOUR VIEWS
menu = st.radio(
    "Navigation",
    ["➕ Add Student", "📋 View Students",
     "✏️ Update Student", "🗑️ Delete Student"],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()


# ---------------- ADD STUDENT ----------------
if menu == "➕ Add Student":

    st.header("➕ Add New Student")

    with st.form("add_student_form"):

        name = st.text_input("Student Name")
        age = st.number_input("Age", 1, 100, 18)
        course = st.text_input("Course")
        email = st.text_input("Email Address")

        submit = st.form_submit_button("Add Student")

        if submit:
            if name and course and email:
                cursor.execute("""
                    INSERT INTO students (name, age, course, email)
                    VALUES (?, ?, ?, ?)
                """, (name, age, course, email))

                conn.commit()
                st.success("Student added successfully!")
            else:
                st.warning("Please fill all fields.")


# ---------------- VIEW STUDENTS ----------------
elif menu == "📋 View Students":

    st.header("📋 All Student Records")

    df = pd.read_sql_query(
        "SELECT * FROM students", conn
    )

    # Dashboard statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Students", len(df))

    if not df.empty:
        col2.metric("Total Courses", df["course"].nunique())
        col3.metric("Average Age", round(df["age"].mean(), 1))
    else:
        col2.metric("Total Courses", 0)
        col3.metric("Average Age", 0)

    st.divider()

    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No student records found.")


# ---------------- UPDATE STUDENT ----------------
elif menu == "✏️ Update Student":

    st.header("✏️ Update Student Details")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    if students:

        student_dict = {
            f"{s[0]} - {s[1]}": s[0] for s in students
        }

        selected = st.selectbox(
            "Select Student",
            list(student_dict.keys())
        )

        student_id = student_dict[selected]

        cursor.execute("""
            SELECT name, age, course, email
            FROM students WHERE id=?
        """, (student_id,))

        data = cursor.fetchone()

        with st.form("update_student_form"):

            name = st.text_input("Student Name", value=data[0])
            age = st.number_input(
                "Age", 1, 100, value=data[1]
            )
            course = st.text_input("Course", value=data[2])
            email = st.text_input("Email", value=data[3])

            update = st.form_submit_button("Update Student")

            if update:
                if name and course and email:
                    cursor.execute("""
                        UPDATE students
                        SET name=?, age=?, course=?, email=?
                        WHERE id=?
                    """, (name, age, course, email, student_id))

                    conn.commit()
                    st.success("Student updated successfully!")
                else:
                    st.warning("Please fill all fields.")

    else:
        st.info("No students available to update.")


# ---------------- DELETE STUDENT ----------------
elif menu == "🗑️ Delete Student":

    st.header("🗑️ Delete Student Record")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    if students:

        student_dict = {
            f"{s[0]} - {s[1]}": s[0] for s in students
        }

        selected = st.selectbox(
            "Select Student to Delete",
            list(student_dict.keys())
        )

        student_id = student_dict[selected]

        st.warning("Are you sure you want to delete this student?")

        if st.button("Delete Student", type="primary"):

            cursor.execute(
                "DELETE FROM students WHERE id=?",
                (student_id,)
            )

            conn.commit()
            st.success("Student deleted successfully!")

    else:
        st.info("No students available to delete.")

conn.close()