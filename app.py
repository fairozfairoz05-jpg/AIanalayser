import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# -----------------------------------------------------
# 👇 1. CONFIGURE GEMINI API (Use environment variable)
# -----------------------------------------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    GEMINI_AVAILABLE = True
else:
    st.warning("⚠️ GOOGLE_API_KEY environment variable not found. Using fallback logic.")
    GEMINI_AVAILABLE = False


# -----------------------------------------------------
# 👇 2. SQLITE DATABASE CONNECTION
# -----------------------------------------------------
DATABASE_PATH = "GeoBranchPerformance.db"

# SQLite connection
conn_str = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(conn_str)


# -----------------------------------------------------
# 👇 3. LLM FUNCTION — Convert English → SQL using Gemini AI
# -----------------------------------------------------
def convert_nl_to_sql(user_text):
    try:
        # List available models and find one that supports generateContent
        available_models = genai.list_models()
        model_name = None
        for model in available_models:
            if 'generateContent' in model.supported_generation_methods:
                model_name = model.name
                break

        if not model_name:
            raise Exception("No suitable Gemini model found that supports generateContent")

        # Use Gemini AI to generate SQL
        model = genai.GenerativeModel(model_name.split('/')[-1])  # Extract model name from full path

        # Define the schema for the AI
        schema = """
        Database Schema:
        - branch_performance table with columns:
          branch_code (TEXT), branch_name (TEXT), state (TEXT), latitude (REAL), longitude (REAL),
          total_disbursal (REAL), total_overdue (REAL), overdue_percentage (REAL)

        Available states: Karnataka, Maharashtra, Delhi, Tamil Nadu
        """

        prompt = f"""
        {schema}

        Convert this natural language query to a valid SQLite SELECT statement:
        "{user_text}"

        IMPORTANT: Return ONLY the SQL query with no additional text, explanations, or formatting.
        Do not include any prefixes like "SQL:" or "Query:".
        Just the raw SQL statement.

        Example: SELECT * FROM branch_performance WHERE state = 'Karnataka'
        """

        response = model.generate_content(prompt)
        sql_query = response.text.strip()

        # Clean up the response (remove markdown code blocks and unwanted prefixes)
        if sql_query.startswith('```sql'):
            sql_query = sql_query[6:]
        if sql_query.endswith('```'):
            sql_query = sql_query[:-3]

        # Remove common prefixes that AI might add
        prefixes_to_remove = ['SQL:', 'Query:', 'SELECT:', 'sqlite', 'ite']
        for prefix in prefixes_to_remove:
            if sql_query.lower().startswith(prefix.lower()):
                sql_query = sql_query[len(prefix):].strip()

        sql_query = sql_query.strip()

        # Ensure it starts with SELECT
        if not sql_query.upper().startswith('SELECT'):
            sql_query = 'SELECT * FROM branch_performance'  # fallback

        return sql_query

    except Exception as e:
        st.error(f"Gemini API Error: {e}")
        return None


# -----------------------------------------------------
# 👇 4. LOAD MAIN TABLE FROM SQL SERVER
# -----------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_sql("SELECT * FROM branch_performance", engine)
    return df


# -----------------------------------------------------
# 👇 5. STREAMLIT DASHBOARD UI
# -----------------------------------------------------
st.set_page_config(page_title="Branch Performance Dashboard", layout="wide")
st.title("📍 Geo-Aware Branch Performance Analyzer")

df = load_data()


# KPI CARDS
col1, col2, col3 = st.columns(3)
col1.metric("Total Disbursal", f"₹{df['total_disbursal'].sum():,.2f}")
col2.metric("Total Overdue", f"₹{df['total_overdue'].sum():,.2f}")
col3.metric("Avg Overdue %", f"{df['overdue_percentage'].mean():.2f}%")

st.markdown("---")


# -----------------------------------------------------
# 👇 6. NATURAL LANGUAGE → SQL INPUT BOX
# -----------------------------------------------------
st.subheader("🤖 Ask Your Question (Natural Language → SQL Query)")

user_msg = st.text_input(
    "Example: 'Show branches in Karnataka with overdue > 10%'"
)

if user_msg:
    if GEMINI_AVAILABLE:
        st.write("🔄 Generating SQL using Gemini...")
    else:
        st.write("🔄 Generating SQL using fallback logic...")

    try:
        sql_query = convert_nl_to_sql(user_msg)

        if sql_query:
            st.code(sql_query, language="sql")

            try:
                df_result = pd.read_sql(sql_query, engine)
                st.success("Query Successful!")
                st.dataframe(df_result)
            except Exception as e:
                st.error(f"❌ SQL Error: {e}")
                st.info("💡 Try a simpler query like 'Show all branches' or 'Show branches in Karnataka'")
        else:
            st.error("❌ Failed to generate SQL query. Please check your API key and try again.")

    except Exception as api_error:
        st.error(f"❌ API Error: {str(api_error)}")
        st.info("💡 The AI service may be unavailable. Try using the dashboard features above instead.")
        st.info("💡 Alternative: Use direct SQL queries if you know the syntax.")


# -----------------------------------------------------
# 👇 7. SHOW MAIN TABLE
# -----------------------------------------------------
st.subheader("📋 Branch Performance Table")
st.dataframe(df)


# -----------------------------------------------------
# 👇 8. BAR CHART — OVERDUE %
# -----------------------------------------------------
st.subheader("📊 Branch Overdue % (High to Low)")

df_sorted = df.sort_values(by="overdue_percentage", ascending=False)

fig_bar = px.bar(
    df_sorted,
    x="branch_name",
    y="overdue_percentage",
    color="overdue_percentage",
    labels={"overdue_percentage": "Overdue Percentage (%)"},
)

st.plotly_chart(fig_bar, width='stretch')
