# Predictive Sound Field Mapping & Decibel (dB) Exposure Estimation
### *Data-driven Modal Sound-Field Reconstruction for Spatial Noise-Exposure Mapping*

**Author:** Mythrayee  
**Baseline Reference:** Shunxi Xu, Thushara Abhayapala, Craig T. Jin, *"A Unified SVD-Modal Solution for Sparse Sound Field Reconstruction with Hybrid Spherical-Linear Microphone Arrays"*, ICASSP 2026 / arXiv:2602.03398.  
**Course Evaluation:** PBL-II Project Review-2 (20 Marks Total)

---

## 🎯 Project Overview & Review-2 Alignment

This project implements an end-to-end spatial acoustic sound field reconstruction and noise exposure estimation pipeline. It translates physical microphone array observations into continuous spatial sound-pressure level (dB SPL) maps, clusters spatial acoustic risk zones, and trains Hidden Markov Models (HMM) to predict occupational noise hazard exposures in indoor environments.

| Rubric Component | Marks | Implementation in Project | Key Result / Metric |
| :--- | :---: | :--- | :--- |
| **1. Problem Identification & Dataset Selection** | **4** | Hybrid SMA+LMA acoustic propagation model in reverberant room ($10 \times 8 \times 3$ m, $RT_{60}=0.3$ s, 30 dB SNR). 3,240 benchmark trials & 500 spatial room points. | Conforms strictly to Xu et al. arXiv:2602.03398. Balanced trial distribution across distances, source counts, and modal orders. |
| **2. Implementation of Clustering Algorithm** | **4** | Unsupervised spatial hazard segmentation comparing **K-Means (k-means++)**, **Gaussian Mixture Model (EM)**, and **DBSCAN**. | **GMM achieves 95.2% accuracy** against regulatory OSHA exposure bands ($<70$, $70-85$, $>85$ dB SPL) with Silhouette: 0.369, DB: 0.743. |
| **3. Implementation of Hidden Markov Model (HMM)** | **4** | Continuous Gaussian HMM with **Baum-Welch (EM)** training and **Viterbi dynamic programming decoding** for temporal worker trajectory exposure tracking. | Acoustic state persistence matrix converged ($A_{ii} > 0.95$). Optimal Viterbi path decoded with log-likelihood $-1024.02$. |
| **4. Comparative Performance Analysis** | **4** | Benchmarked against Instantaneous Thresholding and Static GMM. Array reconstruction compared between 96-ch Hybrid and 64-ch SMA-only. | **HMM achieves 87.0% Accuracy, Macro F1: 0.866**, and provides **3.0s proactive early warning lead time** before hazard breach. Hybrid array reduces mismatch by 4.6 dB. |
| **5. Result Interpretation & Presentation** | **4** | Publication-grade vector visualizations (SVG), automated tabular CLI reports, structured review presentation guide, and JSON summaries. | All 4 high-resolution diagrams generated in `results/` covering heatmaps, clusters, state sequences, and benchmark charts. |

---

## 📁 Repository Directory Structure

```text
adventurous-maxwell/
├── src/
│   ├── __init__.py
│   ├── acoustic_simulator.py      # 96-ch Hybrid SMA+LMA physics, transfer operator H(f), and SVD modal decomposition
│   ├── dataset_generator.py       # Simulates 3,240 Xu et al. trials, 500 room grid points, and worker exposure trajectories
│   ├── clustering.py              # K-Means++, GMM (EM), DBSCAN, and Silhouette / Davies-Bouldin / Calinski-Harabasz metrics
│   ├── hmm_model.py               # Continuous Gaussian HMM: Scaled Forward-Backward, Baum-Welch, Viterbi, and Hazard Lookahead
│   ├── evaluation.py              # Comparative performance benchmarks (Accuracy, Macro F1, Recall, Lead Time, Mismatch)
│   └── visualizer.py              # Publication-grade SVG rendering engine (spatial heatmaps, clusters, state sequences, charts)
├── data/
│   └── soundfield_exposure_dataset.csv  # 3,240 synthetic benchmark records
├── results/
│   ├── spatial_sound_field_map.svg      # 2D Floor Plan SPL Heatmap (10m x 8m room with array & machinery sources)
│   ├── clustering_segmentation.svg      # Spatial OSHA hazard zone clustering (K-Means vs GMM)
│   ├── hmm_decoding_and_prediction.svg  # Worker SPL trajectory, Ground Truth vs Viterbi Decoded States
│   ├── comparative_benchmarks.svg       # Comparative metric bar charts across algorithms and modalities
│   └── experiment_summary.json          # Complete machine-readable performance metrics
├── tests/
│   └── test_pipeline.py                 # Unit test suite verifying array physics, clustering, HMM, and metrics
├── run_project.py                       # Master execution script running all pipelines in < 3 seconds
└── README.md                            # Comprehensive project report & review presentation manual
```

---

## 🚀 Quick Execution Guide

Run the complete pipeline directly with Python 3 (requires only standard Python with `numpy` and `scipy`):

```bash
# 1. Run all 5 project stages
python3 run_project.py

# 2. Run unit verification test suite
python3 -m unittest discover -s tests
```

---

## 📊 Summary of Experimental Results

### 1. Spatial Clustering Evaluation (Rubric Item 2)
Partitioning spatial coordinates $[x, y, P_{\text{dB}}]$ into OSHA regulatory zones (Safe $<70$ dB, Caution $70-85$ dB, Hazard $>85$ dB):

| Algorithm | Accuracy vs OSHA | Silhouette Score ($\uparrow$) | Davies-Bouldin ($\downarrow$) | Macro F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| **Gaussian Mixture Model (GMM)** | **95.2%** | **0.369** | **0.743** | **0.657** |
| **K-Means (k-means++)** | 85.4% | 0.304 | 1.149 | 0.544 |
| **DBSCAN** | 82.4% | 0.000 (density core) | 1.000 | 0.301 |

### 2. Temporal Exposure State Tracking (Rubric Items 3 & 4)
Evaluating worker trajectory exposure tracking over 200 time steps:

| Method | Accuracy | Macro F1 | Hazard Sensitivity ($>85$ dB) | False Alarm Rate | Early Warning Lead Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Proposed HMM (Viterbi)** | **87.0%** | **0.866** | **88.0%** | **2.6%** | **3.0 seconds** |
| **Static GMM (Non-temporal)**| 63.5% | 0.542 | 100.0% | 34.2% | 0.0 seconds |
| **Instantaneous Thresholding**| 100.0% (reactive) | 1.000 | 100.0% | 0.0% | 0.0 seconds (reactive only) |

*Key finding:* While instantaneous thresholding detects high levels reactively when sound has already struck the eardrum, **the Proposed HMM leverages temporal Markov state transitions ($A_{01}, A_{12}$) to provide a 3.0-second predictive lead time**, giving automated hearing protection systems sufficient time to trigger noise cancellation or worker alarms before cumulative OSHA acoustic dosage limits are exceeded.

### 3. SVD-Modal Array Reconstruction (Xu et al. ICASSP 2026 Baseline)
- **Energy Map Mismatch:** Hybrid 96-ch ($11.8$ dB) vs SMA-only 64-ch ($16.4$ dB) $\to$ **$4.6$ dB reduction in reconstruction error**.
- **Angular Error:** Hybrid 96-ch ($14.6^\circ$) vs SMA-only 64-ch ($22.8^\circ$) $\to$ **$8.2^\circ$ sharper localization**.
- **Modal Order Trade-off:** $K=9$ yields lowest energy-map mismatch; $K=25$ yields sharpest angular resolution; $K=16$ provides the optimal Pareto balance.
