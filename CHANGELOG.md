# Changelog

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id/1.1.0/).

## [1.8.0] - 2026-12-30

### Diperbaiki
- Pembuka Ringkasan Eksekutif kini satu rumusan di semua tempat: "Buka Ringkasan Eksekutif dari persoalan dan akibatnya, lalu keputusan yang diminta beserta alasannya." Diseragamkan pada `SKILL.md`, `references/model-pengawasan-bpkp.md`, `references/ringkas-dan-helicopter-view.md`, dan blok narasi rujukan opsi di `PANDUAN.md`. Sebelumnya `SKILL.md` menyebut "persoalan, akibat, dan arah perbaikan" sementara bagian lain menyebut "membuka dengan keputusan".
- `references/penerapan.md`: contoh penerapan tidak lagi melanggar aturannya sendiri. Label tebal "Keputusan.", "Ringkasan Eksekutif.", "Apendiks dan Referensi Utama." dihapus dan diganti heading `##`/`###` agar menjadi heading di .docx; isi "Keputusan." dilebur ke Rekomendasi; placeholder "Jelaskan kondisi pasar ..." diganti paragraf contoh yang utuh; Ringkasan Eksekutif ditulis sebagai paragraf mengalir tanpa label dan dibuka dari persoalan lalu keputusan. Rujukan ke "Outline Policy Brief.docx" yang tidak ada diganti rujukan ke kerangka Outline di `SKILL.md`.
- `scripts/policy_brief_to_docx.py`:
  - penekanan `_..._` dan `*...*` diberi batas kata, sehingga `policy_brief_to_docx.py`, `5 * 3 = 15 dan 2*3` tidak lagi menjadi miring;
  - tautan `[label](url)` di dalam `**tebal**` tetap menjadi hyperlink, dan hyperlink mewarisi tebal/miring;
  - pipa ter-escape `\|` di sel tabel didukung;
  - tabel GFM tanpa pipa pembuka (`a | b` dengan pemisah `--- | ---`) kini terbaca;
  - daftar bernomor mulai ulang di setiap daftar melalui numId baru yang menunjuk abstractNum gaya List Number, dengan `w:startOverride` = 1;
  - peringatan tabel gagal memakai hitungan `stats["unparsed_table"]` yang dicetak, bukan lagi `pipe_lines_present()`;
  - frontmatter YAML `--- ... ---` di awal berkas dilewati dan tidak menjadi pemisah halaman;
  - masukan dibaca dengan `utf-8-sig`, folder induk `--out` dibuat bila belum ada, dan `PermissionError` saat menyimpan dijelaskan dalam bahasa Indonesia (berkas kemungkinan sedang dibuka di Word, kode keluar 2);
  - `--probe` serta kode keluar 0/1/2/3 dipertahankan; H5-H6 tetap dipetakan ke H4 dan dicatat di docstring.
- `SKILL.md`: perintah konversi dibuat portabel (`uv --version`, bukan `command -v uv && uv --version`) dan skrip dipanggil dengan `<folder-skill>/scripts/policy_brief_to_docx.py`. Daftar "tidak didukung" disinkronkan dengan `PANDUAN.md` dan docstring: gambar, catatan kaki, sitasi otomatis, blockquote, dan daftar bertingkat; H5-H6 diturunkan ke H4.
- `SKILL.md`: "Ketiganya" untuk dua view dan gabungannya diganti "Ketiga pilihan itu"; "Rujukan singkat" diseragamkan menjadi "Referensi Utama"; ditambahkan klausa bahwa bila tidak ada giliran balasan pengguna, ketiga pilihan disebut dalam satu kalimat lalu lanjut dengan bentuk biasa.
- `references/ringkas-dan-helicopter-view.md`: "gabungan keduanya biasanya paling sesuai" diganti "boleh digabungkan bila pengguna memilihnya" agar tidak bertentangan dengan `SKILL.md`; paragraf pertama concise view dan sel tabel Ringkasan Eksekutif mengikuti rumusan pembuka yang sama.
- `PANDUAN.md`: daftar berkas memuat `opsi-dan-konsekuensi.md` dan `ringkas-dan-helicopter-view.md`; penyebutan pertama PerLAN memakai nama lengkap "Peraturan Lembaga Administrasi Negara (PerLAN) Nomor 28 Tahun 2017" (juga di `README.md`); perintah konversi disamakan; "merge request" menjadi "pull request"; tabel 3c tidak lagi menyebut gabungan sebagai lazim.
- `README.md`: URL clone ditambahkan pada bagian Memperbarui; "merge request" menjadi "pull request".
- `.gitignore`: menambah `__pycache__/`, `*.pyc`, `*.docx`, `.venv/`.

### Ditambahkan
- `references/pola-bahasa-id.md` butir 11-21, diserap dari pola bahasa skill buat-shp: rujukan pendek, penilaian bertolok ukur, kalimat deduktif dan alasan yang wajib, subjudul yang dapat dibantah, perekatan tanda baca, sebut nama pihak, verba atribusi dan afiks, angka/"bahwa"/EYD, daftar tertutup kata mubazir dengan ambang 5 kemunculan per 1.000 kata, penutup Ringkasan Eksekutif, dan bukti pembalik. Daftar periksa penutup ikut ditambah dua pertanyaan.
- `references/model-pengawasan-bpkp.md` bagian Ringkasan Eksekutif: paragraf terakhir memuat vonis menyeluruh beserta syaratnya, tidak ada fakta yang baru muncul di Ringkasan Eksekutif, satu paragraf satu aspek tanpa nomor. Bagian Deskripsi Masalah menunjuk butir pola bahasa dan melarang "perlu"/"harus"/"seharusnya".
- `SKILL.md` dan `references/pola-contoh.md`: subjudul harus menyatakan temuan yang dapat dibantah bukti, bukan label topik.
- `SKILL.md` description: kata pemicu "brief kebijakan", "catatan kebijakan", "ringkasan eksekutif", "naskah arahan Presiden", "PerLAN 28/2017", "helicopter view", "concise view".

### Pemeriksaan
- Frontmatter `SKILL.md` diparse dengan PyYAML: `name`, `description` (391 karakter), `version: 1.8.0`.
- `uv run --with python-docx python scripts/policy_brief_to_docx.py --help` keluar 0; `--probe` keluar 0 dengan `python-docx: 1.2.0`.
- Fixture uji di folder temp (di luar folder skill) memuat frontmatter `---`, nama berkas ber-underscore, `5 * 3 = 15 dan 2*3`, `[label](url)` di dalam tebal, tabel tanpa pipa pembuka, sel berpipa `\|`, dan dua daftar bernomor terpisah. Hasil: keluar 0; heading 7, paragraf 3, butir 2, bernomor 4, tabel 2 (3 baris), pemisah halaman 0, tautan 3. Dibaca kembali dengan python-docx: tiga hyperlink terbentuk (dua di paragraf, satu di sel tabel) dan hyperlink di dalam tebal membawa `w:b`; nama berkas dan perkalian tidak miring; sel berpipa terbaca `pipa escape | tengah`; daftar pertama memakai numId 10 dan daftar kedua numId 11 (keduanya abstractNum 7, dengan `w:startOverride` 1); heading H5 dan H6 menjadi Heading 4; tidak ada page break dari frontmatter.
- Fixture dengan baris berpipa tanpa baris pemisah: keluar 3 dengan peringatan "2 baris berpipa tidak terbaca sebagai tabel".
- Berkas keluaran yang tidak dapat ditulis (atribut read-only): keluar 2 dengan pesan bahwa berkas kemungkinan sedang dibuka di Word. Berkas masukan yang tidak ada: keluar 2. Tanpa argumen: kode 2 dari argparse.
- `references/penerapan.md` dikonversi: keluar 0, 13 heading, 13 paragraf, 0 tabel, 0 pemisah halaman — heading `### Ringkasan Eksekutif` terbentuk dan tidak ada label tebal.

## [1.7.0]

### Ditambahkan
- `references/ringkas-dan-helicopter-view.md`: pengertian, cara penerapan, pengaruh pada tiap bagian naskah, dan penyesuaian untuk pembaca Presiden.
- `SKILL.md`: bagian pilihan tampilan untuk naskah kepada Presiden. Agen menawarkan helicopter view, concise view, atau keduanya satu kali sebelum menyusun, dan tidak menerapkannya tanpa persetujuan.
- `PANDUAN.md`: bagian 3c berisi tabel pilihan beserta contoh permintaan.

### Catatan
- Pilihan ini hanya mengubah tampilan penyajian, bukan fakta, angka, atau kesimpulan.
- Bila pengguna tidak memilih, naskah disusun dengan bentuk biasa.

### Pemeriksaan
- Berkas dibaca kembali setelah disimpan pada repo dan folder skill. Penerapan pada naskah nyata belum diuji.

## [1.6.2]

### Diubah
- Rujukan yang mengikat skill pada satu aplikasi dihapus dari README, PANDUAN, dan SKILL.md. Pemasangan dijelaskan secara netral: nama folder, letak SKILL.md, dan jalur relatif rujukan.
- README memuat tabel contoh lokasi pemasangan, bukan satu jalur tetap, serta menegaskan bahwa skill mengikuti format SKILL.md berfrontmatter YAML dan dapat dipakai tanpa perkakas.
- SKILL.md memperoleh catatan bahwa instruksi berupa bahasa alami dan tidak bergantung pada aplikasi, sistem operasi, atau perkakas.

### Pemeriksaan
- Berkas dibaca kembali setelah disimpan. Tidak ada perubahan perilaku penyusunan naskah; skrip konversi tidak berubah.

## [1.6.1]

### Diubah
- Sifat perbandingan alternatif disampaikan melalui cara penyusunan, bukan kalimat penyangkalan seperti "bukan urutan dari yang paling sederhana menuju paling lengkap".
- Aturan pada SKILL.md, referensi opsi dan konsekuensi, model naskah, siklus kebijakan, dan panduan pengguna diselaraskan. Skrip konversi tidak berubah.

### Pemeriksaan
- Seluruh berkas dibaca kembali setelah disimpan. Perilaku pada naskah baru belum diuji karena tidak ada naskah baru yang dihasilkan pada perubahan ini.

## [1.6.0]

### Ditambahkan
- Referensi opsi-dan-konsekuensi.md: perumusan pertanyaan terbuka, alternatif substantif, alasan rasional tiap opsi, uji kelayakan, dan pemeriksaan anti-pilihan semu.
- Konsekuensi tetap inti rekomendasi, terutama biaya tambahan, biaya awal/berulang, sumber pembiayaan, realokasi, biaya peluang, pelaksanaan, risiko, serta penundaan.

### Diubah
- Status quo menjadi baseline wajib dianalisis, bukan opsi yang wajib direkomendasikan jika tidak sah atau tidak layak.
- Kriteria dan kedalaman pemeriksaan setara; kesimpulan tidak dipaksa seimbang. Ketidakpastian bukan nol atau otomatis buruk. Dilarang membuat kelemahan/kelebihan palsu.
- SKILL.md, model naskah, siklus kebijakan, dan panduan pengguna diselaraskan. Skrip konversi tidak berubah.

### Pemeriksaan
- Isi berkas dibaca kembali setelah penyimpanan pada repo dan folder live untuk berkas terkait. Perilaku pada naskah baru belum diuji; contoh Tol Laut sebelumnya tidak otomatis menjadi sesuai versi ini.

## [1.5.2]

### Diubah
- Daftar bernomor/butir diperbolehkan untuk rincian atau langkah yang membantu pembaca; larangan daftar menyeluruh dicabut.
- Ringkasan dibuka dari masalah dan arah perbaikan, bukan menyebut penerima sebagai pihak yang diminta memilih.
- Opsi dirujuk dengan nama tindakan yang konsisten, bukan label A/B/C.
- Pemeriksaan: isi tersimpan dibaca kembali; mutu keluaran masih perlu uji pengguna.

## [1.5.0]

### Ditambahkan
- `SKILL.md`: bagian "Sajikan pilihan, jangan menodong pembaca" dengan empat aturan mengikat:
  minimal dua opsi dengan keadaan berjalan sebagai salah satunya; rekomendasi tidak ditulis sebagai
  perintah kecuali opsi lain telah dibandingkan; setiap opsi menyebut konsekuensi anggaran; dan
  perbandingan memakai kriteria yang membedakan.
- Konsekuensi anggaran per opsi mencakup besaran atau kisaran biaya, sumber pembiayaan, sifat belanja
  apakah baru atau realokasi, apakah berulang atau sekali, dan konsekuensi bila opsi tidak diambil.

### Diubah
- `SKILL.md` langkah 3 pada bagian Analisis: perbandingan minimal dua alternatif kini wajib, bukan
  "bila memberi nilai bagi keputusan".
- `references/model-pengawasan-bpkp.md` bagian 5: perbandingan opsi wajib disertai konsekuensi
  anggaran tiap opsi.
- `references/siklus-kebijakan.md`: perbandingan opsi kini wajib pada semua tahap. Tahap penyusunan
  agenda, penetapan, dan pelaksanaan sebelumnya menyatakan perbandingan opsi tidak perlu; ketiganya
  diperbaiki. Yang berubah antar tahap adalah kedalaman perbandingan, bukan ada atau tidaknya.

### Catatan
- Perbaikan pada `siklus-kebijakan.md` membatalkan sebagian anjuran versi 1.4.0. Anjuran lama
  berpotensi menghasilkan naskah yang hanya menyodorkan satu jalan.

## [1.4.0]

### Ditambahkan
- `references/siklus-kebijakan.md`: lima tahap siklus kebijakan (Howlett dan Ramesh, 2003),
  ciri bukti tiap tahap, bentuk naskah yang sesuai, dan tabel penekanan bagian naskah per tahap.
- `SKILL.md`: bagian "Tentukan tahap siklus kebijakan" sebelum penetapan pembaca, agar bentuk
  naskah ditentukan lebih dahulu. Bila tahap tidak disebut pengguna, agen menyimpulkannya dari
  keputusan yang diminta dan menyatakan simpulan itu untuk dibetulkan.

### Catatan
- Tahap tidak mengubah sistematika PerLAN. Yang berubah adalah penekanan bagian dan bentuk
  rekomendasi. Pada semua tahap, aturan tetap: satu pertanyaan kebijakan, keputusan dalam
  kewenangan pembaca, dan setiap angka disertai periode serta penyebut.

## [1.3.2]

### Ditambahkan
- `scripts/policy_brief_to_docx.py`: dukungan tautan Markdown `[label](url)` sebagai
  hyperlink Word berwarna biru dan bergaris bawah. Sebelumnya tautan tercetak mentah
  beserta URL-nya.
- Penghitung `tautan` pada keluaran skrip, dengan peringatan bila ada tautan yang gagal
  dibuat dan ditulis sebagai teks.
- `PANDUAN.md`: panduan penggunaan untuk manusia, mencakup cara memasang, contoh perintah,
  arti keluaran skrip, enam hal yang perlu diperiksa sebelum menyerahkan, dan kesalahan yang
  sering terjadi.

### Diperbaiki
- Pola `INLINE` memakai grup tangkap di dalam, sehingga `re.split` menyisipkan isi grup
  sebagai potongan teks dan merusak seluruh paragraf. Diganti pola tanpa grup, dengan
  ekstraksi label dan URL melalui `LINK_GROUP` terpisah.
- Pencocokan tautan memakai `match`, yang hanya berlaku di awal potongan sehingga tautan
  di tengah kalimat gagal dikenali. Diganti `fullmatch` dengan pola berjangkar.

### Diuji
Konversi dijalankan pada lingkungan Windows dengan `uv` dan `python-docx` 1.2.0, memakai
`uji-referensi.md` (4.217 karakter, 23 tautan, 1 tabel). Hasil yang terverifikasi:

- seluruh 23 tautan tampil sebagai hyperlink biru bergaris bawah di Word;
- tautan di tengah kalimat, di akhir kalimat, dan dua tautan dalam satu paragraf terbentuk;
- tautan yang bergabung dengan teks tebal terbentuk;
- tautan di dalam sel tabel terbentuk;
- struktur Referensi Utama dengan subbagian Dasar hukum dan Sumber data ter-render.

## [1.3.1]

### Diubah
- `scripts/policy_brief_to_docx.py`: mencetak hitungan hasil konversi (heading, paragraf,
  butir, bernomor, tabel, pemisah halaman) dan keluar dengan kode 3 disertai peringatan bila
  berkas masukan memuat baris berpipa tetapi tidak ada tabel yang terbentuk.

### Diuji
Konversi dijalankan pada lingkungan Windows dengan `uv` dan `python-docx` 1.2.0, memakai
naskah `policy-brief-aset-tanah.md` (12.861 karakter, 22 heading, tabel 4 kolom x 3 baris,
4 butir, 3 langkah bernomor, 1 pemisah halaman). Hasil yang terverifikasi:

- tabel terbentuk sebagai tabel bergaris, bukan teks berpipa;
- teks di dalam sel tidak berganda;
- nomor halaman pada footer tampil sebagai angka;
- daftar butir dan daftar bernomor memakai gaya bawaan Word.

## [1.3.0]

### Ditambahkan
- `scripts/policy_brief_to_docx.py`: konversi Markdown ke .docx memakai python-docx.
  Opsional dan tidak diperlukan untuk menyusun naskah.
- `SKILL.md`: bagian "Keluaran berkas (opsional)" yang memeriksa ketersediaan `uv`
  lebih dahulu dan menyatakan bahwa keluaran teks tetap sah bila shell tidak tersedia.

### Catatan
- Bagian prosa tetap mandiri. Tanpa `uv`, seluruh alur penyusunan naskah berjalan
  seperti sebelumnya; hanya konversi .docx yang tidak tersedia.

## [1.2.0]

### Diubah
- `references/pola-bahasa-id.md` disusun ulang berdasarkan dua naskah pembanding:
  Catatan Kebijakan PSKK UGM No. 2/Oktober/2026 dan sebuah policy brief 10 halaman tentang
  tata kelola PPYBB.
- Tambah gerbang register di awal berkas: naskah formal tidak dipendekkan, hanya kalimat yang
  tidak menambah fakta yang dibuang.
- Pola "deret tiga yang dipaksakan" diperluas menjadi "daftar yang lebih panjang daripada bukti".
- Pola nominalisasi diberi uji: konsep yang dianalisis dibiarkan, pemanis dipotong.
- Hapus tanda pisah panjang dan huruf tebal dari daftar sasaran.
- Tambah anafora struktural dan bagian pemeriksaan mekanis.

## [1.1.0]

### Ditambahkan
- `references/pola-bahasa-id.md`: daftar periksa pola bahasa Indonesia yang menandai naskah
  mesin.

### Diubah
- `SKILL.md`: instruksi "Baca ulang untuk merapikan pola kalimat" merujuk daftar periksa
  tersebut.

## [1.0.0]

### Ditambahkan
- Versi awal: `SKILL.md` dan lima berkas rujukan.
