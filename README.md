# AWS Serverless Equipment Loans API (Track C - Week 14)

Proyek Akhir Cloud Computing Week 14 yang mengimplementasikan layanan REST API peminjaman peralatan laboratorium berbasis kontainer *serverless* di lingkungan AWS Academy Learner Lab (`us-east-1`).

## Arsitektur & Layanan
- **Compute:** Amazon Elastic Container Service (ECS) dengan tipe peluncuran **AWS Fargate** (`serverless-loans-cluster` / `loans-api-service`, `.25 vCPU`, `.5 GB` RAM)
- **Container Registry:** Amazon ECR (penyimpanan *Docker image* aplikasi)
- **Storage:** Amazon S3 (`cc-loans-bintangdanes-2026/loans_data.json`) sebagai penyimpanan persisten (*persistent object storage*)
- **Network & Security:** Security Group (`ecs-j03kfp5w`, *inbound* TCP Port `8080`) & IAM Role (`PipelineRole`)

## Struktur Repositori
- `app.py` — Aplikasi utama REST API berbasis Flask yang aktif digunakan pada kontainer Amazon ECS Fargate.
- `Dockerfile` — Konfigurasi *build* kontainer Python untuk `app.py`.
- `requirements.txt` — Daftar dependensi Python (`Flask`, `boto3`).
- `README.md` — Dokumentasi arsitektur, entitas data, *endpoint*, dan alur *deployment*.
- `lambda_function.py` — *(Deprecated / Tidak digunakan)* Prototipe kode AWS Lambda dari rancangan awal sebelum migrasi ke arsitektur kontainer ECS Fargate akibat pembatasan izin IAM pada *sandbox* AWS Academy.

## Entitas Data (`LoanItem`)
- `loan_id` (String): ID unik transaksi peminjaman (contoh: `LN-001`)
- `item_name` (String): Nama perangkat laboratorium yang dipinjam
- `borrower_name` (String): Nama peminjam
- `status` (String): Status peminjaman (`BORROWED` atau `RETURNED`)
- `loan_date` (String): Tanggal pencatatan peminjaman

## Daftar Endpoint REST API
- `GET /loans` : Mengambil dan menampilkan seluruh riwayat data peminjaman dari Amazon S3.
- `POST /loans` : Menambahkan data peminjaman baru ke Amazon S3 (dilengkapi validasi input wajib dengan respons `400 Bad Request` jika tidak valid).
- `PUT /loans/<loan_id>/return` : Memperbarui status peminjaman alat tertentu dari `BORROWED` menjadi `RETURNED`.
- `DELETE /loans/<loan_id>` : Menghapus data peminjaman berdasarkan ID.

## Alur Deployment & Pengujian
1. **Penyimpanan Persisten:** Membuat *bucket* Amazon S3 (`cc-loans-bintangdanes-2026`) sebagai tempat penyimpanan permanen `loans_data.json`.
2. **Container Build & Push:** Membangun *Docker image* dari `Dockerfile` dan `app.py`, lalu mengunggahnya (*push*) ke **Amazon ECR**.
3. **Orchestration:** Membuat *Task Definition* (`equipment-loans-api-task:1`) dan menjalankan *ECS Service* (`loans-api-service`) pada klaster `serverless-loans-cluster` dengan port terbuka `8080`.
4. **Verifikasi & Ketahanan Sistem:** Menguji operasi CRUD, validasi input (`400 Bad Request`), simulasi penghentian paksa *task* (`Exit code: 137`), pemulihan otomatis (*self-healing*) oleh **ECS Service Scheduler**, serta keutuhan data pasca-pemulihan.

## Catatan Implementasi AWS Academy Sandbox
Karena kebijakan IAM pada lingkungan *sandbox* AWS Academy Lab Project membatasi izin pembuatan fungsi AWS Lambda secara langsung (`lambda:CreateFunction`), arsitektur komputasi *serverless* **Track C** diimplementasikan menggunakan **Amazon ECS dengan AWS Fargate** yang terpisah dari penyimpanan objek **Amazon S3** (*stateless compute + persistent storage*).
