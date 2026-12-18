# Predictive Sound Field Mapping & Decibel (dB) Exposure Estimation

> **Data-driven SVD-Modal Sound-Field Reconstruction for Spatial Noise-Exposure Mapping and Proactive Worker Hazard Warning**

- **Author:** Mythrayee
- **Course:** 21CSC305P – Machine Learning Project (PBL-II)
- **Baseline Reference:** Shunxi Xu, Thushara Abhayapala, Craig T. Jin, *"A Unified SVD-Modal Solution for Sparse Sound Field Reconstruction with Hybrid Spherical-Linear Microphone Arrays"*, ICASSP 2026 / arXiv:2602.03398

---

## Overview

This project builds an end-to-end acoustic signal processing and machine learning pipeline that reconstructs indoor spatial sound pressure level (dB SPL) fields from a 96-channel hybrid microphone array (64-element Spherical Microphone Array + 32-element Linear Microphone Array), segments rooms into OSHA acoustic risk zones using unsupervised clustering, and predicts worker noise hazard exposure ahead of time using a Continuous Gaussian Hidden Markov Model (HMM).

### Key Capabilities
1. **Physics-Based Sound Field Simulation (`src/acoustic_simulator.py`):** Simulates a $10 \times 8 \times 3\text{ m}$ reverberant enclosure ($RT_{60} = 0.3\text{ s}$, $\text{SNR} = 30\text{ dB}$) and computes Singular Value Decomposition (SVD) modal operators across truncation orders $K \in \{9, 16, 25\}$.
2. **Dataset Generation (`src/dataset_generator.py`):** Produces 3,240 experimental trials, a 500-point spatial room slice, and a 200-step dynamic worker exposure trajectory.
3. **Unsupervised Hazard Zone Clustering (`src/clustering.py`):** Implements K-Means++, Gaussian Mixture Models (EM), and DBSCAN from scratch in NumPy to segment Safe ($<70\text{ dB}$), Caution ($70\text{--}85\text{ dB}$), and Hazard ($>85\text{ dB}$) zones.
4. **Temporal Exposure Prediction (`src/hmm_model.py`):** Uses a 3-state Continuous Gaussian HMM with scaled Forward-Backward Baum-Welch training and Viterbi decoding to track worker trajectories and provide a **3.0-second early warning lead time** prior to hazard entry.
5. **Interactive Web Dashboard (`app.py`, `dashboard/index.html`):** Serves visualizations, live pipeline re-execution (`/api/run_pipeline`), and JSON metrics (`/api/metrics`) on `http://localhost:8050`.

---

## Project Structure

```text
adventurous-maxwell/
├── src/
│   ├── __init__.py
│   ├── acoustic_simulator.py       # 96-ch Hybrid SMA+LMA physics & SVD modal decomposition
│   ├── dataset_generator.py        # 3,240 benchmark trials, 500-pt spatial grid, 200-step trajectory
│   ├── clustering.py               # K-Means++, GMM (EM), DBSCAN, Silhouette/DB/CH metrics
│   ├── hmm_model.py                # Continuous Gaussian HMM (Forward-Backward, Baum-Welch, Viterbi)
│   ├── evaluation.py               # Clustering, temporal tracking, and array comparison benchmarks
│   └── visualizer.py               # Publication-grade SVG generator
├── data/
│   └── soundfield_exposure_dataset.csv
├── results/
│   ├── spatial_sound_field_map.svg
│   ├── clustering_segmentation.svg
│   ├── hmm_decoding_and_prediction.svg
│   ├── comparative_benchmarks.svg
│   ├── experiment_summary.json
│   ├── Project_Report_Predictive_Sound_Field_Mapping.md
│   └── Project_Report_Predictive_Sound_Field_Mapping.html
├── dashboard/
│   └── index.html                  # Interactive web dashboard UI
├── tests/
│   └── test_pipeline.py            # Unit test suite
├── run_project.py                  # Master pipeline execution script
├── app.py                          # Lightweight Python HTTP dashboard server (port 8050)
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.12+
- `numpy` and `scipy`

### 1. Run the Machine Learning Pipeline
Executes dataset generation, clustering, HMM training/decoding, comparative evaluation, and SVG generation:
```bash
python3 run_project.py
```

### 2. Launch the Interactive Dashboard
Starts the local web server on port `8050` (open `http://localhost:8050` in your browser):
```bash
python3 app.py 8050
```

### 3. Run Unit Tests
Verifies array geometry, SVD decomposition, clustering, HMM Viterbi decoding, and evaluation metrics:
```bash
python3 -m unittest discover -s tests
```

---

## Experimental Results Summary

### 1. Spatial Clustering vs. OSHA Exposure Zones
| Algorithm | Accuracy vs OSHA | Silhouette Score | Davies-Bouldin Index | Macro F1 |
| :--- | :---: | :---: | :---: | :---: |
| **Gaussian Mixture Model (GMM)** | **95.2%** | **0.369** | **0.743** | **0.657** |
| **K-Means (k-means++)** | 85.4% | 0.304 | 1.149 | 0.544 |
| **DBSCAN** | 82.4% | 0.000 | 1.000 | 0.301 |

### 2. Temporal Exposure Tracking (200-Step Worker Trajectory)
| Method | Accuracy | Macro F1 | Hazard Recall ($>85\text{ dB}$) | False Alarm Rate | Early Warning Lead Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Proposed HMM (Viterbi)** | **87.0%** | **0.866** | **88.0%** | **6.0%** | **3.0 sec** |
| **Static GMM (Non-temporal)** | 63.5% | 0.542 | 100.0% | 65.0% | 0.0 sec |
| **Instantaneous Thresholding** | 100.0% | 1.000 | 100.0% | 0.0% | 0.0 sec (reactive) |

### 3. SVD-Modal Array Reconstruction (Xu et al. Baseline)
- **Energy Map Mismatch:** Hybrid 96-ch (`11.8 dB`) vs. SMA-only 64-ch (`16.4 dB`) — **4.6 dB improvement**
- **Angular DOA Error:** Hybrid 96-ch (`14.6°`) vs. SMA-only 64-ch (`22.8°`) — **8.2° improvement**
- **Optimal Modal Order:** $K = 16$ balances energy-map fidelity ($K = 9$) and directional resolution ($K = 25$).

---

## Generated Outputs
- **Reports:** `results/Project_Report_Predictive_Sound_Field_Mapping.md` and `.html`
- **Metrics:** `results/experiment_summary.json`
- **Figures:** `results/spatial_sound_field_map.svg`, `results/clustering_segmentation.svg`, `results/hmm_decoding_and_prediction.svg`, `results/comparative_benchmarks.svg`
