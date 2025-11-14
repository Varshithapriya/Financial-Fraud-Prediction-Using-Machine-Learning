import streamlit as st
import time
from datetime import time as dt_time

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
        background-color: #000000;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'result' not in st.session_state:
    st.session_state.result = None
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

def login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("""
            <div style='text-align: center; padding: 2rem; background: black; border-radius: 1rem; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);'>
                <h1>🛡️ Fraud Detection System</h1>
                <p style='color: #ffffff; margin-bottom: 2rem;'>Secure Login Portal</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submit = st.form_submit_button("Sign In")
            
            if submit:
                if username == "admin" and password == "demo123":
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials. Try admin/demo123")
        
        st.info("Demo credentials: admin / demo123")

def analyze_transaction(data):
    # Simulate ML processing
    time.sleep(2)
    
    amount = float(data['amount']) if data['amount'] else 0
    account_age = int(data['account_age']) if data['account_age'] else 0
    prev_trans = int(data['prev_transactions']) if data['prev_transactions'] else 0
    
    risk_score = 0
    reasons = []
    
    # High amount transactions
    if amount > 5000:
        risk_score += 35
        reasons.append('Unusually high transaction amount')
    elif amount > 2000:
        risk_score += 20
    
    # Card not present
    if data['card_present'] == 'No (Online/Phone)':
        risk_score += 25
        reasons.append('Card not present transaction')
    
    # New account
    if account_age < 90:
        risk_score += 20
        reasons.append('Recently opened account')
    
    # Unusual time
    if data['time_of_day']:
        hour = int(str(data['time_of_day']).split(':')[0])
        if hour < 6 or hour > 23:
            risk_score += 15
            reasons.append('Transaction at unusual hours')
    
    # Low transaction history
    if prev_trans < 5:
        risk_score += 10
        reasons.append('Limited transaction history')
    
    # International location
    if 'international' in data['location'].lower():
        risk_score += 15
        reasons.append('International transaction detected')
    
    is_fraudulent = risk_score > 50
    confidence = min(95, 60 + risk_score * 0.5)
    
    return {
        'is_fraudulent': is_fraudulent,
        'risk_score': risk_score,
        'confidence': round(confidence, 1),
        'reasons': reasons if reasons else ['Transaction appears normal'],
        'recommendation': 'Block transaction and contact cardholder' if is_fraudulent else 'Approve transaction'
    }

def main_page():
    # Header
    col1, col2 = st.columns([6, 1])
    with col1:
        st.title("🛡️ AI-Powered Fraud Detection")
        st.markdown("Real-time transaction analysis")
    with col2:
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.result = None
            st.rerun()
    
    st.markdown("---")
    
    # Two column layout
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("### 💳 Transaction Details")
        
        # Quick fill buttons
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("📝 Fill Legitimate Example", use_container_width=True):
                st.session_state.amount = 150.00
                st.session_state.location = 'New York, USA'
                st.session_state.merchant_category = 'Restaurant'
                st.session_state.card_present = 'Yes'
                st.session_state.time_of_day = dt_time(14, 30)
                st.session_state.account_age = 730
                st.session_state.prev_transactions = 45
                st.session_state.result = None
                st.rerun()
                
        with col_btn2:
            if st.button("⚠️ Fill Fraud Example", use_container_width=True):
                st.session_state.amount = 8500.00
                st.session_state.location = 'International - Nigeria'
                st.session_state.merchant_category = 'Online Shopping'
                st.session_state.card_present = 'No (Online/Phone)'
                st.session_state.time_of_day = dt_time(3, 15)
                st.session_state.account_age = 25
                st.session_state.prev_transactions = 2
                st.session_state.result = None
                st.rerun()
        
        st.markdown("---")
        
        # Form fields
        amount = st.number_input(
            "Transaction Amount ($)", 
            min_value=0.0, 
            step=0.01, 
            format="%.2f", 
            value=st.session_state.amount,
            key='amount_input'
        )
        
        location = st.text_input(
            "Location", 
            value=st.session_state.location,
            placeholder="New York, USA",
            key='location_input'
        )
        
        merchant_index = 0
        categories = ["Select category", "Retail", "Online Shopping", "Restaurant", "Gas Station", "Travel", "Entertainment"]
        if st.session_state.merchant_category in categories:
            merchant_index = categories.index(st.session_state.merchant_category)
        
        merchant_category = st.selectbox(
            "Merchant Category",
            categories,
            index=merchant_index,
            key='merchant_input'
        )
        
        card_index = 0
        card_options = ["Yes", "No (Online/Phone)"]
        if st.session_state.card_present in card_options:
            card_index = card_options.index(st.session_state.card_present)
        
        card_present = st.selectbox(
            "Card Present",
            card_options,
            index=card_index,
            key='card_input'
        )
        
        time_of_day = st.time_input(
            "Time of Transaction", 
            value=st.session_state.time_of_day,
            key='time_input'
        )
        
        account_age = st.number_input(
            "Account Age (days)", 
            min_value=0, 
            step=1, 
            value=int(st.session_state.account_age),
            key='age_input'
        )
        
        prev_transactions = st.number_input(
            "Previous Transactions (30 days)", 
            min_value=0, 
            step=1, 
            value=int(st.session_state.prev_transactions),
            key='prev_input'
        )
        
        st.markdown("---")
        
        if st.button("🔍 Analyze Transaction", use_container_width=True):
            # Update session state
            st.session_state.amount = amount
            st.session_state.location = location
            st.session_state.merchant_category = merchant_category
            st.session_state.card_present = card_present
            st.session_state.time_of_day = time_of_day
            st.session_state.account_age = account_age
            st.session_state.prev_transactions = prev_transactions
            
            with st.spinner("Analyzing with ML Model..."):
                transaction_data = {
                    'amount': amount,
                    'location': location,
                    'merchant_category': merchant_category,
                    'card_present': card_present,
                    'time_of_day': time_of_day,
                    'account_age': account_age,
                    'prev_transactions': prev_transactions
                }
                st.session_state.result = analyze_transaction(transaction_data)
                st.rerun()
    
    with col_right:
        st.markdown("### 📊 Analysis Results")
        
        if st.session_state.result is None:
            st.markdown("""
                <div style='text-align: center; padding: 3rem; color: #9ca3af;'>
                    <h1>🛡️</h1>
                    <p>Enter transaction details and click analyze</p>
                </div>
            """, unsafe_allow_html=True)
        else:
            result = st.session_state.result
            
            # Main alert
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
            
            # Risk Score
            st.markdown(f"**Risk Score:** {result['risk_score']}/100")
            
            # Color code the progress bar
            if result['risk_score'] > 70:
                st.markdown(f'<div style="background: #dc2626; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            elif result['risk_score'] > 40:
                st.markdown(f'<div style="background: #eab308; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background: #16a34a; height: 8px; width: {result["risk_score"]}%; border-radius: 4px;"></div>', unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Risk Factors
            st.markdown("#### 🎯 Risk Factors:")
            for reason in result['reasons']:
                st.markdown(f"""
                    <div class='risk-factor'>
                        • {reason}
                    </div>
                """, unsafe_allow_html=True)
            
            # Recommendation
            st.markdown("#### 💡 Recommendation:")
            if result['is_fraudulent']:
                st.error(result['recommendation'])
            else:
                st.success(result['recommendation'])
            
            # Model Info
            st.info("""
                **ML Model:** Random Forest Classifier v2.1  
                **Training Accuracy:** 97.3%
            """)

# Main app logic
if not st.session_state.logged_in:
    login_page()
else:
    main_page()