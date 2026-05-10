# Laporan Perbandingan Model YOLO

Berdasarkan analisis data dari folder `runs` di direktori `TA`, berikut adalah perbandingan antara Experiment Set A dan Set B.

## Experiment Set A (500 Dataset, 100 Epochs Total)
Model-model ini dilatih menggunakan dataset baseline (500 gambar). Meskipun setiap file `results.csv` menunjukkan 20 epoch, terlihat bahwa setiap model menggunakan bobot terbaik dari model sebelumnya (misal: A12 menggunakan A11).

| Eksperimen | Precision | Recall | mAP50 | mAP50-95 | Keterangan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `exp_A_baseline7` | 0.82234 | 0.67847 | 0.77970 | 0.54086 | |
| `exp_A_baseline9` | 0.84731 | 0.72544 | 0.82218 | 0.60527 | |
| `exp_A_baseline10`| 0.88093 | 0.75656 | 0.85493 | 0.64176 | |
| `exp_A_baseline11`| 0.89024 | 0.76876 | 0.86970 | 0.66751 | |
| **`exp_A_baseline12`**| **0.91294** | **0.80618** | **0.88752** | **0.69016** | **Terbaik di Set A** |

**Model Terbaik Set A:** `exp_A_baseline12` dengan nilai mAP50 tertinggi sebesar **0.88752**.

---

## Experiment Set B (900 Dataset, Baseline A12 + 400 Dataset)
Model-model ini menggunakan bobot dari `exp_A_baseline12` sebagai titik awal dan dilatih dengan tambahan 400 dataset (Total 900 gambar).

| Eksperimen | Precision | Recall | mAP50 | mAP50-95 | Keterangan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `exp_B_baseline`  | 0.88571 | 0.72815 | 0.83292 | 0.62030 | |
| `exp_B_baseline3` | 0.78384 | 0.68468 | 0.79258 | 0.48514 | |
| `exp_B_baseline4` | 0.86369 | 0.69369 | 0.80140 | 0.53810 | |
| `exp_B_baseline10`| 0.88906 | 0.78829 | 0.87579 | 0.66485 | |
| `exp_B_baseline11`| 0.89578 | 0.78662 | 0.88009 | 0.68139 | |
| **`exp_B_baseline12`**| **0.89469** | **0.80049** | **0.88538** | **0.68974** | **Terbaik di Set B** |

**Model Terbaik Set B:** `exp_B_baseline12` dengan nilai mAP50 sebesar **0.88538**.

---

## Kesimpulan
1. **Untuk Experiment Set A (7-12):** Model terbaik adalah **`exp_A_baseline12`**. Model ini menunjukkan peningkatan konsisten dari baseline sebelumnya, mencapai akurasi tertinggi di dataset 500 gambar.
2. **Untuk Experiment Set B (3-12):** Model terbaik adalah **`exp_B_baseline12`**. Meskipun menggunakan dataset yang lebih besar (900 gambar), nilainya sangat bersaing dengan `exp_A_baseline12`, menunjukkan bahwa fine-tuning lebih lanjut memberikan hasil yang sangat stabil.

### Grafik Hasil
Anda dapat melihat grafik performa detail (Loss, Precision, Recall, mAP) pada file berikut:
- `TA/runs/exp_A_baseline12/results.png`
- `TA/runs/exp_B_baseline12/results.png`
