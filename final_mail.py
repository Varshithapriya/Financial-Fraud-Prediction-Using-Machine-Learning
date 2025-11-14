import streamlit as st
import time
import pandas as pd
import io
from datetime import time as dt_time
import plotly.graph_objects as go
import plotly.express as px
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background: linear-gradient(to bottom right, #f8fafc, #e2e8f0);
    }
    .stButton>button {
        width: 100%;
        background-color: #2563eb;
        color: white;
        font-weight: 600;
        padding: 0.75rem;
        border-radius: 0.5rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
    }
    .fraud-alert {
        padding: 1.5rem;
        border-radius: 0.5rem;
        background-color: #fef2f2;
        border: 2px solid #fecaca;
        margin: 1rem 0;
    }
    .safe-alert {
        padding: 1.5rem;
        border-radius: 0.5rem;
        background-color: #f0fdf4;
        border: 2px solid #bbf7d0;
        margin: 1rem 0;
    }
    .risk-factor {
        background-color: #f9fafb;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stats-box {
        padding: 1.5rem;
        border-radius: 0.75rem;
        background: linear-gradient(135deg, #ffffff 0%, #f3f4f6 100%);
        border: 2px solid #e5e7eb;
        margin: 0.5rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }
    .nav-button {
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: 600;
        border: none;
        cursor: pointer;
    }
    .nav-button-active {
        background-color: #2563eb;
        color: white;
    }
    .nav-button-inactive {
        background-color: #e5e7eb;
        color: #374151;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'dashboard'
if 'single_result' not in st.session_state:
    st.session_state.single_result = None
if 'batch_results' not in st.session_state:
    st.session_state.batch_results = None
if 'amount' not in st.session_state:
    st.session_state.amount = 0.0
if 'location' not in st.session_state:
    st.session_state.location = ''
if 'merchant_category' not in st.session_state:
    st.session_state.merchant_category = 'Select category'
if 'card_present' not in st.session_state:
    st.session_state.card_present = 'Yes'
if 'time_of_day' not in st.session_state:
    st.session_state.time_of_day = dt_time(12, 0)
if 'account_age' not in st.session_state:
    st.session_state.account_age = 0
if 'prev_transactions' not in st.session_state:
    st.session_state.prev_transactions = 0
if 'email_configured' not in st.session_state:
    st.session_state.email_configured = False

# Backend email service configuration
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 465))
SENDER_EMAIL = os.getenv('SENDER_EMAIL', '')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', '')
RECIPIENT_EMAILS = os.getenv('RECIPIENT_EMAILS', '').split(',')
RECIPIENT_EMAILS = [e.strip() for e in RECIPIENT_EMAILS if e.strip()]

# Check if email is configured
EMAIL_CONFIGURED = bool(SENDER_EMAIL and SENDER_PASSWORD and RECIPIENT_EMAILS)

def login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("""
            <div style='text-align: center; padding: 2rem; background: white; border-radius: 1rem; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);'>
                <h1 style='color: #1f2937;'>🛡️ Fraud Detection System</h1>
                <p style='color: #1f2937; margin-bottom: 2rem; font-size: 18px; font-weight: 600;'>Secure Login Portal</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submit = st.form_submit_button("Sign In")
            
            if submit:
                if username == "admin" and password == "demo123":
                    st.session_state.logged_in = True
                    st.session_state.current_page = 'dashboard'
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Try admin/demo123")
        
        st.info("Demo credentials: admin / demo123")

def analyze_transaction(data):
    time.sleep(0.5)
    
    amount = float(data['amount']) if data['amount'] else 0
    account_age = int(data['account_age']) if data['account_age'] else 0
    prev_trans = int(data['prev_transactions']) if data['prev_transactions'] else 0
    
    risk_score = 0
    reasons = []
    
    if amount > 5000:
        risk_score += 35
        reasons.append('Unusually high transaction amount')
    elif amount > 2000:
        risk_score += 20
    
    if data['card_present'] == 'No (Online/Phone)':
        risk_score += 25
        reasons.append('Card not present transaction')
    
    if account_age < 90:
        risk_score += 20
        reasons.append('Recently opened account')
    
    if data['time_of_day']:
        hour = int(str(data['time_of_day']).split(':')[0])
        if hour < 6 or hour > 23:
            risk_score += 15
            reasons.append('Transaction at unusual hours')
    
    if prev_trans < 5:
        risk_score += 10
        reasons.append('Limited transaction history')
    
    if 'international' in str(data['location']).lower():
        risk_score += 15
        reasons.append('International transaction detected')
    
    is_fraudulent = risk_score > 50
    confidence = min(95, 60 + risk_score * 0.5)
    
    return {
        'is_fraudulent': is_fraudulent,
        'risk_score': risk_score,
        'confidence': round(confidence, 1),
        'reasons': reasons if reasons else ['Transaction appears normal'],
        'recommendation': 'Block' if is_fraudulent else 'Approve'
    }

def process_batch(df):
    results = []
    
    for idx, row in df.iterrows():
        transaction_data = {
            'amount': float(row.get('amount', 0)),
            'location': str(row.get('location', '')),
            'merchant_category': str(row.get('merchant_category', '')),
            'card_present': str(row.get('card_present', 'Yes')),
            'time_of_day': str(row.get('time_of_day', '12:00')),
            'account_age': int(row.get('account_age', 0)),
            'prev_transactions': int(row.get('prev_transactions', 0))
        }
        result = analyze_transaction(transaction_data)
        results.append(result)
    
    return results

def create_pie_chart(fraudulent_count, legitimate_count):
    labels = ['Fraudulent', 'Legitimate']
    values = [fraudulent_count, legitimate_count]
    colors = ['#dc2626', '#16a34a']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        textposition='inside',
        textinfo='label+percent+value'
    )])
    
    fig.update_layout(title_text="Fraud vs Legitimate", height=400, showlegend=True)
    return fig

def create_risk_score_histogram(risk_scores):
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=risk_scores, nbinsx=20, marker_color='#3b82f6', name='Risk Score'))
    fig.update_layout(title_text="Risk Score Distribution", xaxis_title="Risk Score", yaxis_title="Count", height=400)
    return fig

def create_status_bar_chart(results_df):
    status_counts = results_df['recommendation'].value_counts()
    fig = go.Figure(data=[go.Bar(
        y=status_counts.index,
        x=status_counts.values,
        orientation='h',
        marker=dict(color=['#dc2626' if status == 'Block' else '#16a34a' for status in status_counts.index])
    )])
    fig.update_layout(title_text="Recommendation Status", xaxis_title="Count", height=350)
    return fig

def create_confidence_scatter(results_df):
    colors = ['#dc2626' if fraud else '#16a34a' for fraud in results_df['is_fraudulent']]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=results_df['risk_score'],
        y=results_df['confidence'],
        mode='markers',
        marker=dict(size=8, color=colors, line=dict(width=1, color='white'))
    ))
    fig.update_layout(title_text="Risk Score vs Confidence", xaxis_title="Risk Score", yaxis_title="Confidence (%)", height=400)
    return fig

def send_fraud_alert_email(transaction_data, result):
    """Send fraud alert email using backend credentials"""
    if not EMAIL_CONFIGURED:
        st.warning("⚠️ Email service not configured on the backend.")
        return False
    
    try:
        # Create email content
        subject = "🚨 FRAUD ALERT - Transaction Detected"
        
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h2 style="color: #dc2626; margin-top: 0;">🚨 FRAUD ALERT</h2>
                <p style="color: #333; font-size: 16px;">A fraudulent transaction has been detected by our system.</p>
                
                <div style="background-color: #fef2f2; padding: 20px; border-left: 4px solid #dc2626; margin: 20px 0; border-radius: 4px;">
                    <h3 style="color: #991b1b; margin-top: 0;">Transaction Details</h3>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; font-weight: bold; color: #374151; width: 40%;">Amount:</td>
                            <td style="padding: 10px; color: #1f2937;">${transaction_data['amount']:.2f}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; font-weight: bold; color: #374151;">Location:</td>
                            <td style="padding: 10px; color: #1f2937;">{transaction_data['location']}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; font-weight: bold; color: #374151;">Merchant Category:</td>
                            <td style="padding: 10px; color: #1f2937;">{transaction_data['merchant_category']}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; font-weight: bold; color: #374151;">Card Present:</td>
                            <td style="padding: 10px; color: #1f2937;">{transaction_data['card_present']}</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e5e7eb;">
                            <td style="padding: 10px; font-weight: bold; color: #374151;">Time:</td>
                            <td style="padding: 10px; color: #1f2937;">{transaction_data['time_of_day']}</td>
                        </tr>
                    </table>
                </div>
                
                <div style="background-color: #f0fdf4; padding: 20px; border-left: 4px solid #dc2626; margin: 20px 0; border-radius: 4px;">
                    <h3 style="color: #991b1b; margin-top: 0;">Risk Analysis</h3>
                    <p style="color: #1f2937;"><strong>Risk Score:</strong> {result['risk_score']}/100</p>
                    <p style="color: #1f2937;"><strong>Confidence:</strong> {result['confidence']}%</p>
                    <p style="color: #1f2937;"><strong>Recommendation:</strong> {result['recommendation']}</p>
                </div>
                
                <div style="background-color: #fef2f2; padding: 20px; border-left: 4px solid #dc2626; margin: 20px 0; border-radius: 4px;">
                    <h3 style="color: #991b1b; margin-top: 0;">Risk Factors Detected</h3>
                    <ul style="color: #1f2937; padding-left: 20px;">
                        {"".join([f"<li>{reason}</li>" for reason in result['reasons']])}
                    </ul>
                </div>
                
                <p style="color: #666; font-size: 12px; margin-top: 30px; text-align: center; border-top: 1px solid #e5e7eb; padding-top: 20px;">
                    This is an automated alert from the Fraud Detection System. Please take appropriate action.
                </p>
            </div>
        </body>
        </html>
        """
        
        # Send email using backend credentials
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = ', '.join(RECIPIENT_EMAILS)
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        st.error(f"❌ Error sending email: {str(e)}")
        return False

def single_transaction_page():
    st.markdown("## 💳 Single Transaction Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Input Transaction Details")
        
        amount = st.number_input("Transaction Amount ($)", min_value=0.0, step=0.01, format="%.2f", value=st.session_state.amount, key='amount_input')
        location = st.text_input("Location", value=st.session_state.location, placeholder="New York, USA", key='location_input')
        
        categories = ["Select category", "Retail", "Online Shopping", "Restaurant", "Gas Station", "Travel", "Entertainment"]
        merchant_index = categories.index(st.session_state.merchant_category) if st.session_state.merchant_category in categories else 0
        merchant_category = st.selectbox("Merchant Category", categories, index=merchant_index, key='merchant_input')
        
        card_options = ["Yes", "No (Online/Phone)"]
        card_index = card_options.index(st.session_state.card_present) if st.session_state.card_present in card_options else 0
        card_present = st.selectbox("Card Present", card_options, index=card_index, key='card_input')
        
        time_of_day = st.time_input("Time of Transaction", value=st.session_state.time_of_day, key='time_input')
        account_age = st.number_input("Account Age (days)", min_value=0, step=1, value=int(st.session_state.account_age), key='age_input')
        prev_transactions = st.number_input("Previous Transactions (30 days)", min_value=0, step=1, value=int(st.session_state.prev_transactions), key='prev_input')
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("📝 Legitimate Example", use_container_width=True):
                st.session_state.amount = 150.00
                st.session_state.location = 'New York, USA'
                st.session_state.merchant_category = 'Restaurant'
                st.session_state.card_present = 'Yes'
                st.session_state.time_of_day = dt_time(14, 30)
                st.session_state.account_age = 730
                st.session_state.prev_transactions = 45
                st.rerun()
        
        with col_btn2:
            if st.button("⚠️ Fraud Example", use_container_width=True):
                st.session_state.amount = 8500.00
                st.session_state.location = 'International - Nigeria'
                st.session_state.merchant_category = 'Online Shopping'
                st.session_state.card_present = 'No (Online/Phone)'
                st.session_state.time_of_day = dt_time(3, 15)
                st.session_state.account_age = 25
                st.session_state.prev_transactions = 2
                st.rerun()
        
        if st.button("🔍 Analyze Transaction", use_container_width=True, key='analyze_btn'):
            transaction_data = {
                'amount': amount,
                'location': location,
                'merchant_category': merchant_category,
                'card_present': card_present,
                'time_of_day': time_of_day,
                'account_age': account_age,
                'prev_transactions': prev_transactions
            }
            with st.spinner("Analyzing..."):
                st.session_state.single_result = analyze_transaction(transaction_data)
            st.rerun()
    
    with col2:
        st.markdown("### Analysis Results")
        
        if st.session_state.single_result is None:
            st.markdown("<div style='text-align: center; padding: 3rem; color: #9ca3af;'><h1>🛡️</h1><p>Enter details and click analyze</p></div>", unsafe_allow_html=True)
        else:
            result = st.session_state.single_result
            
            if result['is_fraudulent']:
                st.markdown(f"""
                    <div class='fraud-alert'>
                        <h2 style='color: #991b1b; margin: 0;'>⚠️ FRAUD DETECTED</h2>
                        <p style='color: #dc2626; margin: 0.5rem 0 0 0;'>Confidence: {result['confidence']}%</p>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class='safe-alert'>
                        <h2 style='color: #166534; margin: 0;'>✅ LEGITIMATE</h2>
                        <p style='color: #16a34a; margin: 0.5rem 0 0 0;'>Confidence: {result['confidence']}%</p>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"**Risk Score:** {result['risk_score']}/100")
            
            if result['risk_score'] > 70:
                st.markdown(f'<div style="background: #dc2626; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            elif result['risk_score'] > 40:
                st.markdown(f'<div style="background: #eab308; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background: #16a34a; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("#### 🎯 Risk Factors:")
            for reason in result['reasons']:
                st.markdown(f"<div class='risk-factor'>• {reason}</div>", unsafe_allow_html=True)
            
            st.markdown("#### 💡 Recommendation:")
            if result['is_fraudulent']:
                st.error(result['recommendation'])
                if EMAIL_CONFIGURED:
                    if st.button("📧 Send Fraud Alert Email", use_container_width=True, key='send_fraud_email'):
                        transaction_data = {
                            'amount': amount,
                            'location': location,
                            'merchant_category': merchant_category,
                            'card_present': card_present,
                            'time_of_day': time_of_day,
                            'account_age': account_age,
                            'prev_transactions': prev_transactions
                        }
                        if send_fraud_alert_email(transaction_data, result):
                            st.success("✅ Fraud alert email sent successfully!")
                        else:
                            st.error("❌ Failed to send email")
                else:
                    st.info("📧 Email service is not configured on the backend.")
            else:
                st.success(result['recommendation'])

def batch_upload_page():
    st.markdown("## 📤 Upload Data")
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.markdown("#### 📋 Template")
        template_df = pd.DataFrame({
            'amount': [150.00, 8500.00],
            'location': ['New York, USA', 'International - Nigeria'],
            'merchant_category': ['Restaurant', 'Online Shopping'],
            'card_present': ['Yes', 'No (Online/Phone)'],
            'time_of_day': ['14:30', '03:15'],
            'account_age': [730, 25],
            'prev_transactions': [45, 2]
        })
        csv_template = template_df.to_csv(index=False)
        st.download_button(label="⬇️ Download Template", data=csv_template, file_name="template.csv", mime="text/csv", use_container_width=True)
    
    with col1:
        st.markdown("#### 📥 Upload CSV File")
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv", key='batch_uploader')
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.markdown("### File Preview")
            st.dataframe(df.head(10), use_container_width=True)
            
            if st.button("🔍 Process Batch", use_container_width=True, key='process_batch_btn'):
                with st.spinner(f"Processing {len(df)} transactions..."):
                    results = process_batch(df)
                    df['is_fraudulent'] = [r['is_fraudulent'] for r in results]
                    df['risk_score'] = [r['risk_score'] for r in results]
                    df['confidence'] = [r['confidence'] for r in results]
                    df['recommendation'] = [r['recommendation'] for r in results]
                    st.session_state.batch_results = df
                st.rerun()
        
        except Exception as e:
            st.error(f"Error: {str(e)}")

def batch_results_page():
    if st.session_state.batch_results is None:
        st.info("No batch results yet. Upload and process a file first.")
        return
    
    results_df = st.session_state.batch_results
    
    st.markdown("## 📊 Analysis Results")
    
    total_transactions = len(results_df)
    fraudulent_count = (results_df['is_fraudulent'] == True).sum()
    legitimate_count = total_transactions - fraudulent_count
    fraud_percentage = (fraudulent_count / total_transactions * 100) if total_transactions > 0 else 0
    avg_risk_score = results_df['risk_score'].mean()
    avg_confidence = results_df['confidence'].mean()
    
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
    
    with stat_col1:
        st.markdown(f"""
            <div class='stats-box'>
                <h3 style='margin: 0; color: #2563eb;'>📊</h3>
                <p style='margin: 0.5rem 0 0 0; font-size: 13px; font-weight: 600; color: #374151;'>Total</p>
                <h2 style='margin: 0.5rem 0 0 0; color: #1f2937;'>{total_transactions}</h2>
            </div>
        """, unsafe_allow_html=True)
    
    with stat_col2:
        st.markdown(f"""
            <div class='stats-box'>
                <h3 style='margin: 0; color: #dc2626;'>⚠️</h3>
                <p style='margin: 0.5rem 0 0 0; font-size: 13px; font-weight: 600; color: #374151;'>Fraudulent</p>
                <h2 style='margin: 0.5rem 0 0 0; color: #1f2937;'>{fraudulent_count}</h2>
                <p style='margin: 0.3rem 0 0 0; font-size: 14px; color: #dc2626; font-weight: bold;'>{fraud_percentage:.1f}%</p>
            </div>
        """, unsafe_allow_html=True)
    
    with stat_col3:
        st.markdown(f"""
            <div class='stats-box'>
                <h3 style='margin: 0; color: #16a34a;'>✅</h3>
                <p style='margin: 0.5rem 0 0 0; font-size: 13px; font-weight: 600; color: #374151;'>Legitimate</p>
                <h2 style='margin: 0.5rem 0 0 0; color: #1f2937;'>{legitimate_count}</h2>
                <p style='margin: 0.3rem 0 0 0; font-size: 14px; color: #16a34a; font-weight: bold;'>{100-fraud_percentage:.1f}%</p>
            </div>
        """, unsafe_allow_html=True)
    
    with stat_col4:
        st.markdown(f"""
            <div class='stats-box'>
                <h3 style='margin: 0; color: #3b82f6;'>📈</h3>
                <p style='margin: 0.5rem 0 0 0; font-size: 13px; font-weight: 600; color: #374151;'>Avg Score</p>
                <h2 style='margin: 0.5rem 0 0 0; color: #1f2937;'>{avg_risk_score:.1f}</h2>
                <p style='margin: 0.3rem 0 0 0; font-size: 12px; color: #6b7280;'>/100</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 📈 Visual Analytics")
    
    viz_col1, viz_col2 = st.columns(2)
    with viz_col1:
        st.plotly_chart(create_pie_chart(fraudulent_count, legitimate_count), use_container_width=True)
    with viz_col2:
        st.plotly_chart(create_risk_score_histogram(results_df['risk_score']), use_container_width=True)
    
    viz_col3, viz_col4 = st.columns(2)
    with viz_col3:
        st.plotly_chart(create_status_bar_chart(results_df), use_container_width=True)
    with viz_col4:
        st.plotly_chart(create_confidence_scatter(results_df), use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 📋 Detailed Results")
    st.dataframe(results_df, use_container_width=True)
    
    csv_results = results_df.to_csv(index=False)
    st.download_button(label="⬇️ Download Results CSV", data=csv_results, file_name="fraud_detection_results.csv", mime="text/csv", use_container_width=True)
    
    st.success(f"✅ Processing Complete | Avg Confidence: {avg_confidence:.1f}%")

def settings_page():
    st.markdown("## ⚙️ Email Configuration Status")
    st.markdown("Email credentials are managed by the backend system.")
    
    if EMAIL_CONFIGURED:
        st.success("✅ Email service is configured and active")
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"📧 Sender Email: {SENDER_EMAIL}")
        with col2:
            st.info(f"📋 Recipients: {len(RECIPIENT_EMAILS)} configured")
        
        with st.expander("View Recipient Emails"):
            for email in RECIPIENT_EMAILS:
                st.text(email)
        
        st.markdown("---")
        st.markdown("### Environment Variables Required")
        st.code("""
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-app-password
RECIPIENT_EMAILS=recipient1@example.com,recipient2@example.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
        """, language="bash")
        
        st.info("""
        **Setup Instructions:**
        1. Enable 2-Step Verification in your Google Account
        2. Generate an App Password at https://myaccount.google.com/apppasswords
        3. Add these credentials to your `.env` file
        4. Restart the application
        """)
    else:
        st.warning("⚠️ Email service is not configured")
        st.markdown("### Setup Email Service")
        st.markdown("""
        To enable email alerts, configure your backend with these environment variables:
        
        **Required Variables:**
        - `SENDER_EMAIL`: Your Gmail address
        - `SENDER_PASSWORD`: Your Gmail App Password (not regular password)
        - `RECIPIENT_EMAILS`: Comma-separated list of recipient emails
        
        **Optional Variables:**
        - `SMTP_SERVER`: (default: smtp.gmail.com)
        - `SMTP_PORT`: (default: 465)
        
        **Setup Steps:**
        1. Go to https://myaccount.google.com
        2. Enable 2-Step Verification
        3. Generate an App Password at https://myaccount.google.com/apppasswords
        4. Create a `.env` file with your credentials
        5. Restart the application
        """)

def dashboard_page():
    st.markdown("## 📊 Dashboard")
    st.markdown("Select a feature from the navigation menu to get started.")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💳 Single Transaction", use_container_width=True, key='nav_single'):
            st.session_state.current_page = 'single'
            st.rerun()
    
    with col2:
        if st.button("📤 Batch Upload", use_container_width=True, key='nav_batch_upload'):
            st.session_state.current_page = 'batch_upload'
            st.rerun()
    
    with col3:
        if st.button("📊 Batch Results", use_container_width=True, key='nav_batch_results'):
            st.session_state.current_page = 'batch_results'
            st.rerun()
    
    st.markdown("---")
    
    if EMAIL_CONFIGURED:
        st.success("✅ Email alerts are enabled")
    else:
        st.warning("⚠️ Email alerts are not configured")
    
    st.info("Welcome to the Fraud Detection System. Use the navigation above to access different features.")

def main_app():
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
    
    with col1:
        if st.button("🏠 Dashboard", use_container_width=True, key='btn_dashboard'):
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    with col2:
        if st.button("💳 Single Transaction", use_container_width=True, key='btn_single'):
            st.session_state.current_page = 'single'
            st.rerun()
    
    with col3:
        if st.button("📤 Batch Upload", use_container_width=True, key='btn_batch_upload'):
            st.session_state.current_page = 'batch_upload'
            st.rerun()
    
    with col4:
        if st.button("📊 Batch Results", use_container_width=True, key='btn_batch_results'):
            st.session_state.current_page = 'batch_results'
            st.rerun()
    
    with col5:
        if st.button("⚙️ Settings", use_container_width=True, key='btn_settings'):
            st.session_state.current_page = 'settings'
            st.rerun()
    
    st.markdown("---")
    
    col_logout, _ = st.columns([1, 4])
    with col_logout:
        if st.button("🚪 Logout", use_container_width=True, key='btn_logout'):
            st.session_state.logged_in = False
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    st.markdown("---")
    
    if st.session_state.current_page == 'dashboard':
        dashboard_page()
    elif st.session_state.current_page == 'single':
        single_transaction_page()
    elif st.session_state.current_page == 'batch_upload':
        batch_upload_page()
    elif st.session_state.current_page == 'batch_results':
        batch_results_page()
    elif st.session_state.current_page == 'settings':
        settings_page()

if not st.session_state.logged_in:
    login_page()
else:
    main_app()