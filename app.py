import os
import streamlit as st
from groq import Groq
import PyPDF2
import sqlite3
from datetime import datetime

# Render və yerli mühit üçün açarı oxumaq
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    try:
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except:
        GROQ_API_KEY = ""

client = Groq(api_key=GROQ_API_KEY)
GUMROAD_URL = "https://dlinurlan.gumroad.com/l/DocuScopeAIPro"

# --- BRAUZER YADDAŞI (SƏHİFƏ YENİLƏNƏNDƏ GMAIL-İN İTMƏMƏSİ ÜÇÜN) ---
# Əgər əvvəlcədən URL-də və ya yaddaşda email qalıbsa, onu avtomatik oxuyuruq
if "user_email" not in st.session_state:
    # Brauzerin yaddaşından (query params) emaili yoxlayırıq
    saved_email = st.query_params.get("email", "")
    st.session_state.user_email = saved_email

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_chat_index" not in st.session_state:
    st.session_state.current_chat_index = None

# --- GİRİŞ EKRANI (Əgər email hələ yoxdursa) ---
if not st.session_state.user_email:
    st.markdown("<h2 style='text-align: center;'>DocuScope AI Workspace</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Please enter your email to access your workspace.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        email_input = st.text_input("Email Address:")
        if st.button("Access Workspace", use_container_width=True):
            if email_input and "@" in email_input and "." in email_input:
                st.session_state.user_email = email_input
                
                # Emaili brauzerin yaddaşına yazırıq ki, səhifə yenilənəndə silinməsin
                st.query_params["email"] = email_input
                
                # --- BAZAYA QEYD EDİRİK (Həmişə avtomatik "active" olur) ---
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn = sqlite3.connect("users.db", check_same_thread=False)
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        INSERT OR IGNORE INTO users (email, status, registration_date) 
                        VALUES (?, ?, ?)
                    """, (email_input, "active", current_time))
                    conn.commit()
                except Exception as e:
                    print("Xəta:", e)
                finally:
                    conn.close()
                
                st.rerun()
            else:
                st.error("Please enter a valid email address (e.g., name@gmail.com).")
    st.stop()

# --- GİRİŞ EKRANI (ƏGƏR GMAIL YAZMAYIBSA) ---
if not st.session_state.user_email:
    st.markdown("<h2 style='text-align: center;'>DocuScope AI Workspace</h2>", unsafe_allow_html=True)
    import sqlite3

# --- BAZAYA QOŞULMA VƏ CƏDVƏL YARATMA ---
def init_db():
    conn = sqlite3.connect("users.db", check_same_thread=False)
    cursor = conn.cursor()
    
    # Cədvəl yoxdursa yaradırıq
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            status TEXT,
            registration_date TEXT
        )
    """)
    
    # Əgər köhnə bazadırsa və sütunlar çatmırsa, avtomatik əlavə edirik
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN status TEXT")
    except:
        pass
        
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN registration_date TEXT")
    except:
        pass
        
    conn.commit()
    conn.close()

init_db()

# --- SESSİYA VƏ BRAUZER YADDAŞI ---
if "user_email" not in st.session_state:
    saved_email = st.query_params.get("email", "")
    st.session_state.user_email = saved_email

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_chat_index" not in st.session_state:
    st.session_state.current_chat_index = None

# --- GİRİŞ EKRANI ---
if not st.session_state.user_email:
    st.markdown("<h2 style='text-align: center;'>DocuScope AI Workspace</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Please enter your email to access your workspace.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        email_input = st.text_input("Email Address:")
        if st.button("Access Workspace", use_container_width=True):
            if email_input and "@" in email_input and "." in email_input:
                st.session_state.user_email = email_input
                st.query_params["email"] = email_input
                
                # BAZAYA QEYD EDİRİK (Həmişə avtomatik "active" olur)
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn = sqlite3.connect("users.db", check_same_thread=False)
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        INSERT OR IGNORE INTO users (email, status, registration_date) 
                        VALUES (?, ?, ?)
                    """, (email_input, "active", current_time))
                    conn.commit()
                except Exception as e:
                    print("Xəta:", e)
                finally:
                    conn.close()
                
                st.rerun()
            else:
                st.error("Please enter a valid email address (e.g., name@gmail.com).")
    st.stop()

# --- ADMIN PANELİ VƏ STATUS YOXLAMASI ---
if st.session_state.get("user_email"):
    # Əgər daxil olan email sənin admin emailindirsə
    if st.session_state.user_email == "nurlanmmm554@gmail.com": # <-- Buraya öz admin emailini yaz
        st.sidebar.divider()
        st.sidebar.subheader("🔒 Admin İdarəetməsi")
        admin_menu = st.sidebar.radio("Naviqasiya", ["Əsas Sayt", "Admin Panel"])
        
        if admin_menu == "Admin Panel":
            st.title("DocuScope AI - Admin Paneli")
            st.write("Burada qeydiyyatdan keçən müştəriləri görə və statuslarını dəyişə bilərsən.")
            
            conn = sqlite3.connect("users.db", check_same_thread=False)
            cursor = conn.cursor()
            cursor.execute("SELECT id, email, status, registration_date FROM users")
            users = cursor.fetchall()
            conn.close()
            
            st.subheader(f"Qeydiyyatdan keçən müştərilər ({len(users)})")
            
            for u in users:
                user_id, u_email, u_status, u_reg_date = u
                col1, col2, col3 = st.columns([3, 2, 2])
                with col1:
                    st.write(f"**{u_email}**")
                    st.caption(f"Tarix: {u_reg_date}")
                with col2:
                    st.write(f"Status: {u_status}")
                with col3:
                    if u_status == "active":
                        if st.button("Passiv et", key=f"pass_{user_id}"):
                            conn = sqlite3.connect("users.db", check_same_thread=False)
                            cursor = conn.cursor()
                            cursor.execute("UPDATE users SET status = 'inactive' WHERE id = ?", (user_id,))
                            conn.commit()
                            conn.close()
                            st.rerun()
                    else:
                        if st.button("Aktiv et", key=f"act_{user_id}"):
                            conn = sqlite3.connect("users.db", check_same_thread=False)
                            cursor = conn.cursor()
                            cursor.execute("UPDATE users SET status = 'active' WHERE id = ?", (user_id,))
                            conn.commit()
                            conn.close()
                            st.rerun()
            st.stop() # Admin paneldədirsə əsas sayt işləməsin

    # Adi istifadəçilər üçün status yoxlaması
    conn = sqlite3.connect("users.db", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM users WHERE email = ?", (st.session_state.user_email,))
    user_row = cursor.fetchone()
    conn.close()

    if user_row and user_row[0] == "inactive":
        st.markdown(f"""
        <div style='background-color: #ffe6e6; padding: 25px; border-radius: 10px; border-left: 6px solid #ff4b4b; text-align: center;'>
            <h3 style='color: #d9534f; margin-bottom: 15px;'>⚠️ Sizin hesabınız passivləşdirilib</h3>
            <p style='font-size: 16px; color: #333;'>
                Xidmətdən istifadəyə davam etmək üçün aylıq <b>29 dollar</b> ödəniş etməlisiniz.
            </p>
            <p style='font-size: 16px; color: #333;'>
                Ödəniş və suallarınız üçün komandamızla əlaqə saxlayın: <br><br>
                <a href='mailto:mmmdlinurlan339@gmail.com' style='background-color: #ff4b4b; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; font-weight: bold;'>Komanda ilə Əlaqə Saxlayın</a>
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()
# --- GİRİŞ EKRANI (Əgər email hələ yazılmayıbsa) ---
if not st.session_state.user_email:
    st.markdown("<h2 style='text-align: center;'>DocuScope AI Workspace</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Please enter your email to access your workspace.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        email_input = st.text_input("Email Address:")
        if st.button("Access Workspace", use_container_width=True):
            if email_input and "@" in email_input and "." in email_input:
                st.session_state.user_email = email_input
                
                # --- BAZAYA QEYD EDİRİK (Həmişə avtomatik "active" olur) ---
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn = sqlite3.connect("users.db", check_same_thread=False)
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        INSERT OR IGNORE INTO users (email, status, registration_date) 
                        VALUES (?, ?, ?)
                    """, (email_input, "active", current_time))
                    conn.commit()
                except Exception as e:
                    print("Xəta:", e)
                finally:
                    conn.close()
                
                st.rerun()
            else:
                st.error("Please enter a valid email address (e.g., name@gmail.com).")
    st.stop()

# --- İSTİFADƏÇİNİN STATUSUNU BAZADAN YOXLAYIRIQ ---
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("SELECT status FROM users WHERE email = ?", (st.session_state.user_email,))
user_record = cursor.fetchone()
conn.close()


user_status = user_record[0] if user_record else "active"

# Əgər sən admin paneldən onu "inactive" (passiv) etmisənsə, onda bloklanacaq:
if user_status == "inactive":
    st.warning(f"⚠️ *{st.session_state.user_email}* - Hesabınız müvəqqəti olaraq dayandırılıb.")
    st.info("Zəhmət olmasa administratorla əlaqə saxlayın.")
    
    if st.button("Başqa email ilə daxil ol"):
        st.session_state.user_email = ""
        st.rerun()
    st.stop()
# --- SOL PANEL (SİDEBAR) ---
with st.sidebar:
    st.title("DocuScope AI")
    st.markdown(f"**Account:** {st.session_state.user_email}")
    st.markdown("**Status:** <span style='color:green; font-weight:bold;'>Active</span>", unsafe_allow_html=True)
    st.markdown("""
    <div style='background-color:#262730; padding:10px; border-radius:6px; border-left:4px solid #ff4b4b; margin-top:10px;'>
        <p style='font-size:13px; color:#f0f2f6; margin:0;'>
            ⚠️ <b>Note:</b> If you want your account to remain active each month, please make your payment in the <b>Pricing</b> section.
        </p>
    </div>
    """, unsafe_allow_html=True)   
    st.markdown("---")
    st.subheader("Document History")
    
    if st.button("New Analysis", use_container_width=True):
        st.session_state.current_chat_index = None
        st.rerun()
        
    for i, chat in enumerate(st.session_state.chat_history):
        if st.button(f"{chat['title']}", key=f"chat_{i}", use_container_width=True):
            st.session_state.current_chat_index = i
            st.rerun()

    st.markdown("---")
    
    # --- ÇIXIŞ ET DÜYMƏSİ (ƏN ALTDA) ---
    if st.button("Log out", use_container_width=True):
        st.session_state.user_email = ""
        # Brauzer yaddaşındakı emaili təmizləyirik
        if "email" in st.query_params:
            del st.query_params["email"]
        st.rerun()

# --- ƏSAS EKRAN (BÖLMƏLƏR) ---
tab1, tab2, tab3, tab4 = st.tabs([
    "AI Analysis", 
    "Pricing", 
    "About & Support", 
    "How It Works"
])

# --- BÖLÜM 1: AI TƏHLİL ---
with tab1:
    st.header("Contract & Document Intelligence")
    st.info("💡 **DocuScope AI** is fully unlocked and ready for unlimited document analysis.")

    if st.session_state.current_chat_index is None:
        uploaded_file = st.file_uploader("Upload PDF Document", type=["pdf"])
        
        if uploaded_file is not None:
            if st.button("Run Analysis"):
                with st.spinner("Processing document securely with Groq AI..."):
                    try:
                        reader = PyPDF2.PdfReader(uploaded_file)
                        text = ""
                        for page in reader.pages:
                            text += page.extract_text()
                        
                        completion = client.chat.completions.create(
                            model="llama-3.3-70b-versatile",
                            messages=[
                                {
                                    "role": "system", 
                                    "content": "You are an expert senior legal counsel. Analyze the provided contract professionally. Highlight hidden risks, unfavorable clauses, payment conditions, and critical details using clear structure."
                                },
                                {
                                    "role": "user", 
                                    "content": f"Analyze this contract thoroughly: {text[:12000]}"
                                }
                            ],
                            temperature=0.3,
                            max_tokens=2500
                        )
                        
                        analysis_result = completion.choices[0].message.content
                        
                        new_chat = {
                            "title": uploaded_file.name[:25],
                            "full_text": text,
                            "messages": [
                                {"role": "assistant", "content": analysis_result}
                            ]
                        }
                        st.session_state.chat_history.append(new_chat)
                        st.session_state.current_chat_index = len(st.session_state.chat_history) - 1
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"An error occurred during processing: {e}")
    else:
        active_chat = st.session_state.chat_history[st.session_state.current_chat_index]
        
        st.success(f"Active Document: {active_chat['title']}")
        
        for msg in active_chat["messages"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
        user_question = st.chat_input("Ask a follow-up question regarding this document...")
        if user_question:
            active_chat["messages"].append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)
                
            with st.spinner("Generating response..."):
                try:
                    chat_context = f"Document content: {active_chat['full_text'][:8000]}\n\nQuestion: {user_question}"
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": "You are a legal AI assistant. Answer user questions strictly based on the provided document context."},
                            {"role": "user", "content": chat_context}
                        ],
                        temperature=0.3
                    )
                    ai_answer = response.choices[0].message.content
                    active_chat["messages"].append({"role": "assistant", "content": ai_answer})
                    with st.chat_message("assistant"):
                        st.markdown(ai_answer)
                except Exception as e:
                    st.error(f"Error: {e}")

# --- BÖLÜM 2: PRICING ---
with tab2:
    st.header("Subscription Pricing")
    st.write("Support plan for professionals and businesses who wish to contribute.")
    
    st.markdown("""
    ### Pro Plan (Support)
    * **Price:** $29.99 / month
    * **Features:**
      * Unlimited AI document and contract analyses
      * Advanced risk detection & clause breakdown
      * Interactive document follow-up chat
      * Priority system access and support
    """)
    
    st.markdown(f"""
    <a href="{GUMROAD_URL}" target="_blank">
        <button style="background-color:#111; color:#fff; padding:12px 24px; border:none; border-radius:4px; font-weight:600; cursor:pointer; width:100%;">
            Support / Subscribe ($29.99/mo)
        </button>
    </a>
    """, unsafe_allow_html=True)

# --- BÖLÜM 3: ABOUT & SUPPORT ---
with tab3:
    st.header("📖 About DocuScope AI & Comprehensive Support Guide")
    st.markdown("""
# Welcome to DocuScope AI

DocuScope AI is a state-of-the-art, AI-powered legal document and contract analysis platform designed to help individuals, freelancers, startups, small businesses, and corporate legal teams review complex agreements quickly, accurately, and with absolute confidence.

Legal agreements, employment contracts, non-disclosure agreements (NDAs), and business policies are frequently filled with complicated legal jargon, hidden obligations, and critical clauses that can easily be overlooked without meticulous manual review. Reading lengthy documents manually can take hours or even days, often resulting in missed risks or misunderstood terms.

DocuScope AI transforms this entire process. By leveraging advanced artificial intelligence, our platform reads your uploaded PDF document in seconds and generates a structured, comprehensive, and professional legal analysis report. 

---

# ⚠️ Important Notice Regarding Subscription & Account Activation

To maintain continuous, uninterrupted access to DocuScope AI and ensure your account remains fully active, a subscription is required. 

* **Monthly Subscription Fee:** **$29.99 / month**
* **How to Keep Your Account Active:** If you wish to keep your workspace, history, and unlimited document analysis features fully active every month, please make sure to complete your payment securely through our **Pricing** section. 
* **Seamless Access:** Once your monthly support or subscription is completed, your account status will remain fully active, allowing you to process endless contracts without any limitations.

---

# 🚀 Core Features & What DocuScope AI Can Do

Our intelligent AI engine evaluates every single page of your uploaded document to provide deep legal visibility. DocuScope AI can:

• Thoroughly read and parse lengthy PDF contracts.
• Unpack and translate difficult legal terminology into plain, understandable language.
• Detect hidden legal risks, unfavorable clauses, and unusual liabilities.
• Review precise payment obligations, due dates, and financial terms.
• Identify automatic renewal conditions and lock-in periods.
• Analyze strict termination clauses and potential penalties.
• Inspect confidentiality, non-compete, and intellectual property clauses.
• Outline missing protections that could benefit your side of the agreement.
• Generate executive summaries highlighting the most vital parts of the document.
• Provide an interactive chat assistant to let you ask follow-up questions about the specific contract.

---

# 📄 Supported Document Categories

DocuScope AI is optimized to handle a wide variety of professional documents, including:

• Employment Contracts
• Freelance & Independent Contractor Agreements
• Service Level Agreements (SLAs)
• Commercial Business Contracts
• Partnership & Joint Venture Agreements
• Non-Disclosure Agreements (NDAs)
• Real Estate Lease & Rental Contracts
• Vendor & Supplier Agreements
• Purchase Orders & Sales Contracts
• Consulting Agreements
• Corporate Bylaws & Policy Documents
• Legal Notices & Letters

---

# 🔒 Privacy, Security & Data Protection

Protecting your confidential business and legal data is our highest priority. We implement robust safeguards to ensure complete confidentiality:

✅ **Encrypted Processing:** All documents are processed securely via encrypted channels.
✅ **Zero Data Sharing:** Your uploaded files are never shared with unauthorized third parties.
✅ **No Public Training:** Your private contracts are strictly kept within your session and are **never** used to train public AI models.
✅ **Complete Control:** You retain full ownership and privacy over your data at all times.

---

# 🌍 Our Vision & Mission

Navigating the legal landscape should not require an expensive law degree or hours of exhausting reading. While DocuScope AI does not replace a licensed attorney, it serves as an ultra-fast, highly reliable intelligent assistant that empowers you to understand what you are signing before putting pen to paper. 

Our mission is to bridge the gap between complex legal terminology and everyday clarity through modern artificial intelligence.

---

# 💬 Customer Support & Assistance

If you ever encounter technical issues, have billing inquiries, want to request new features, or need assistance keeping your account active, our support team is ready to help.

📧 **Official Support Email:** mmmdlinurlan339@gmail.com  
⏰ **Response Time:** Our team typically responds within 24 business hours.

---

# ❓ Frequently Asked Questions (FAQ)

### 1. How do I keep my account active?
To keep your account active and enjoy uninterrupted document analysis, please visit the **Pricing** tab and complete the monthly subscription of **$29.99 / month**.

### 2. Can I upload multiple documents?
Yes! With your active account, you can upload and analyze multiple PDF documents and easily switch between them using your Document History sidebar.

### 3. Are my uploaded files secure?
Absolutely. Your files are encrypted during processing and are kept strictly private. They are never used to train public AI systems.

### 4. Does DocuScope AI replace a real lawyer?
No. DocuScope AI is an advanced AI assistant designed to help you analyze and understand contracts quickly. It does not constitute official legal advice. For major corporate or legal decisions, always consult a qualified attorney.

---

Thank you for choosing **DocuScope AI** — your smart partner for modern contract intelligence.
""")

# --- BÖLÜM 4: HOW IT WORKS ---
with tab4:
    st.header("📚 How It Works & Complete Platform Documentation")
    st.markdown("""
# Welcome to the Ultimate Guide & Platform Documentation

Welcome to the ultimate guide and technical manual for **DocuScope AI**. This comprehensive documentation walks you through every single step of how our AI-powered legal document and contract intelligence platform operates, ensuring you can review, analyze, and manage contracts like an expert.

---

# 1. Introduction to DocuScope AI Workflow

DocuScope AI is engineered to bridge the gap between complex legal jargon and everyday understanding. Contracts, terms of service, non-disclosure agreements (NDAs), and corporate HR policies often contain hidden clauses, strict obligations, and unfavorable terms that require hours of careful reading. 

Our platform automates this workflow entirely:
* **Instant Processing:** Upload a legal document in PDF format, and receive structured feedback within seconds.
* **Deep Analysis:** The system reads every line, parses clauses, highlights risks, and breaks down financial commitments.
* **Interactive Chat:** Ask follow-up questions directly to the document to clarify specific sections.

---

# 2. Getting Started & User Access

Using DocuScope AI requires no technical or legal background. 

1. **Email Authentication:** When you first open the application, you enter your email address to establish a secure personal workspace. This workspace securely tracks your document history and ongoing analyses.
2. **Persistent Session:** Once logged in, your session remains active, allowing you to return to your workspace without repeatedly entering your credentials.
3. **Workspace Sidebar:** The sidebar organizes your journey, featuring a **New Analysis** button and a full history of all previously uploaded documents, allowing you to switch between different contracts seamlessly.

---

# 3. Step-by-Step Guide: How to Analyze a Document

To get the most out of DocuScope AI, follow these simple steps inside the **AI Analysis** tab:

### Step A: Upload Your PDF Document
* Navigate to the **AI Analysis** tab.
* Drag and drop your target file into the secure uploader or click **Browse files**.
* The platform supports standard PDF documents of varying lengths—from short freelance agreements to massive corporate handbooks.

### Step B: Run the AI Engine
* Click the **Run Analysis** button.
* Behind the scenes, the system extracts the text securely and routes it through high-performance language models optimized for legal reasoning.

### Step C: Review the Structured Output
Within seconds, the platform displays a comprehensive legal breakdown containing:
* **Executive Summary:** A clear overview of what the agreement entails.
* **Risk Assessment:** Highlighting potential red flags, traps, or one-sided clauses.
* **Financial Obligations:** Clear mapping of payment terms, schedules, and hidden fees.
* **Termination & Renewal:** Detailing how and when the contract can be canceled or if it auto-renews.

### Step D: Engage in Interactive Document Chat
* After the initial report is generated, a chat box appears at the bottom.
* You can ask targeted questions such as: *"What happens if I terminate this contract early?"* or *"Explain the liability clause in simple terms."*
* The AI responds strictly based on the context of your uploaded document.

---

# 4. Subscription & Account Continuity ($29.99/mo)

DocuScope AI operates on a professional, sustainable service model designed to give you continuous legal clarity.

* **Account Status & Activation:** Your sidebar displays your current account status. To ensure your workspace remains fully active and operational every month, users maintain their subscription via our pricing model.
* **Pricing Integration:** If you wish to keep your account active for uninterrupted workflow, unlimited analyses, and priority support, you can complete your monthly support tier of **$29.99 / month** directly through the **Pricing** tab.
* **Seamless Experience:** Active accounts enjoy full, unrestricted access to all platform features, historical archives, and rapid processing queues.

---

# 5. Security, Privacy & Data Integrity

We understand that legal documents and business contracts are strictly confidential. DocuScope AI implements enterprise-grade privacy safeguards:

* **Encrypted Transmission:** All documents travel through securely encrypted communication channels.
* **Zero Data Retention for Training:** Your uploaded files are **never** used to train public artificial intelligence models.
* **Strict Confidentiality:** Your contracts remain private to your workspace account and are completely protected against unauthorized external exposure.

---

# 6. Best Practices for Optimal Results

To achieve the highest precision and most accurate analysis from DocuScope AI, keep these recommendations in mind:
* **Use Clean PDFs:** Ensure your uploaded PDF files have selectable text rather than low-resolution, blurry image scans.
* **Complete Documents:** Upload the full contract to ensure the AI doesn't miss cross-referenced clauses located in later pages.
* **Targeted Questioning:** Use follow-up chat prompts to drill down into specific legal sections that concern you most.

---

# 7. Customer Support & Assistance

If you ever need technical assistance, have questions regarding your account status, or wish to share feedback, our team is always ready to assist:

* **Support Email:** `mmmdlinurlan339@gmail.com`
* **Response Window:** Our support team reviews and responds to inquiries within 24 business hours.

---

Thank you for trusting **DocuScope AI** as your daily partner for smart contract intelligence and legal document analysis.
""")
