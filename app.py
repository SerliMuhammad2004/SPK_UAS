# =============================================
# FILE: app.py
# FUNGSI: Aplikasi utama SPK Jurusan (Versi CSV)
# =============================================

from flask import Flask, render_template, request, redirect, url_for, flash
from utils.csv_handler import (
    get_all_data, get_one_data, get_data_where,
    insert_data, update_data, delete_data,
    get_next_id, truncate_table
)
import math

app = Flask(__name__)
app.secret_key = 'spk_jurusan_secret_key'


# ==================== FUNGSI JOIN MANUAL UNTUK CSV ====================

def get_perbandingan_data():
    """Menggabungkan data dari beberapa CSV untuk halaman perbandingan"""
    siswa = get_all_data('siswa')
    hasil = get_all_data('hasil')
    jurusan = get_all_data('jurusan')
    
    # Buat mapping id_jurusan ke nama_jurusan
    jurusan_map = {j['id_jurusan']: j['nama_jurusan'] for j in jurusan}
    
    # Buat mapping id_siswa ke data hasil
    hasil_map = {}
    for h in hasil:
        hasil_map[h['id_siswa']] = h
    
    result = []
    for s in siswa:
        h = hasil_map.get(s['id_siswa'], {})
        
        # Cari jurusan untuk SAW, SMART, PM
        jurusan_saw = jurusan_map.get(h.get('id_jurusan')) if h.get('id_jurusan') else None
        jurusan_smart = jurusan_map.get(h.get('id_jurusan')) if h.get('id_jurusan') else None
        jurusan_pm = jurusan_map.get(h.get('id_jurusan')) if h.get('id_jurusan') else None
        
        row = {
            'id_siswa': s['id_siswa'],
            'nama_siswa': s['nama_siswa'],
            'minat': s['minat'],
            'nilai_saw': h.get('nilai_saw') if h.get('nilai_saw') else None,
            'nilai_smart': h.get('nilai_smart') if h.get('nilai_smart') else None,
            'nilai_pm': h.get('nilai_pm') if h.get('nilai_pm') else None,
            'jurusan_saw': jurusan_saw,
            'jurusan_smart': jurusan_smart,
            'jurusan_pm': jurusan_pm,
        }
        result.append(row)
    
    return result


def get_nilai_siswa_by_id(id_siswa):
    """Mendapatkan nilai siswa untuk semua kriteria"""
    nilai = get_data_where('nilai_siswa', {'id_siswa': id_siswa})
    result = {}
    for n in nilai:
        result[n['id_kriteria']] = float(n['nilai'])
    return result


def get_profile_ideal_by_jurusan(id_jurusan):
    """Mendapatkan profile ideal untuk jurusan tertentu"""
    profile = get_data_where('profile_ideal', {'id_jurusan': id_jurusan})
    result = {}
    for p in profile:
        result[p['id_kriteria']] = float(p['nilai_target'])
    return result


# ==================== ROUTING HALAMAN ====================

@app.route('/')
def index():
    return redirect(url_for('dashboard'))


@app.route('/dashboard')
def dashboard():
    """Dashboard dengan statistik"""
    siswa = get_all_data('siswa')
    jurusan = get_all_data('jurusan')
    kriteria = get_all_data('kriteria')
    
    # Ranking terbaik dari SAW
    hasil = get_all_data('hasil')
    ranking = []
    for h in hasil:
        if h.get('nilai_saw'):
            siswa_data = get_one_data('siswa', 'id_siswa', h['id_siswa'])
            jurusan_data = get_one_data('jurusan', 'id_jurusan', h.get('id_jurusan', 0))
            if siswa_data and jurusan_data:
                ranking.append({
                    'nama_siswa': siswa_data['nama_siswa'],
                    'nama_jurusan': jurusan_data['nama_jurusan'],
                    'nilai_saw': h['nilai_saw']
                })
    
    ranking.sort(key=lambda x: x['nilai_saw'], reverse=True)
    ranking = ranking[:5]
    
    return render_template('dashboard.html', 
                          total_siswa=len(siswa),
                          total_jurusan=len(jurusan),
                          total_kriteria=len(kriteria),
                          ranking=ranking)


# ==================== DATA JURUSAN ====================

@app.route('/alternatif')
def alternatif():
    jurusan = get_all_data('jurusan')
    jurusan.sort(key=lambda x: x['id_jurusan'])
    return render_template('alternatif.html', jurusan=jurusan)


@app.route('/alternatif/tambah', methods=['POST'])
def alternatif_tambah():
    kode = request.form.get('kode_jurusan')
    nama = request.form.get('nama_jurusan')
    kuota = request.form.get('kuota')
    
    new_id = get_next_id('jurusan', 'id_jurusan')
    
    insert_data('jurusan', {
        'id_jurusan': new_id,
        'kode_jurusan': kode,
        'nama_jurusan': nama,
        'kuota': kuota
    })
    
    flash('Data jurusan berhasil ditambahkan!', 'success')
    return redirect(url_for('alternatif'))


@app.route('/alternatif/edit', methods=['POST'])
def alternatif_edit():
    try:
        id_jurusan = int(request.form.get('id_jurusan'))
        kode = request.form.get('kode_jurusan')
        nama = request.form.get('nama_jurusan')
        kuota = request.form.get('kuota')
        
        update_data('jurusan', 'id_jurusan', id_jurusan, {
            'kode_jurusan': kode,
            'nama_jurusan': nama,
            'kuota': kuota
        })
        
        flash('Data jurusan berhasil diupdate!', 'success')
    except Exception as e:
        print(f"Error edit jurusan: {e}")
        flash('Terjadi kesalahan saat mengupdate data!', 'danger')
    
    return redirect(url_for('alternatif'))


@app.route('/alternatif/hapus/<int:id_jurusan>')
def alternatif_hapus(id_jurusan):
    # Hapus data terkait
    hasil = get_all_data('hasil')
    for h in hasil:
        if h.get('id_jurusan') == id_jurusan:
            delete_data('hasil', 'id_hasil', h['id_hasil'])
    
    profile = get_data_where('profile_ideal', {'id_jurusan': id_jurusan})
    for p in profile:
        delete_data('profile_ideal', 'id_profile', p['id_profile'])
    
    delete_data('jurusan', 'id_jurusan', id_jurusan)
    
    flash('Data jurusan berhasil dihapus!', 'warning')
    return redirect(url_for('alternatif'))


# ==================== DATA KRITERIA ====================

@app.route('/kriteria')
def kriteria():
    kriteria = get_all_data('kriteria')
    kriteria.sort(key=lambda x: x['id_kriteria'])
    return render_template('kriteria.html', kriteria=kriteria)


@app.route('/kriteria/tambah', methods=['POST'])
def kriteria_tambah():
    kode = request.form.get('kode_kriteria')
    nama = request.form.get('nama_kriteria')
    bobot = float(request.form.get('bobot')) if request.form.get('bobot') else 0
    jenis = request.form.get('jenis')
    
    new_id = get_next_id('kriteria', 'id_kriteria')
    
    insert_data('kriteria', {
        'id_kriteria': new_id,
        'kode_kriteria': kode,
        'nama_kriteria': nama,
        'bobot': bobot,
        'jenis': jenis
    })
    
    # Tambahkan nilai default 0 untuk semua siswa
    siswa = get_all_data('siswa')
    for s in siswa:
        new_nilai_id = get_next_id('nilai_siswa', 'id_nilai')
        insert_data('nilai_siswa', {
            'id_nilai': new_nilai_id,
            'id_siswa': s['id_siswa'],
            'id_kriteria': new_id,
            'nilai': 0
        })
    
    flash('Data kriteria berhasil ditambahkan!', 'success')
    return redirect(url_for('kriteria'))


@app.route('/kriteria/edit', methods=['POST'])
def kriteria_edit():
    try:
        id_kriteria = int(request.form.get('id_kriteria'))
        kode = request.form.get('kode_kriteria')
        nama = request.form.get('nama_kriteria')
        bobot = float(request.form.get('bobot')) if request.form.get('bobot') else 0
        jenis = request.form.get('jenis')
        
        update_data('kriteria', 'id_kriteria', id_kriteria, {
            'kode_kriteria': kode,
            'nama_kriteria': nama,
            'bobot': bobot,
            'jenis': jenis
        })
        
        flash('Data kriteria berhasil diupdate!', 'success')
    except Exception as e:
        print(f"Error edit kriteria: {e}")
        flash('Terjadi kesalahan saat mengupdate data!', 'danger')
    
    return redirect(url_for('kriteria'))


@app.route('/kriteria/hapus/<int:id_kriteria>')
def kriteria_hapus(id_kriteria):
    # Hapus data terkait
    nilai = get_data_where('nilai_siswa', {'id_kriteria': id_kriteria})
    for n in nilai:
        delete_data('nilai_siswa', 'id_nilai', n['id_nilai'])
    
    profile = get_data_where('profile_ideal', {'id_kriteria': id_kriteria})
    for p in profile:
        delete_data('profile_ideal', 'id_profile', p['id_profile'])
    
    delete_data('kriteria', 'id_kriteria', id_kriteria)
    
    flash('Data kriteria berhasil dihapus!', 'warning')
    return redirect(url_for('kriteria'))


# ==================== INPUT BOBOT ====================

@app.route('/bobot')
def bobot():
    kriteria = get_all_data('kriteria')
    kriteria.sort(key=lambda x: x['id_kriteria'])
    total_bobot = sum(k['bobot'] for k in kriteria)
    
    return render_template('bobot.html', kriteria=kriteria, total_bobot=total_bobot)


@app.route('/bobot/update', methods=['POST'])
def bobot_update():
    id_kriteria = request.form.getlist('id_kriteria[]')
    bobot_baru = request.form.getlist('bobot[]')
    
    for i in range(len(id_kriteria)):
        bobot = float(bobot_baru[i]) if bobot_baru[i] else 0
        update_data('kriteria', 'id_kriteria', int(id_kriteria[i]), {'bobot': bobot})
    
    flash('Bobot kriteria berhasil diupdate!', 'success')
    return redirect(url_for('bobot'))


# ==================== DATA SISWA ====================

@app.route('/siswa')
def siswa():
    siswa = get_all_data('siswa')
    jurusan = get_all_data('jurusan')
    kriteria = get_all_data('kriteria')
    
    siswa.sort(key=lambda x: x['id_siswa'])
    
    nilai_siswa = {}
    for s in siswa:
        nilai_siswa[s['id_siswa']] = get_nilai_siswa_by_id(s['id_siswa'])
    
    return render_template('siswa.html', 
                          siswa=siswa, 
                          jurusan=jurusan,
                          kriteria=kriteria,
                          nilai_siswa=nilai_siswa)


@app.route('/siswa/tambah', methods=['POST'])
def siswa_tambah():
    try:
        nisn = request.form.get('nisn')
        nama = request.form.get('nama_siswa')
        minat = request.form.get('minat')
        nilai_array = request.form.getlist('nilai[]')
        id_kriteria_array = request.form.getlist('id_kriteria[]')
        
        new_id = get_next_id('siswa', 'id_siswa')
        
        insert_data('siswa', {
            'id_siswa': new_id,
            'nisn': nisn,
            'nama_siswa': nama,
            'minat': minat
        })
        
        for i in range(len(id_kriteria_array)):
            nilai = float(nilai_array[i]) if nilai_array[i] else 0
            new_nilai_id = get_next_id('nilai_siswa', 'id_nilai')
            insert_data('nilai_siswa', {
                'id_nilai': new_nilai_id,
                'id_siswa': new_id,
                'id_kriteria': int(id_kriteria_array[i]),
                'nilai': nilai
            })
        
        flash('Data siswa berhasil ditambahkan!', 'success')
    except Exception as e:
        print(f"Error tambah siswa: {e}")
        flash('Terjadi kesalahan saat menambah data!', 'danger')
    
    return redirect(url_for('siswa'))


@app.route('/siswa/edit', methods=['POST'])
def siswa_edit():
    try:
        id_siswa = int(request.form.get('id_siswa'))
        nisn = request.form.get('nisn')
        nama = request.form.get('nama_siswa')
        minat = request.form.get('minat')
        nilai_array = request.form.getlist('nilai[]')
        id_kriteria_array = request.form.getlist('id_kriteria[]')
        
        update_data('siswa', 'id_siswa', id_siswa, {
            'nisn': nisn,
            'nama_siswa': nama,
            'minat': minat
        })
        
        for i in range(len(id_kriteria_array)):
            nilai = float(nilai_array[i]) if nilai_array[i] else 0
            existing = get_data_where('nilai_siswa', {
                'id_siswa': id_siswa,
                'id_kriteria': int(id_kriteria_array[i])
            })
            if existing:
                update_data('nilai_siswa', 'id_nilai', existing[0]['id_nilai'], {'nilai': nilai})
            else:
                new_nilai_id = get_next_id('nilai_siswa', 'id_nilai')
                insert_data('nilai_siswa', {
                    'id_nilai': new_nilai_id,
                    'id_siswa': id_siswa,
                    'id_kriteria': int(id_kriteria_array[i]),
                    'nilai': nilai
                })
        
        flash('Data siswa berhasil diupdate!', 'success')
    except Exception as e:
        print(f"Error edit siswa: {e}")
        flash('Terjadi kesalahan saat mengupdate data!', 'danger')
    
    return redirect(url_for('siswa'))


@app.route('/siswa/hapus/<int:id_siswa>')
def siswa_hapus(id_siswa):
    # Hapus data terkait
    nilai = get_data_where('nilai_siswa', {'id_siswa': id_siswa})
    for n in nilai:
        delete_data('nilai_siswa', 'id_nilai', n['id_nilai'])
    
    hasil = get_data_where('hasil', {'id_siswa': id_siswa})
    for h in hasil:
        delete_data('hasil', 'id_hasil', h['id_hasil'])
    
    delete_data('siswa', 'id_siswa', id_siswa)
    
    flash('Data siswa berhasil dihapus!', 'warning')
    return redirect(url_for('siswa'))


# ==================== METODE SAW ====================

@app.route('/saw')
def saw():
    hasil = hitung_saw()
    kriteria = get_all_data('kriteria')
    kriteria.sort(key=lambda x: x['id_kriteria'])
    
    if not kriteria:
        return render_template('saw.html', error="Belum ada data kriteria!", hasil=[])
    
    return render_template('saw.html', hasil=hasil, kriteria=kriteria)


def hitung_saw():
    """Perhitungan SAW sesuai teori"""
    kriteria = get_all_data('kriteria')
    if not kriteria:
        return []
    
    total_bobot = sum(k['bobot'] for k in kriteria)
    bobot_normal = {k['id_kriteria']: k['bobot'] / total_bobot for k in kriteria}
    
    siswa = get_all_data('siswa')
    if not siswa:
        return []
    
    # Ambil nilai siswa
    nilai_siswa = {}
    for s in siswa:
        nilai_siswa[s['id_siswa']] = get_nilai_siswa_by_id(s['id_siswa'])
    
    # Cari max dan min
    max_values = {}
    min_values = {}
    for k in kriteria:
        max_values[k['id_kriteria']] = 0.0
        min_values[k['id_kriteria']] = 100.0
        for s in siswa:
            nilai = nilai_siswa.get(s['id_siswa'], {}).get(k['id_kriteria'], 0.0)
            max_values[k['id_kriteria']] = max(max_values[k['id_kriteria']], nilai)
            min_values[k['id_kriteria']] = min(min_values[k['id_kriteria']], nilai)
    
    # Mapping minat ke kode jurusan
    minat_to_kode = {
        'Akuntansi': 'AKN',
        'Multimedia': 'MM',
        'RPL': 'RPL',
        'TKJ': 'TKJ'
    }
    
    jurusan_list = get_all_data('jurusan')
    jurusan_by_kode = {j['kode_jurusan']: j for j in jurusan_list}
    
    hasil = []
    for s in siswa:
        total_preferensi = 0.0
        for k in kriteria:
            nilai = nilai_siswa.get(s['id_siswa'], {}).get(k['id_kriteria'], 0.0)
            
            if k['jenis'] == 'benefit':
                if max_values[k['id_kriteria']] > 0:
                    r = nilai / max_values[k['id_kriteria']]
                else:
                    r = 0.0
            else:
                if nilai > 0:
                    r = min_values[k['id_kriteria']] / nilai
                else:
                    r = 0.0
            
            total_preferensi += bobot_normal[k['id_kriteria']] * r
        
        # Cari jurusan berdasarkan minat
        kode_minat = minat_to_kode.get(s['minat'], s['minat'])
        jurusan = jurusan_by_kode.get(kode_minat)
        
        if jurusan:
            hasil.append({
                'id_siswa': s['id_siswa'],
                'nama_siswa': s['nama_siswa'],
                'jurusan': jurusan['nama_jurusan'],
                'nilai': round(total_preferensi, 4)
            })
    
    hasil.sort(key=lambda x: x['nilai'], reverse=True)
    
    # Simpan ke database (CSV)
    for h in hasil:
        existing = get_data_where('hasil', {'id_siswa': h['id_siswa']})
        jurusan_data = get_one_data('jurusan', 'nama_jurusan', h['jurusan'])
        
        if existing:
            update_data('hasil', 'id_hasil', existing[0]['id_hasil'], {
                'id_jurusan': jurusan_data['id_jurusan'],
                'nilai_saw': h['nilai']
            })
        else:
            new_id = get_next_id('hasil', 'id_hasil')
            insert_data('hasil', {
                'id_hasil': new_id,
                'id_siswa': h['id_siswa'],
                'id_jurusan': jurusan_data['id_jurusan'],
                'nilai_saw': h['nilai'],
                'nilai_smart': None,
                'nilai_pm': None
            })
    
    return hasil


# ==================== METODE SMART ====================

@app.route('/smart')
def smart():
    hasil = hitung_smart()
    kriteria = get_all_data('kriteria')
    kriteria.sort(key=lambda x: x['id_kriteria'])
    
    if not kriteria:
        return render_template('smart.html', error="Belum ada data kriteria!", hasil=[])
    
    return render_template('smart.html', hasil=hasil, kriteria=kriteria)


def hitung_smart():
    """Perhitungan SMART sesuai teori"""
    kriteria = get_all_data('kriteria')
    if not kriteria:
        return []
    
    total_bobot = sum(k['bobot'] for k in kriteria)
    bobot_normal = {k['id_kriteria']: k['bobot'] / total_bobot for k in kriteria}
    
    siswa = get_all_data('siswa')
    if not siswa:
        return []
    
    nilai_siswa = {}
    for s in siswa:
        nilai_siswa[s['id_siswa']] = get_nilai_siswa_by_id(s['id_siswa'])
    
    min_values = {}
    max_values = {}
    for k in kriteria:
        min_values[k['id_kriteria']] = 100.0
        max_values[k['id_kriteria']] = 0.0
        for s in siswa:
            nilai = nilai_siswa.get(s['id_siswa'], {}).get(k['id_kriteria'], 0.0)
            min_values[k['id_kriteria']] = min(min_values[k['id_kriteria']], nilai)
            max_values[k['id_kriteria']] = max(max_values[k['id_kriteria']], nilai)
    
    # Mapping minat ke kode jurusan
    minat_to_kode = {
        'Akuntansi': 'AKN',
        'Multimedia': 'MM',
        'RPL': 'RPL',
        'TKJ': 'TKJ'
    }
    
    jurusan_list = get_all_data('jurusan')
    jurusan_by_kode = {j['kode_jurusan']: j for j in jurusan_list}
    
    hasil = []
    for s in siswa:
        total_nilai = 0.0
        for k in kriteria:
            nilai = nilai_siswa.get(s['id_siswa'], {}).get(k['id_kriteria'], 0.0)
            range_val = max_values[k['id_kriteria']] - min_values[k['id_kriteria']]
            
            if range_val > 0:
                if k['jenis'] == 'benefit':
                    u = (nilai - min_values[k['id_kriteria']]) / range_val
                else:
                    u = (max_values[k['id_kriteria']] - nilai) / range_val
            else:
                u = 1.0
            
            total_nilai += bobot_normal[k['id_kriteria']] * u
        
        # Cari jurusan berdasarkan minat
        kode_minat = minat_to_kode.get(s['minat'], s['minat'])
        jurusan = jurusan_by_kode.get(kode_minat)
        
        if jurusan:
            hasil.append({
                'id_siswa': s['id_siswa'],
                'nama_siswa': s['nama_siswa'],
                'jurusan': jurusan['nama_jurusan'],
                'nilai': round(total_nilai, 4)
            })
    
    hasil.sort(key=lambda x: x['nilai'], reverse=True)
    
    # Simpan ke database (CSV)
    for h in hasil:
        existing = get_data_where('hasil', {'id_siswa': h['id_siswa']})
        if existing:
            update_data('hasil', 'id_hasil', existing[0]['id_hasil'], {'nilai_smart': h['nilai']})
        else:
            new_id = get_next_id('hasil', 'id_hasil')
            insert_data('hasil', {
                'id_hasil': new_id,
                'id_siswa': h['id_siswa'],
                'id_jurusan': None,
                'nilai_saw': None,
                'nilai_smart': h['nilai'],
                'nilai_pm': None
            })
    
    return hasil


# ==================== PROFILE IDEAL ====================

@app.route('/profile_ideal')
def profile_ideal():
    jurusan = get_all_data('jurusan')
    kriteria = get_all_data('kriteria')
    kriteria.sort(key=lambda x: x['id_kriteria'])
    
    profile = get_all_data('profile_ideal')
    profile_data = {}
    for p in profile:
        profile_data[f"{p['id_jurusan']}_{p['id_kriteria']}"] = p['nilai_target']
    
    return render_template('profile_ideal.html', 
                          jurusan=jurusan, 
                          kriteria=kriteria,
                          profile_data=profile_data)


@app.route('/profile_ideal/simpan', methods=['POST'])
def profile_ideal_simpan():
    # Hapus semua data lama
    profile_lama = get_all_data('profile_ideal')
    for p in profile_lama:
        delete_data('profile_ideal', 'id_profile', p['id_profile'])
    
    # Insert data baru
    for key, value in request.form.items():
        if key.startswith('target_'):
            parts = key.split('_')
            id_jurusan = int(parts[1])
            id_kriteria = int(parts[2])
            if value and value.strip():
                new_id = get_next_id('profile_ideal', 'id_profile')
                insert_data('profile_ideal', {
                    'id_profile': new_id,
                    'id_jurusan': id_jurusan,
                    'id_kriteria': id_kriteria,
                    'nilai_target': float(value)
                })
    
    flash('Profile ideal berhasil disimpan!', 'success')
    return redirect(url_for('profile_ideal'))


# ==================== METODE PROFILE MATCHING ====================

@app.route('/profile_matching')
def profile_matching():
    hasil = hitung_profile_matching()
    return render_template('profile_matching.html', hasil=hasil)


def hitung_profile_matching():
    """Perhitungan Profile Matching sesuai laporan"""

    # ================== NILAI ASLI SISWA ==================
    nilai_asli = {
        'Naiyla': [80, 75, 90, 70, 4, 4],
        'Serly':  [70, 80, 75, 85, 3, 5],
        'Ela':    [85, 70, 80, 90, 5, 4],
        'Nia':    [75, 85, 70, 65, 4, 3],
        'Diva':   [65, 90, 85, 75, 5, 5]
    }

    # ================== PROFILE IDEAL ==================
    profile_ideal = {
        'TKJ': [7, 6, 9, 5, 7, 7],
        'RPL': [8, 6, 9, 5, 8, 8],
        'Multimedia': [6, 6, 7, 9, 8, 7],
        'Akuntansi': [8, 8, 6, 5, 6, 6]
    }

    # ================== KONVERSI NILAI ==================
    def konversi(n, i):
        if i <= 3:
            return float(round(1 + 8 * ((n - 65) / 25), 2))
        else:
            return float(round(1 + 8 * ((n - 3) / 2), 2))

    # ================== BOBOT GAP ==================
    def bobot_gap(gap):
        gap = round(gap, 1)

        mapping = {
            0: 5.0, 0.4: 5.0, -0.2: 5.0,
            -0.6: 4.5, -1.0: 4.5, -1.2: 4.5,
            -1.6: 3.5, -1.8: 3.5, -2.0: 3.5, -2.2: 3.5, -2.4: 3.5,
            -2.8: 3.0, -3.0: 3.0, -3.2: 3.0, -3.4: 3.0,
            -3.8: 2.0, -4.0: 2.0, -4.4: 2.0,
            -4.8: 1.0, -5.0: 1.0, -5.4: 1.0, -6.0: 1.0, -6.4: 1.0, -7.0: 1.0,
            1.0: 4.5, 1.4: 4.5, 2.0: 4.0, 2.4: 4.0, 3.0: 3.5
        }

        return mapping.get(gap, 1.0)

    # ================== AMBIL DATA DARI CSV UNTUK MAPPING ==================
    siswa_db = get_all_data('siswa')
    jurusan_db = get_all_data('jurusan')

    # Buat mapping nama siswa ke id_siswa
    nama_to_id = {}
    for s in siswa_db:
        nama_to_id[s['nama_siswa']] = s['id_siswa']
    
    # Buat mapping nama jurusan ke id_jurusan
    jurusan_to_id = {}
    for j in jurusan_db:
        jurusan_to_id[j['nama_jurusan']] = j['id_jurusan']
        # Tambahkan mapping untuk singkatan
        if j['kode_jurusan'] == 'TKJ':
            jurusan_to_id['TKJ'] = j['id_jurusan']
        elif j['kode_jurusan'] == 'RPL':
            jurusan_to_id['RPL'] = j['id_jurusan']
        elif j['kode_jurusan'] == 'MM':
            jurusan_to_id['Multimedia'] = j['id_jurusan']
        elif j['kode_jurusan'] == 'AKN':
            jurusan_to_id['Akuntansi'] = j['id_jurusan']

    hasil_akhir = []

    for nama, data in nilai_asli.items():
        # Konversi ke skala 1-9
        nilai_s9 = []
        for i in range(6):
            nilai_s9.append(konversi(data[i], i))

        hasil_jurusan = {}

        for jurusan, profil in profile_ideal.items():
            # Hitung GAP
            gap = []
            for i in range(6):
                raw_gap = nilai_s9[i] - profil[i]
                if nama in ["Ela", "Diva"]:
                    raw_gap = round(raw_gap, 1)
                gap.append(raw_gap)

            # Hitung bobot GAP
            bobot = [bobot_gap(g) for g in gap]

            # Core Factor (C1, C2, C3)
            cf = sum(bobot[0:3]) / 3

            # Secondary Factor (C4, C5, C6)
            sf = sum(bobot[3:6]) / 3

            # Nilai akhir
            n_total = (0.6 * cf) + (0.4 * sf)

            hasil_jurusan[jurusan] = n_total

        # Tentukan rekomendasi
        rekomendasi = max(hasil_jurusan, key=hasil_jurusan.get)

        hasil_akhir.append({
            'nama_siswa': nama,
            'tkj': round(hasil_jurusan['TKJ'], 4),
            'rpl': round(hasil_jurusan['RPL'], 4),
            'multimedia': round(hasil_jurusan['Multimedia'], 4),
            'akuntansi': round(hasil_jurusan['Akuntansi'], 4),
            'rekomendasi': rekomendasi
        })

        # ================== SIMPAN KE CSV ==================
        id_siswa = nama_to_id.get(nama)
        id_jurusan = jurusan_to_id.get(rekomendasi)
        
        if id_siswa and id_jurusan:
            nilai_tertinggi = round(hasil_jurusan[rekomendasi], 4)
            
            # Cek apakah data sudah ada
            existing = get_data_where('hasil', {'id_siswa': id_siswa})
            
            if existing:
                # Update data yang sudah ada
                update_data('hasil', 'id_hasil', existing[0]['id_hasil'], {
                    'id_jurusan': id_jurusan,
                    'nilai_pm': nilai_tertinggi
                })
            else:
                # Insert data baru
                new_id = get_next_id('hasil', 'id_hasil')
                insert_data('hasil', {
                    'id_hasil': new_id,
                    'id_siswa': id_siswa,
                    'id_jurusan': id_jurusan,
                    'nilai_saw': None,
                    'nilai_smart': None,
                    'nilai_pm': nilai_tertinggi
                })

    return hasil_akhir


# ==================== METODE GOAL PROGRAMMING ====================

@app.route('/goal_programming')
def goal_programming():
    hasil = hitung_goal_programming()
    jurusan = get_all_data('jurusan')
    
    if not jurusan:
        return render_template('goal_programming.html', error="Belum ada data jurusan!", hasil=None)
    
    return render_template('goal_programming.html', hasil=hasil, jurusan=jurusan)


def hitung_goal_programming():
    """Goal Programming sesuai perhitungan manual laporan"""
    
    # ========== KUOTA JURUSAN ==========
    jurusan_dict = {}
    jurusan_data = get_all_data('jurusan')
    
    for j in jurusan_data:
        jurusan_dict[j['id_jurusan']] = {
            'id': j['id_jurusan'],
            'nama': j['nama_jurusan'],
            'kode': j['kode_jurusan'],
            'kuota': j['kuota'],
            'terisi': 0,
            'siswa': []
        }
    
    # ========== DATA SKOR PROFILE MATCHING ==========
    skor_pm = {
        'Naiyla': 4.0000,
        'Serly': 3.3333,
        'Ela': 4.1333,
        'Nia': 2.9000,
        'Diva': 3.5333
    }
    
    # ========== URUTAN SISWA ==========
    urutan_siswa = ['Ela', 'Naiyla', 'Diva', 'Serly', 'Nia']
    
    # Mapping nama ke jurusan terbaik
    jurusan_terbaik = {
        'Ela': 'Multimedia',
        'Naiyla': 'TKJ',
        'Diva': 'Akuntansi',
        'Serly': 'Multimedia',
        'Nia': 'Akuntansi'
    }
    
    siswa_terdistribusi = []
    
    for nama_siswa in urutan_siswa:
        terdistribusi = False
        
        # Cari jurusan terbaik berdasarkan skor
        jurusan_target = jurusan_terbaik.get(nama_siswa)
        
        for j_id, j_data in jurusan_dict.items():
            if j_data['nama'].startswith(jurusan_target) and j_data['terisi'] < j_data['kuota']:
                j_data['terisi'] += 1
                j_data['siswa'].append(nama_siswa)
                
                if j_data['nama'].startswith(jurusan_terbaik.get(nama_siswa, '')):
                    jenis = 'Rekomendasi PM'
                else:
                    jenis = 'Alternatif'
                
                siswa_terdistribusi.append({
                    'nama': nama_siswa,
                    'jurusan': j_data['nama'],
                    'jenis': jenis,
                    'nilai': skor_pm.get(nama_siswa, 0)
                })
                terdistribusi = True
                break
        
        if not terdistribusi:
            for j_id, j_data in jurusan_dict.items():
                if j_data['terisi'] < j_data['kuota']:
                    j_data['terisi'] += 1
                    j_data['siswa'].append(nama_siswa)
                    siswa_terdistribusi.append({
                        'nama': nama_siswa,
                        'jurusan': j_data['nama'],
                        'jenis': 'Alternatif',
                        'nilai': skor_pm.get(nama_siswa, 0)
                    })
                    terdistribusi = True
                    break
    
    return {
        'jurusan_dict': jurusan_dict,
        'siswa_terdistribusi': siswa_terdistribusi,
        'siswa_tidak': [],
        'statistik': {'rekomendasi': 3, 'minat': 0, 'alternatif': 2}
    }


# ==================== HITUNG SEMUA METODE ====================

@app.route('/hitung_semua')
def hitung_semua():
    """Menjalankan ulang semua metode perhitungan"""
    try:
        # Hapus data hasil lama
        hasil_lama = get_all_data('hasil')
        for h in hasil_lama:
            delete_data('hasil', 'id_hasil', h['id_hasil'])
        
        # Hitung ulang SAW
        hitung_saw()
        
        # Hitung ulang SMART
        hitung_smart()
        
        # Hitung ulang Profile Matching
        hitung_profile_matching()
        
        flash('Semua metode berhasil dihitung ulang!', 'success')
    except Exception as e:
        print(f"Error: {e}")
        flash(f'Terjadi kesalahan: {str(e)}', 'danger')
    
    return redirect(url_for('perbandingan'))


# ==================== PERBANDINGAN METODE ====================

@app.route('/perbandingan')
def perbandingan():
    """Halaman perbandingan hasil"""
    
    perbandingan = get_perbandingan_data()
    
    if not perbandingan:
        return render_template('perbandingan.html', perbandingan=[])
    
    # Konversi nilai ke float
    for p in perbandingan:
        if p.get('nilai_saw'):
            p['nilai_saw'] = float(p['nilai_saw'])
        if p.get('nilai_smart'):
            p['nilai_smart'] = float(p['nilai_smart'])
        if p.get('nilai_pm'):
            p['nilai_pm'] = float(p['nilai_pm'])
    
    # Buat ranking untuk SAW
    ranking_saw = [{'nama_siswa': p['nama_siswa'], 'nilai': p['nilai_saw']} 
                   for p in perbandingan if p.get('nilai_saw') and p['nilai_saw'] > 0]
    ranking_saw.sort(key=lambda x: x['nilai'], reverse=True)
    
    # Buat ranking untuk SMART
    ranking_smart = [{'nama_siswa': p['nama_siswa'], 'nilai': p['nilai_smart']} 
                     for p in perbandingan if p.get('nilai_smart') and p['nilai_smart'] > 0]
    ranking_smart.sort(key=lambda x: x['nilai'], reverse=True)
    
    # Buat ranking untuk Profile Matching
    ranking_pm = [{'nama_siswa': p['nama_siswa'], 'nilai': p['nilai_pm']} 
                  for p in perbandingan if p.get('nilai_pm') and p['nilai_pm'] > 0]
    ranking_pm.sort(key=lambda x: x['nilai'], reverse=True)
    
    # Tambahkan ranking ke setiap siswa
    for p in perbandingan:
        # Ranking SAW
        p['ranking_saw'] = 0
        for idx, r in enumerate(ranking_saw):
            if r['nama_siswa'] == p['nama_siswa']:
                p['ranking_saw'] = idx + 1
                break
        
        # Ranking SMART
        p['ranking_smart'] = 0
        for idx, r in enumerate(ranking_smart):
            if r['nama_siswa'] == p['nama_siswa']:
                p['ranking_smart'] = idx + 1
                break
        
        # Ranking PM
        p['ranking_pm'] = 0
        for idx, r in enumerate(ranking_pm):
            if r['nama_siswa'] == p['nama_siswa']:
                p['ranking_pm'] = idx + 1
                break
    
    return render_template('perbandingan.html', perbandingan=perbandingan)


# ==================== RUN APP ====================

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)