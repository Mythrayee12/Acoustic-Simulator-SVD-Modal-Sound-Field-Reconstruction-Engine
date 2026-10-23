"""
Acoustic Simulator & SVD-Modal Sound Field Reconstruction Engine.
Based on: "A Unified SVD-Modal Solution for Sparse Sound Field Reconstruction
with Hybrid Spherical-Linear Microphone Arrays" (Xu, Abhayapala & Jin, ICASSP 2026 / arXiv:2602.03398)
Extended for: Predictive Sound Field Mapping & Decibel (dB) Exposure Estimation.
"""

import numpy as np
from scipy import special

class HybridMicrophoneArray:
    """
    Hybrid Microphone Array combining:
    - 64-element Spherical Microphone Array (SMA), radius r = 0.10 m
    - 32-element Linear Microphone Array (LMA), 4x8 geometry with 0.04 m inter-element spacing
    Total channels M = 96.
    """
    def __init__(self, room_dims=(10.0, 8.0, 3.0), array_pos=(5.0, 4.0, 1.5)):
        self.room_dims = np.array(room_dims, dtype=np.float64)
        self.array_pos = np.array(array_pos, dtype=np.float64)
        self.c = 343.0  # Speed of sound in air (m/s)
        self.p0 = 20e-6  # Reference sound pressure for dB SPL (20 uPa)
        
        # Build array geometry
        self.sma_positions = self._generate_sma_geometry(n_mics=64, radius=0.10)
        self.lma_positions = self._generate_lma_geometry(n_mics=32, spacing=0.04)
        self.mic_positions = np.vstack([self.sma_positions, self.lma_positions])  # (96, 3)
        self.M = self.mic_positions.shape[0]

    def _generate_sma_geometry(self, n_mics=64, radius=0.10):
        """Spherical Fibonacci grid for uniform 64-channel SMA."""
        indices = np.arange(0, n_mics, dtype=float) + 0.5
        phi = np.arccos(1 - 2 * indices / n_mics)
        golden_ratio = (1 + 5**0.5) / 2
        theta = 2 * np.pi * indices / golden_ratio
        
        x = radius * np.sin(phi) * np.cos(theta)
        y = radius * np.sin(phi) * np.sin(theta)
        z = radius * np.cos(phi)
        return self.array_pos + np.stack([x, y, z], axis=-1)

    def _generate_lma_geometry(self, n_mics=32, spacing=0.04):
        """4 subarrays of 8 microphones along x-y axes with 4 cm spacing."""
        lma_mics = []
        # 4 branches (orthogonal cross configuration centered at array_pos)
        mics_per_arm = n_mics // 4
        offsets = (np.arange(mics_per_arm) - (mics_per_arm - 1) / 2) * spacing
        
        for dx in offsets:
            lma_mics.append([dx, 0.0, 0.0])
        for dy in offsets:
            lma_mics.append([0.0, dy, 0.0])
        for dx in offsets:
            lma_mics.append([dx * 0.707, dx * 0.707, 0.0])
        for dy in offsets:
            lma_mics.append([-dy * 0.707, dy * 0.707, 0.0])
            
        return self.array_pos + np.array(lma_mics)

    def compute_transfer_operator(self, frequency=1000.0, n_directions=128):
        """
        Compute transfer operator H(f) in C^(M x N) mapping candidate plane-wave
        arrival directions to microphone observations.
        """
        k = 2 * np.pi * frequency / self.c  # Wavenumber
        
        # Candidate plane wave arrival directions on unit sphere
        indices = np.arange(0, n_directions, dtype=float) + 0.5
        phi = np.arccos(1 - 2 * indices / n_directions)
        theta = 2 * np.pi * indices / ((1 + 5**0.5) / 2)
        
        dx = np.sin(phi) * np.cos(theta)
        dy = np.sin(phi) * np.sin(theta)
        dz = np.cos(phi)
        k_vectors = np.stack([dx, dy, dz], axis=-1)  # (N, 3)
        
        # Relative microphone displacement from array origin
        rel_mics = self.mic_positions - self.array_pos  # (M, 3)
        
        # Phase shifts: H_mn = exp(j * k * dot(r_m, d_n))
        dot_products = np.dot(rel_mics, k_vectors.T)  # (M, N)
        H = np.exp(1j * k * dot_products) / np.sqrt(n_directions)
        return H, k_vectors

    def svd_modal_decomposition(self, H, K=16):
        """
        SVD Modal Decomposition: H = U * Sigma * V^H
        Truncate to K dominant modes (e.g. K=9, 16, 25).
        Returns truncated U_K, Sigma_K, V_K and the whitened modal dictionary.
        """
        U, s, Vh = np.linalg.svd(H, full_matrices=False)
        K_actual = min(K, len(s))
        
        U_K = U[:, :K_actual]
        s_K = s[:K_actual]
        Vh_K = Vh[:K_actual, :]
        
        # Reconstructed operator with K dominant modes
        H_K = np.dot(U_K * s_K, Vh_K)
        return U_K, s_K, Vh_K, H_K

    def compute_room_spl(self, source_positions, source_powers_dB, grid_points, rt60=0.3):
        """
        Predict sound pressure level (dB SPL) at arbitrary room grid points
        using free-field + diffuse reverberant energy decay model (Sabine/Eyring).
        """
        V = np.prod(self.room_dims)
        S = 2 * (self.room_dims[0]*self.room_dims[1] + 
                 self.room_dims[1]*self.room_dims[2] + 
                 self.room_dims[0]*self.room_dims[2])
        # Sabine room absorption constant R = S * alpha / (1 - alpha)
        # rt60 = 0.161 * V / A => A = 0.161 * V / rt60
        A = 0.161 * V / max(rt60, 0.05)
        room_const = max(A, 1.0)

        spl_linear_sum = np.zeros(len(grid_points))
        
        for src_pos, p_dB in zip(source_positions, source_powers_dB):
            # Acoustic source power W in Watts
            # L_W = p_dB + constant offset
            # Sound pressure: p^2 = rho * c * W * (Q / (4 * pi * r^2) + 4 / R)
            dist = np.linalg.norm(grid_points - src_pos, axis=1)
            dist = np.maximum(dist, 0.2)  # Avoid singularity near source
            
            # Direct + reverberant sound energy density
            q_factor = 2.0  # Hemispherical / floor reflection factor
            geometric_decay = q_factor / (4 * np.pi * dist**2) + (4.0 / room_const)
            
            # Source reference intensity
            w_src = (self.p0 ** 2) * (10 ** (p_dB / 10.0))
            p_squared = w_src * geometric_decay
            spl_linear_sum += p_squared

        spl_dB = 10 * np.log10(np.maximum(spl_linear_sum / (self.p0**2), 1.0))
        return spl_dB
