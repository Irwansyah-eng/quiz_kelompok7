from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'kunci_rahasia_proyek_rpl_ai'

# Database Soal (Kombinasi Topik & Tingkat Kesulitan)
BANK_SOAL = {
    'Easy': [
        {'id': 1, 'topik': 'Grammar', 'text': 'He ___ to school every day.', 'options': ['go', 'goes', 'going', 'gone'], 'answer': 'goes'},
        {'id': 2, 'topik': 'Vocabulary', 'text': 'What is the synonym of "Big"?', 'options': ['Small', 'Tiny', 'Large', 'Narrow'], 'answer': 'Large'}
    ],
    'Medium': [
        {'id': 3, 'topik': 'Grammar', 'text': 'If it rains tomorrow, we ___ the party.', 'options': ['will cancel', 'cancelled', 'would cancel', 'cancel'], 'answer': 'will cancel'},
        {'id': 4, 'topik': 'Vocabulary', 'text': 'The word "Generous" means...', 'options': ['Selfish', 'Kind and giving', 'Lazy', 'Arrogant'], 'answer': 'Kind and giving'}
    ],
    'Hard': [
        {'id': 5, 'topik': 'Grammar', 'text': 'Hardly ___ entered the room when the phone rang.', 'options': ['had he', 'he had', 'did he', 'he did'], 'answer': 'had he'},
        {'id': 6, 'topik': 'Vocabulary', 'text': 'Choose the antonym of "Ephemeral":', 'options': ['Short-lived', 'Permanent', 'Beautiful', 'Weak'], 'answer': 'Permanent'}
    ]
}

# Database Rekomendasi Materi Pembelajaran
MATERI_REKOMENDASI = {
    'Grammar': [
        {'judul': 'Kuasai Simple Present & Conditional Sentences', 'url': 'https://example.com/grammar-basic'},
        {'judul': 'Panduan Inversion dalam Bahasa Inggris Tingkat Lanjut', 'url': 'https://example.com/grammar-advanced'}
    ],
    'Vocabulary': [
        {'judul': 'Peningkatan Kosakata: Sinonim dan Antonim Akademis', 'url': 'https://example.com/vocab-1'},
        {'judul': 'Kontekstual Word Meaning dalam TOEFL/IELTS', 'url': 'https://example.com/vocab-2'}
    ]
}

@app.route('/')
def index():
    # Inisialisasi sesi pengguna
    session['score'] = 0
    session['level'] = 'Medium'  # Mulai dari tingkat kesulitan sedang (titik acuan awal)
    session['question_count'] = 0
    session['wrong_topics'] = [] # Menyimpan topik yang salah untuk bahan rekomendasi
    session['answered_ids'] = [] # Mencegah soal berulang
    return redirect(url_for('quiz'))

@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    if 'level' not in session:
        return redirect(url_for('index'))
        
    # Batasi kuis hanya sampai 4 soal untuk demonstrasi cepat
    if session['question_count'] >= 4:
        return redirect(url_for('result'))

    current_level = session['level']
    
    if request.method == 'POST':
        # Proses Jawaban Soal Sebelumnya
        selected_answer = request.form.get('answer')
        q_id = int(request.form.get('q_id'))
        q_topic = request.form.get('q_topic')
        q_ans = request.form.get('q_ans')
        
        # Logika Adaptif AI & Analisis Knowledge Gap
        if selected_answer == q_ans:
            session['score'] += 1
            # AI Engine: Jika benar, naikkan tingkat kesulitan soal berikutnya
            if current_level == 'Easy': session['level'] = 'Medium'
            elif current_level == 'Medium': session['level'] = 'Hard'
        else:
            # AI Engine: Jika salah, rekam celah pengetahuan & turunkan kesulitan
            session['wrong_topics'].append(q_topic)
            if current_level == 'Hard': session['level'] = 'Medium'
            elif current_level == 'Medium': session['level'] = 'Easy'
            
        session['question_count'] += 1
        session['answered_ids'].append(q_id)
        return redirect(url_for('quiz'))

    # Cari soal yang sesuai dengan level saat ini dan belum pernah dijawab
    soal_pilihan = [q for q in BANK_SOAL[current_level] if q['id'] not in session['answered_ids']]
    
    # Jika soal di level tersebut habis, ambil dari level acak yang tersedia
    if not soal_pilihan:
        for lvl in BANK_SOAL:
            soal_pilihan = [q for q in BANK_SOAL[lvl] if q['id'] not in session['answered_ids']]
            if soal_pilihan: break
            
    if not soal_pilihan: # Jika semua bank soal habis dikerjakan
        return redirect(url_for('result'))
        
    soal = soal_pilihan[0]
    return render_template('quiz.html', soal=soal, level=current_level, count=session['question_count']+1)

@app.route('/result')
def result():
    # Recommendation Engine AI: Hitung rekomendasi berdasarkan analisis kesalahan terbanyak
    wrong_topics = session.get('wrong_topics', [])
    rekomendasi = []
    
    if wrong_topics:
        # Cari topik yang paling sering salah (Modus)
        topik_terbanyak_salah = max(set(wrong_topics), key=wrong_topics.count)
        # Ambil rekomendasi materi dari database sesuai kelemahan siswa
        rekomendasi = MATERI_REKOMENDASI.get(topik_terbanyak_salah, [])
    
    return render_template('result.html', score=session.get('score', 0), total=session.get('question_count', 0), rekomendasi=rekomendasi)

if __name__ == '__main__':
    app.run(debug=True)