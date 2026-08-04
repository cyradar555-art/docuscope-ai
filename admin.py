import streamlit as st
import sqlite3

st.set_page_config(page_title="DocuScope Admin Panel", page_icon="🔐")

ADMIN_PASSWORD = "menim_gizli_sifrem123"

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if not st.session_state.admin_logged_in:
    st.subheader("🔐 Admin Girişi")
    password_input = st.text_input("Şifrəni daxil edin:", type="password")
    if st.button("Daxil ol"):
        if password_input == ADMIN_PASSWORD:
            st.session_state.admin_logged_in = True
            st.rerun()
        else:
            st.error("Yanlış şifrə!")
    st.stop()

st.title("🛠️ DocuScope AI - İdarəetmə Paneli")
st.write("Burada istifadəçilərin qeydiyyat tarixini görə və istədiyin vaxt onları aktiv/passiv edə bilərsən.")

# Bazaya qoşulma
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

# Cədvəli yaradırıq və əgər sütunlar çatmırsa avtomatik əlavə edirik
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        status TEXT,
        registration_date TEXT
    )
""")

# Təhlükəsizlik üçün sütunların olmasını yoxlayıb əlavə edirik
try:
    cursor.execute("ALTER TABLE users ADD COLUMN id INTEGER PRIMARY KEY AUTOINCREMENT")
except:
    pass
try:
    cursor.execute("ALTER TABLE users ADD COLUMN status TEXT")
except:
    pass
try:
    cursor.execute("ALTER TABLE users ADD COLUMN registration_date TEXT")
except:
    pass

conn.commit()


# İstifadəçiləri bazadan çəkirik
cursor.execute("SELECT id, email, status, registration_date FROM users")
users = cursor.fetchall()

st.subheader(f"Qeydiyyatdan keçən müştərilər ({len(users)})")

for user in users:
    user_id, email, status, reg_date = user
    
    col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
    with col1:
        st.write(f"📧 **{email}**")
    with col2:
        st.write(f"📅 {reg_date if reg_date else 'Tarix yoxdur'}")
    with col3:
        if status == "active":
            st.markdown("🟢 **Aktiv**")
        else:
            st.markdown("🔴 **Passiv**")
    with col4:
        if status == "active":
            if st.button("Passiv et", key=f"deactive_{user_id}"):
                cursor.execute("UPDATE users SET status = 'inactive' WHERE id = ?", (user_id,))
                conn.commit()
                st.rerun()
        else:
            if st.button("Aktiv et", key=f"active_{user_id}"):
                cursor.execute("UPDATE users SET status = 'active' WHERE id = ?", (user_id,))
                conn.commit()
                st.rerun()

if st.button("Çıxış et"):
    st.session_state.admin_logged_in = False
    st.rerun()