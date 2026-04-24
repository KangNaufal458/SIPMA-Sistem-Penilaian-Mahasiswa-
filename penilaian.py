import streamlit as st
import pandas as pd
import os
from nilai_db import *
from auth_db import * 

st.set_page_config(page_title="SIPMA (Sistem Informasi Penilaian Mahasiswa)", layout="wide")

if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)



# --- 3. LOGIKA RULE-BASED ---
def tentukan_grade(nilai):
    if nilai >= 85:
        return "A", "Istimewa", "green"
    elif nilai >= 75:
        return "B", "Sangat Baik", "blue"
    elif nilai >= 65:
        return "C", "Cukup", "orange"
    elif nilai >= 50:
        return "D", "Kurang", "gray"
    else:
        return "E", "Gagal", "red"

def main():
    # Inisialisasi Session State Login
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False

    if not st.session_state['logged_in']:
        # --- HALAMAN LOGIN / REGISTER (GERBANG DEPAN) ---
        _, center_col, _ = st.columns([1, 2, 1])
        with center_col:
            # --- PEMANGGILAN LOGO YANG BENAR ---
            # Pastikan nama file "SIPMA.png" sama persis (besar kecilnya)
            if os.path.exists("SIPMA.png"):
                st.image("SIPMA.png", width=150)
            
            st.title(" Login SIPMA")
            st.markdown("<p style='text-align: center; color: gray;'>Sistem Informasi Penilaian Mahasiswa</p>", unsafe_allow_html=True)
            
            tab1, tab2 = st.tabs(["Login", "Register"])
            with tab1:
                u = st.text_input("Username", key="login_u")
                p = st.text_input("Password", type='password', key="login_p")
                if st.button("Masuk", use_container_width=True):
                    res = login_user(u, p)
                    if res:
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = res[0]
                        st.session_state['role'] = res[2]
                        st.rerun()
                    else:
                        st.error("Username atau Password salah!")

            with tab2:
                new_u = st.text_input("Buat Username", key="reg_u")
                new_p = st.text_input("Buat Password", type='password', key="reg_p")
                role = st.selectbox("Daftar sebagai", ["User", "Admin"], key="reg_role")
                if st.button("Daftar Akun", use_container_width=True):
                    if add_userdata(new_u, new_p, role):
                        st.success("Akun berhasil dibuat! Silakan pindah ke tab Login.")
                    else:
                        st.warning("Username sudah terdaftar!")

    else:
        # --- HALAMAN UTAMA ---
        st.sidebar.success(f"Selamat Datang, {st.session_state['username']}")
        st.sidebar.info(f"Akses Anda: **{st.session_state['role']}**")
        
        if st.sidebar.button("Logout", use_container_width=True):
            st.session_state['logged_in'] = False
            st.rerun()

        st.title("🎓 SIPMA (Sistem Informasi Penilaian Mahasiswa)")

        # 1. LOGIKA HAK AKSES: HANYA ADMIN YANG BISA TAMBAH DATA
        if st.session_state['role'] == "Admin":
            with st.expander("Tambah Nilai Mahasiswa"):
                with st.form("form_nilai", clear_on_submit=True):
                    nama = st.text_input("Nama Mahasiswa")
                    nim = st.text_input("NIM")
                    c1, c2, c3 = st.columns(3)
                    tgs = c1.number_input("Tugas", 0, 100)
                    uts = c2.number_input("UTS", 0, 100)
                    uas = c3.number_input("UAS", 0, 100)
                    
                    if st.form_submit_button("Hitung & Simpan"):
                        n_akhir = (tgs * 0.3) + (uts * 0.3) + (uas * 0.4)
                        grade, ket, warna = tentukan_grade(n_akhir)
                        
                        if add_nilai(nama, nim, tgs, uts, uas, n_akhir, grade):
                            st.markdown(f"""
                                <div style="border-left: 10px solid {warna}; padding: 15px; background: white; border-radius: 5px; margin-bottom: 20px;">
                                    <h3 style="color:{warna}; margin:0;">Grade: {grade}</h3>
                                    <p>Mahasiswa <b>{nama}</b> dinyatakan <b>{ket}</b>.</p>
                                </div>
                            """, unsafe_allow_html=True)
                            st.success("Data berhasil disimpan!")
                        else:
                            st.error("Gagal! NIM mungkin sudah ada.")
        
        else:
            # Tampilan untuk Role USER (Mahasiswa)
            st.info("Anda login sebagai **User**. Anda hanya memiliki akses untuk melihat data nilai.")

        # 2. TAMPILAN DATA (SEMUA ROLE BISA LIHAT)
        st.subheader("Daftar Nilai Mahasiswa")
        data = view_nilai()
        if data:
            df = pd.DataFrame(data, columns=["Nama", "NIM", "Tugas", "UTS", "UAS", "Akhir", "Grade"])
            st.dataframe(df, use_container_width=True)
            
            # Tombol Download
            st.download_button(
                label=" Download Laporan (CSV)",
                data=df.to_csv(index=False).encode('utf-8'),
                file_name='laporan_nilai_mhs.csv',
                mime='text/csv',
            )
        else:
            st.write("Belum ada data nilai yang tersimpan.")

if __name__ == '__main__':
    main()