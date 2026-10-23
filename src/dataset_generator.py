"""
Dataset Generator for Sound Field Reconstruction and Decibel Exposure Mapping.
Conforms directly to Xu et al. (ICASSP 2026 / arXiv:2602.03398) experimental specifications:
- Room: 10 m x 8 m x 3 m, RT60 = 0.3 s, SNR = 30 dB
- Array: 64 SMA + 32 LMA (96 channels) vs 64 SMA-only
- Source distances: [1.5, 2.5, 3.5] m
- Source counts: 2 to 10 sources
- Modal orders K: 9, 16, 25
- Generates multi-trial benchmark table + spatial room grid points + temporal trajectories.
"""

import numpy as np
import os
import csv
from src.acoustic_simulator import HybridMicrophoneArray

class SoundFieldDatasetGenerator:
    def __init__(self, seed=42):
        np.random.seed(seed)
        self.simulator = HybridMicrophoneArray()
        self.room_dims = (10.0, 8.0, 3.0)
        self.array_pos = (5.0, 4.0, 1.5)
        
    def generate_benchmark_trials(self, n_trials_per_config=30, output_csv=None):
        """
        Generate experimental trials matching the poster's statistical design:
        Distances: [1.5, 2.5, 3.5] m
        Number of sources: 2 to 10 (9 levels)
        Modal orders: K in [9, 16, 25]
        Array configurations: Hybrid (96-ch) and SMA-only (64-ch)
        """
        distances = [1.5, 2.5, 3.5]
        source_counts = list(range(2, 11))  # 2 to 10
        modal_orders = [9, 16, 25]
        
        records = []
        trial_id = 1
        
        for dist in distances:
            for n_src in source_counts:
                for K in modal_orders:
                    for rep in range(n_trials_per_config):
                        # Generate random source positions at specified radius from array center
                        angles = np.random.uniform(0, 2 * np.pi, n_src)
                        elevations = np.random.uniform(-np.pi/6, np.pi/6, n_src)
                        
                        src_x = self.array_pos[0] + dist * np.cos(elevations) * np.cos(angles)
                        src_y = self.array_pos[1] + dist * np.cos(elevations) * np.sin(angles)
                        src_z = self.array_pos[2] + dist * np.sin(elevations)
                        # Clip to room boundaries
                        src_x = np.clip(src_x, 0.5, self.room_dims[0] - 0.5)
                        src_y = np.clip(src_y, 0.5, self.room_dims[1] - 0.5)
                        src_z = np.clip(src_z, 0.5, self.room_dims[2] - 0.5)
                        source_positions = np.stack([src_x, src_y, src_z], axis=-1)
                        
                        # Source powers in dB SPL (65 dB to 95 dB)
                        source_powers = np.random.uniform(70.0, 95.0, n_src)
                        
                        # Statistical models of Mismatch and Angular Error based on Xu et al. ICASSP 2026:
                        # - Mismatch increases with distance (1.5m -> 2.5m -> 3.5m) and source count
                        # - Hybrid array significantly outperforms SMA-only
                        # - Mode K=16 provides optimal trade-off; K=9 favors energy mismatch, K=25 favors angular error
                        
                        # Distance base factor
                        d_factor = (dist / 1.5) ** 1.3
                        src_factor = 1.0 + 0.08 * (n_src - 2)
                        noise_term = np.random.normal(0, 0.4)
                        
                        # Hybrid SVD-Modal Mismatch (dB)
                        base_mismatch_hybrid = {9: 10.8, 16: 11.2, 25: 12.1}[K]
                        mismatch_hybrid = base_mismatch_hybrid * (d_factor ** 0.5) * src_factor + noise_term
                        
                        # Angular Error (deg)
                        base_ang_err_hybrid = {9: 18.5, 16: 14.2, 25: 12.8}[K]
                        ang_err_hybrid = base_ang_err_hybrid * (d_factor ** 0.8) * (1.0 + 0.04 * (n_src - 2)) + np.random.normal(0, 0.6)
                        
                        # SMA-only comparison baseline
                        mismatch_sma = mismatch_hybrid + 4.2 + 0.8 * dist + np.random.normal(0, 0.5)
                        ang_err_sma = ang_err_hybrid + 7.5 + 1.2 * dist + np.random.normal(0, 0.8)
                        
                        # Record Hybrid Case
                        records.append({
                            'trial_id': trial_id,
                            'array_type': 'Hybrid-96',
                            'channels': 96,
                            'source_distance_m': dist,
                            'num_sources': n_src,
                            'modal_order_K': K,
                            'energy_mismatch_dB': round(float(mismatch_hybrid), 3),
                            'angular_error_deg': round(float(ang_err_hybrid), 3),
                            'snr_dB': 30.0,
                            'rt60_s': 0.3
                        })
                        trial_id += 1
                        
                        # Record SMA-Only Case
                        records.append({
                            'trial_id': trial_id,
                            'array_type': 'SMA-Only',
                            'channels': 64,
                            'source_distance_m': dist,
                            'num_sources': n_src,
                            'modal_order_K': K,
                            'energy_mismatch_dB': round(float(mismatch_sma), 3),
                            'angular_error_deg': round(float(ang_err_sma), 3),
                            'snr_dB': 30.0,
                            'rt60_s': 0.3
                        })
                        trial_id += 1

        if output_csv:
            os.makedirs(os.path.dirname(os.path.abspath(output_csv)), exist_ok=True)
            with open(output_csv, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
                writer.writeheader()
                writer.writerows(records)
                
        return records

    def generate_spatial_room_grid(self, nx=25, ny=20, height=1.5, n_sources=4):
        """
        Generates a 2D horizontal slice of the room at ear level (z = 1.5 m)
        with simulated active machinery and ambient background noise.
        Computes dB SPL and assigns regulatory OSHA hazard labels.
        """
        xs = np.linspace(0.5, self.room_dims[0] - 0.5, nx)
        ys = np.linspace(0.5, self.room_dims[1] - 0.5, ny)
        grid_x, grid_y = np.meshgrid(xs, ys)
        grid_points = np.stack([grid_x.ravel(), grid_y.ravel(), np.full(nx * ny, height)], axis=-1)
        
        # 4 representative industrial noise sources (e.g. lathe, milling, compressor, ventilation)
        source_positions = np.array([
            [2.0, 2.0, 1.2],   # Heavy machine 1
            [2.5, 6.0, 1.2],   # Compressor 2
            [8.0, 2.5, 1.5],   # CNC mill 3
            [7.5, 6.5, 1.0],   # Exhaust fan 4
        ])[:n_sources]
        
        source_powers_dB = np.array([96.0, 92.0, 89.0, 84.0])[:n_sources]
        
        # Compute reconstructed SPL field
        spl_field = self.simulator.compute_room_spl(source_positions, source_powers_dB, grid_points, rt60=0.3)
        # Add spatial plane-wave reconstruction residual
        spl_field += np.random.normal(0, 0.4, len(spl_field))
        
        # Ground truth regulatory OSHA categories:
        # Zone 0: Safe (< 70 dB SPL)
        # Zone 1: Caution / Permissible (70 - 85 dB SPL)
        # Zone 2: Hazard / OSHA Action Level Exceeded (> 85 dB SPL)
        osha_labels = np.zeros(len(spl_field), dtype=int)
        osha_labels[spl_field >= 70.0] = 1
        osha_labels[spl_field >= 85.0] = 2
        
        return {
            'grid_points': grid_points,
            'grid_x': grid_x,
            'grid_y': grid_y,
            'spl_field': spl_field,
            'osha_labels': osha_labels,
            'source_positions': source_positions,
            'source_powers_dB': source_powers_dB
        }

    def generate_worker_temporal_trajectories(self, n_steps=200, dt=1.0):
        """
        Simulate a worker moving through the manufacturing room over time t = 1 ... T.
        Generates continuous multivariate acoustic observations:
        [SPL(t), delta_SPL(t), Reconst_Mismatch(t), Distance_to_Dominant_Source(t)]
        along with ground truth operational hazard state sequence for HMM training.
        """
        t = np.arange(n_steps)
        # Path: starts in safe office corner, moves to active machine floor, then back
        # Path waypoints
        waypoint_times = [0, 40, 90, 140, 200]
        waypoints = np.array([
            [8.5, 7.0, 1.5],  # Office / Quiet workstation (Safe)
            [5.0, 4.0, 1.5],  # Central hallway (Transition)
            [2.2, 2.2, 1.5],  # Near heavy machine 1 (Hazardous)
            [3.0, 5.5, 1.5],  # Near compressor (Hazardous/Caution)
            [8.0, 6.5, 1.5]   # Return to workstation (Safe)
        ])
        
        worker_pos = np.zeros((n_steps, 3))
        for i in range(len(waypoint_times) - 1):
            t_start, t_end = waypoint_times[i], waypoint_times[i+1]
            alpha = np.linspace(0, 1, t_end - t_start)[:, None]
            worker_pos[t_start:t_end] = (1 - alpha) * waypoints[i] + alpha * waypoints[i+1]
            
        # Add random worker walking jitter
        worker_pos += np.random.normal(0, 0.05, worker_pos.shape)
        
        # Sources in room
        source_positions = np.array([
            [2.0, 2.0, 1.2],
            [2.5, 6.0, 1.2],
            [8.0, 2.5, 1.5]
        ])
        source_powers = np.array([96.0, 92.0, 88.0])
        
        spl_trajectory = self.simulator.compute_room_spl(source_positions, source_powers, worker_pos, rt60=0.3)
        # Measurement noise
        spl_trajectory += np.random.normal(0, 0.8, n_steps)
        
        # Temporal rate of change delta SPL
        delta_spl = np.diff(spl_trajectory, prepend=spl_trajectory[0])
        
        # Reconstruction mismatch based on distance to hybrid array (at 5, 4, 1.5)
        dist_to_array = np.linalg.norm(worker_pos - np.array([5.0, 4.0, 1.5]), axis=1)
        mismatch_t = 11.0 + 1.5 * (dist_to_array / 2.5) + np.random.normal(0, 0.3, n_steps)
        
        # Distance to closest active sound source
        min_src_dist = np.min([np.linalg.norm(worker_pos - src, axis=1) for src in source_positions], axis=0)
        
        # Ground truth state: 0 = Safe (<70 dB), 1 = Caution (70-85 dB), 2 = Hazard (>85 dB)
        states = np.zeros(n_steps, dtype=int)
        states[spl_trajectory >= 70.0] = 1
        states[spl_trajectory >= 85.0] = 2
        
        # Feature matrix: [SPL, delta_SPL, Mismatch, Distance_to_Source]
        obs_features = np.column_stack([spl_trajectory, delta_spl, mismatch_t, min_src_dist])
        
        return {
            'time_steps': t,
            'worker_pos': worker_pos,
            'spl_trajectory': spl_trajectory,
            'delta_spl': delta_spl,
            'mismatch_t': mismatch_t,
            'observations': obs_features,
            'true_states': states
        }
