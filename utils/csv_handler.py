# =============================================
# FILE: utils/csv_handler.py
# FUNGSI: Menggantikan database MySQL dengan file CSV
# =============================================

import os
import pandas as pd
from datetime import datetime

# Folder tempat menyimpan file CSV
DATA_FOLDER = 'data'

# Daftar file CSV yang digunakan
CSV_FILES = {
    'siswa': 'siswa.csv',
    'jurusan': 'jurusan.csv',
    'kriteria': 'kriteria.csv',
    'nilai_siswa': 'nilai_siswa.csv',
    'profile_ideal': 'profile_ideal.csv',
    'hasil': 'hasil.csv'
}

# ================== INISIALISASI FOLDER DAN FILE ==================

def init_data_folder():
    """Membuat folder data jika belum ada"""
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)
        print(f"Folder '{DATA_FOLDER}' berhasil dibuat")

def init_csv_files():
    """Membuat file CSV default jika belum ada"""
    
    # File siswa.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['siswa'])):
        df = pd.DataFrame(columns=['id_siswa', 'nisn', 'nama_siswa', 'minat'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['siswa']), index=False)
        # Data contoh
        contoh_data = [
            [1, '001', 'Naiyla', 'AKN'],
            [2, '002', 'Serly', 'MM'],
            [3, '003', 'Ela', 'RPL'],
            [4, '004', 'Nia', 'TKJ'],
            [5, '005', 'Diva', 'MM']
        ]
        for data in contoh_data:
            insert_data('siswa', {
                'id_siswa': data[0],
                'nisn': data[1],
                'nama_siswa': data[2],
                'minat': data[3]
            })
    
    # File jurusan.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['jurusan'])):
        df = pd.DataFrame(columns=['id_jurusan', 'kode_jurusan', 'nama_jurusan', 'kuota'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['jurusan']), index=False)
        contoh_data = [
            [1, 'TKJ', 'Teknik Komputer Jaringan', 2],
            [2, 'RPL', 'Rekayasa Perangkat Lunak', 2],
            [3, 'MM', 'Multimedia', 1],
            [4, 'AKN', 'Akuntansi', 1]
        ]
        for data in contoh_data:
            insert_data('jurusan', {
                'id_jurusan': data[0],
                'kode_jurusan': data[1],
                'nama_jurusan': data[2],
                'kuota': data[3]
            })
    
    # File kriteria.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['kriteria'])):
        df = pd.DataFrame(columns=['id_kriteria', 'kode_kriteria', 'nama_kriteria', 'bobot', 'jenis'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['kriteria']), index=False)
        contoh_data = [
            [1, 'C1', 'Nilai Matematika', 20, 'benefit'],
            [2, 'C2', 'Nilai Bahasa Inggris', 20, 'benefit'],
            [3, 'C3', 'Nilai TIK', 20, 'benefit'],
            [4, 'C4', 'Nilai Seni/Desain', 15, 'benefit'],
            [5, 'C5', 'Minat Siswa (skala 1-5)', 15, 'benefit'],
            [6, 'C6', 'Tes Bakat (skala 1-5)', 10, 'benefit']
        ]
        for data in contoh_data:
            insert_data('kriteria', {
                'id_kriteria': data[0],
                'kode_kriteria': data[1],
                'nama_kriteria': data[2],
                'bobot': data[3],
                'jenis': data[4]
            })
    
    # File nilai_siswa.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['nilai_siswa'])):
        df = pd.DataFrame(columns=['id_nilai', 'id_siswa', 'id_kriteria', 'nilai'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['nilai_siswa']), index=False)
        contoh_data = [
            # Naiyla (id_siswa=1)
            [1, 1, 1, 80], [2, 1, 2, 75], [3, 1, 3, 90], [4, 1, 4, 70], [5, 1, 5, 4], [6, 1, 6, 4],
            # Serly (id_siswa=2)
            [7, 2, 1, 70], [8, 2, 2, 80], [9, 2, 3, 75], [10, 2, 4, 85], [11, 2, 5, 3], [12, 2, 6, 5],
            # Ela (id_siswa=3)
            [13, 3, 1, 85], [14, 3, 2, 70], [15, 3, 3, 80], [16, 3, 4, 90], [17, 3, 5, 5], [18, 3, 6, 4],
            # Nia (id_siswa=4)
            [19, 4, 1, 75], [20, 4, 2, 85], [21, 4, 3, 70], [22, 4, 4, 65], [23, 4, 5, 4], [24, 4, 6, 3],
            # Diva (id_siswa=5)
            [25, 5, 1, 65], [26, 5, 2, 90], [27, 5, 3, 85], [28, 5, 4, 75], [29, 5, 5, 5], [30, 5, 6, 5]
        ]
        for data in contoh_data:
            insert_data('nilai_siswa', {
                'id_nilai': data[0],
                'id_siswa': data[1],
                'id_kriteria': data[2],
                'nilai': data[3]
            })
    
    # File profile_ideal.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['profile_ideal'])):
        df = pd.DataFrame(columns=['id_profile', 'id_jurusan', 'id_kriteria', 'nilai_target'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['profile_ideal']), index=False)
        contoh_data = [
            # TKJ (id_jurusan=1)
            [1, 1, 1, 7], [2, 1, 2, 6], [3, 1, 3, 9], [4, 1, 4, 5], [5, 1, 5, 7], [6, 1, 6, 7],
            # RPL (id_jurusan=2)
            [7, 2, 1, 8], [8, 2, 2, 6], [9, 2, 3, 9], [10, 2, 4, 5], [11, 2, 5, 8], [12, 2, 6, 8],
            # Multimedia (id_jurusan=3)
            [13, 3, 1, 6], [14, 3, 2, 6], [15, 3, 3, 7], [16, 3, 4, 9], [17, 3, 5, 8], [18, 3, 6, 7],
            # Akuntansi (id_jurusan=4)
            [19, 4, 1, 8], [20, 4, 2, 8], [21, 4, 3, 6], [22, 4, 4, 5], [23, 4, 5, 6], [24, 4, 6, 6]
        ]
        for data in contoh_data:
            insert_data('profile_ideal', {
                'id_profile': data[0],
                'id_jurusan': data[1],
                'id_kriteria': data[2],
                'nilai_target': data[3]
            })
    
    # File hasil.csv
    if not os.path.exists(os.path.join(DATA_FOLDER, CSV_FILES['hasil'])):
        df = pd.DataFrame(columns=['id_hasil', 'id_siswa', 'id_jurusan', 'nilai_saw', 'nilai_smart', 'nilai_pm'])
        df.to_csv(os.path.join(DATA_FOLDER, CSV_FILES['hasil']), index=False)


# ================== FUNGSI BACA DATA ==================

def get_all_data(table_name):
    """Membaca semua data dari file CSV"""
    file_path = os.path.join(DATA_FOLDER, CSV_FILES[table_name])
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        return df.to_dict('records')
    return []

def get_one_data(table_name, column, value):
    """Membaca satu data berdasarkan kolom tertentu"""
    data = get_all_data(table_name)
    for row in data:
        if str(row.get(column)) == str(value):
            return row
    return None

def get_data_where(table_name, conditions):
    """Membaca data dengan kondisi (contoh: {'id_siswa': 1, 'id_kriteria': 2})"""
    data = get_all_data(table_name)
    results = []
    for row in data:
        match = True
        for key, val in conditions.items():
            if str(row.get(key)) != str(val):
                match = False
                break
        if match:
            results.append(row)
    return results


# ================== FUNGSI TAMBAH DATA ==================

def insert_data(table_name, data):
    """Menambahkan data baru ke file CSV"""
    file_path = os.path.join(DATA_FOLDER, CSV_FILES[table_name])
    
    # Baca data yang ada
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
    else:
        df = pd.DataFrame()
    
    # Tambahkan data baru
    new_row = pd.DataFrame([data])
    df = pd.concat([df, new_row], ignore_index=True)
    
    # Simpan ke CSV
    df.to_csv(file_path, index=False)
    return True


# ================== FUNGSI UPDATE DATA ==================

def update_data(table_name, condition_column, condition_value, update_data):
    """Mengupdate data berdasarkan kondisi"""
    file_path = os.path.join(DATA_FOLDER, CSV_FILES[table_name])
    
    if not os.path.exists(file_path):
        return False
    
    df = pd.read_csv(file_path)
    
    # Cari index baris yang akan diupdate
    index = df[df[condition_column] == condition_value].index
    
    if len(index) > 0:
        for key, value in update_data.items():
            df.loc[index[0], key] = value
        df.to_csv(file_path, index=False)
        return True
    
    return False


# ================== FUNGSI HAPUS DATA ==================

def delete_data(table_name, condition_column, condition_value):
    """Menghapus data berdasarkan kondisi"""
    file_path = os.path.join(DATA_FOLDER, CSV_FILES[table_name])
    
    if not os.path.exists(file_path):
        return False
    
    df = pd.read_csv(file_path)
    
    # Hapus baris yang memenuhi kondisi
    df = df[df[condition_column] != condition_value]
    
    # Simpan kembali
    df.to_csv(file_path, index=False)
    return True


# ================== FUNGSI GET NEXT ID ==================

def get_next_id(table_name, id_column):
    """Mendapatkan ID berikutnya untuk auto increment"""
    data = get_all_data(table_name)
    if not data:
        return 1
    max_id = max([row.get(id_column, 0) for row in data])
    return max_id + 1


# ================== FUNGSI TRUNCATE / HAPUS SEMUA ==================

def truncate_table(table_name):
    """Menghapus semua data dalam tabel"""
    file_path = os.path.join(DATA_FOLDER, CSV_FILES[table_name])
    
    # Baca struktur kolom dari file yang ada
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        columns = df.columns.tolist()
        # Buat dataframe kosong dengan kolom yang sama
        df_empty = pd.DataFrame(columns=columns)
        df_empty.to_csv(file_path, index=False)
    return True


# ================== INISIALISASI ==================

# Jalankan inisialisasi saat modul diimport
init_data_folder()
init_csv_files()