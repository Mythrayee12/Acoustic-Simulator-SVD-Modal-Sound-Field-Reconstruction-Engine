"""
Clustering Algorithms Module for Spatial Acoustic Hazard Zone Segmentation.
Addresses PBL-II Project Review-2: Implementation of Clustering Algorithm (4 Marks)
Implements:
1. K-Means Clustering (with K-Means++ initialization and Elbow/Inertia tracking)
2. Gaussian Mixture Models (Expectation-Maximization soft clustering with BIC/AIC)
3. DBSCAN (Density-Based Spatial Clustering of Applications with Noise)
Includes native Silhouette, Davies-Bouldin, and Calinski-Harabasz metrics.
"""

import numpy as np

class KMeansScratch:
    """
    K-Means Clustering with K-Means++ initialization.
    Computes centroids, cluster assignments, inertia (WCSS), and convergence.
    """
    def __init__(self, n_clusters=3, max_iter=300, tol=1e-4, random_state=42):
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        self.cluster_centers_ = None
        self.labels_ = None
        self.inertia_ = None
        
    def _init_centroids_plus_plus(self, X):
        """K-Means++ initialization for faster and more stable convergence."""
        rng = np.random.RandomState(self.random_state)
        n_samples, n_features = X.shape
        centers = [X[rng.choice(n_samples)]]
        
        for _ in range(1, self.n_clusters):
            # Compute distance of each point to the closest existing center
            distances = np.min([np.sum((X - c)**2, axis=1) for c in centers], axis=0)
            probs = distances / np.sum(distances)
            next_idx = rng.choice(n_samples, p=probs)
            centers.append(X[next_idx])
            
        return np.array(centers)

    def fit(self, X):
        X = np.asarray(X, dtype=np.float64)
        n_samples = X.shape[0]
        
        centers = self._init_centroids_plus_plus(X)
        
        for iteration in range(self.max_iter):
            # E-step: Assign points to nearest centroid
            # distances shape: (n_samples, n_clusters)
            dists = np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=-1)
            labels = np.argmin(dists, axis=-1)
            
            # M-step: Update centroids
            new_centers = np.zeros_like(centers)
            for k in range(self.n_clusters):
                cluster_pts = X[labels == k]
                if len(cluster_pts) > 0:
                    new_centers[k] = np.mean(cluster_pts, axis=0)
                else:
                    new_centers[k] = centers[k]
                    
            shift = np.linalg.norm(new_centers - centers)
            centers = new_centers
            if shift < self.tol:
                break
                
        self.cluster_centers_ = centers
        dists = np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=-1)
        self.labels_ = np.argmin(dists, axis=-1)
        self.inertia_ = np.sum(np.min(dists, axis=-1)**2)
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=np.float64)
        dists = np.linalg.norm(X[:, None, :] - self.cluster_centers_[None, :, :], axis=-1)
        return np.argmin(dists, axis=-1)


class GMMScratch:
    """
    Gaussian Mixture Model (GMM) with Expectation-Maximization (EM).
    Provides soft probabilistic assignments, log-likelihood, BIC, and AIC.
    """
    def __init__(self, n_components=3, max_iter=100, tol=1e-4, reg_covar=1e-6, random_state=42):
        self.n_components = n_components
        self.max_iter = max_iter
        self.tol = tol
        self.reg_covar = reg_covar
        self.random_state = random_state
        self.weights_ = None
        self.means_ = None
        self.covariances_ = None
        self.converged_ = False
        self.log_likelihood_ = -np.inf

    def _multivariate_gaussian_pdf(self, X, mean, cov):
        """Vectorized evaluation of multivariate normal PDF."""
        n_samples, d = X.shape
        cov_reg = cov + np.eye(d) * self.reg_covar
        diff = X - mean
        try:
            inv_cov = np.linalg.inv(cov_reg)
            sign, logdet = np.linalg.slogdet(cov_reg)
            if sign <= 0:
                inv_cov = np.linalg.pinv(cov_reg)
                logdet = np.log(np.maximum(np.linalg.det(cov_reg), 1e-12))
        except np.linalg.LinAlgError:
            inv_cov = np.eye(d) / (self.reg_covar)
            logdet = d * np.log(self.reg_covar)
            
        exponent = -0.5 * np.sum(np.dot(diff, inv_cov) * diff, axis=1)
        denom = np.sqrt(((2 * np.pi) ** d) * np.exp(logdet) + 1e-12)
        return np.exp(exponent) / np.maximum(denom, 1e-12)

    def fit(self, X):
        X = np.asarray(X, dtype=np.float64)
        n_samples, d = X.shape
        rng = np.random.RandomState(self.random_state)
        
        # Initialize with K-Means
        kmeans = KMeansScratch(n_clusters=self.n_components, random_state=self.random_state).fit(X)
        self.means_ = kmeans.cluster_centers_.copy()
        self.weights_ = np.ones(self.n_components) / self.n_components
        
        # Initialize diagonal covariances based on cluster variances
        self.covariances_ = np.zeros((self.n_components, d, d))
        for k in range(self.n_components):
            pts = X[kmeans.labels_ == k]
            if len(pts) > 1:
                self.covariances_[k] = np.diag(np.var(pts, axis=0) + self.reg_covar)
            else:
                self.covariances_[k] = np.eye(d) * (np.var(X, axis=0) + self.reg_covar)
                
        prev_ll = -np.inf
        for it in range(self.max_iter):
            # E-step: Responsibilities gamma_ik = P(Z=k | X_i)
            responsibilities = np.zeros((n_samples, self.n_components))
            for k in range(self.n_components):
                responsibilities[:, k] = self.weights_[k] * self._multivariate_gaussian_pdf(X, self.means_[k], self.covariances_[k])
                
            total_prob = np.sum(responsibilities, axis=1, keepdims=True)
            log_likelihood = np.sum(np.log(np.maximum(total_prob, 1e-12)))
            responsibilities /= np.maximum(total_prob, 1e-12)
            
            # Check convergence
            if np.abs(log_likelihood - prev_ll) < self.tol:
                self.converged_ = True
                self.log_likelihood_ = log_likelihood
                break
            prev_ll = log_likelihood
            self.log_likelihood_ = log_likelihood
            
            # M-step: Update weights, means, and covariances
            Nk = np.sum(responsibilities, axis=0) + 1e-12
            self.weights_ = Nk / n_samples
            
            for k in range(self.n_components):
                resp_k = responsibilities[:, k][:, None]  # (N, 1)
                self.means_[k] = np.sum(resp_k * X, axis=0) / Nk[k]
                diff = X - self.means_[k]
                weighted_diff = diff * resp_k
                self.covariances_[k] = np.dot(weighted_diff.T, diff) / Nk[k]
                
        return self

    def predict_proba(self, X):
        X = np.asarray(X, dtype=np.float64)
        n_samples = X.shape[0]
        responsibilities = np.zeros((n_samples, self.n_components))
        for k in range(self.n_components):
            responsibilities[:, k] = self.weights_[k] * self._multivariate_gaussian_pdf(X, self.means_[k], self.covariances_[k])
        total_prob = np.sum(responsibilities, axis=1, keepdims=True)
        return responsibilities / np.maximum(total_prob, 1e-12)

    def predict(self, X):
        return np.argmax(self.predict_proba(X), axis=1)

    def compute_bic(self, X):
        """Bayesian Information Criterion (BIC): lower is better."""
        n_samples, d = X.shape
        # Free parameters: (K - 1) weights + K*d means + K*d*(d+1)/2 covariances
        k_params = (self.n_components - 1) + (self.n_components * d) + (self.n_components * d * (d + 1) // 2)
        return -2 * self.log_likelihood_ + k_params * np.log(n_samples)


class DBSCANScratch:
    """
    DBSCAN (Density-Based Spatial Clustering of Applications with Noise).
    Identifies acoustic hazard core zones and flags sparse transition zones (-1).
    """
    def __init__(self, eps=1.2, min_samples=10):
        self.eps = eps
        self.min_samples = min_samples
        self.labels_ = None

    def fit(self, X):
        X = np.asarray(X, dtype=np.float64)
        n_samples = X.shape[0]
        labels = np.full(n_samples, -1, dtype=int)
        visited = np.zeros(n_samples, dtype=bool)
        
        # Pairwise euclidean distances
        dists = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=-1)
        
        cluster_id = 0
        for i in range(n_samples):
            if visited[i]:
                continue
            visited[i] = True
            
            neighbors = np.where(dists[i] <= self.eps)[0]
            if len(neighbors) < self.min_samples:
                labels[i] = -1  # Noise / transition point
            else:
                labels[i] = cluster_id
                queue = list(neighbors)
                while len(queue) > 0:
                    neighbor = queue.pop(0)
                    if not visited[neighbor]:
                        visited[neighbor] = True
                        n_neighbors = np.where(dists[neighbor] <= self.eps)[0]
                        if len(n_neighbors) >= self.min_samples:
                            queue.extend(list(n_neighbors))
                    if labels[neighbor] == -1:
                        labels[neighbor] = cluster_id
                cluster_id += 1
                
        self.labels_ = labels
        return self


# Quantitative Clustering Evaluation Metrics (Pure NumPy)
def compute_silhouette_score(X, labels):
    """
    Computes the Mean Silhouette Coefficient (-1 to +1, higher is better).
    Measures cluster cohesion vs separation.
    """
    X = np.asarray(X, dtype=np.float64)
    labels = np.asarray(labels)
    unique_labels = np.unique(labels)
    unique_labels = unique_labels[unique_labels != -1]  # Exclude noise points
    
    if len(unique_labels) <= 1:
        return 0.0
        
    n_samples = len(X)
    s_scores = np.zeros(n_samples)
    
    # Compute pairwise Euclidean distance matrix
    dists = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=-1)
    
    for i in range(n_samples):
        c_i = labels[i]
        if c_i == -1:
            s_scores[i] = 0.0
            continue
            
        same_cluster_indices = np.where((labels == c_i) & (np.arange(n_samples) != i))[0]
        if len(same_cluster_indices) == 0:
            s_scores[i] = 0.0
            continue
        a_i = np.mean(dists[i, same_cluster_indices])
        
        # Inter-cluster distance b_i: min mean distance to other clusters
        b_i = np.inf
        for other_c in unique_labels:
            if other_c == c_i:
                continue
            other_indices = np.where(labels == other_c)[0]
            if len(other_indices) > 0:
                mean_dist = np.mean(dists[i, other_indices])
                if mean_dist < b_i:
                    b_i = mean_dist
                    
        s_scores[i] = (b_i - a_i) / max(a_i, b_i, 1e-12)
        
    return float(np.mean(s_scores))


def compute_davies_bouldin_index(X, labels):
    """
    Davies-Bouldin Index (lower is better).
    Ratio of within-cluster scatter to between-cluster separation.
    """
    X = np.asarray(X, dtype=np.float64)
    labels = np.asarray(labels)
    unique_labels = np.unique(labels)
    unique_labels = unique_labels[unique_labels != -1]
    
    k = len(unique_labels)
    if k <= 1:
        return 1.0
        
    centroids = np.array([np.mean(X[labels == c], axis=0) for c in unique_labels])
    scatters = np.array([np.mean(np.linalg.norm(X[labels == c] - centroids[idx], axis=1)) for idx, c in enumerate(unique_labels)])
    
    R_matrix = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            if i != j:
                dist_ij = np.linalg.norm(centroids[i] - centroids[j])
                R_matrix[i, j] = (scatters[i] + scatters[j]) / max(dist_ij, 1e-12)
                
    d_b_index = np.mean(np.max(R_matrix, axis=1))
    return float(d_b_index)


def compute_calinski_harabasz_index(X, labels):
    """
    Calinski-Harabasz Index / Variance Ratio Criterion (higher is better).
    Ratio of between-cluster dispersion to within-cluster dispersion.
    """
    X = np.asarray(X, dtype=np.float64)
    labels = np.asarray(labels)
    unique_labels = np.unique(labels)
    unique_labels = unique_labels[unique_labels != -1]
    
    k = len(unique_labels)
    n = len(X)
    if k <= 1 or n <= k:
        return 0.0
        
    overall_mean = np.mean(X, axis=0)
    
    # Between-group sum of squares (SSB)
    ssb = 0.0
    # Within-group sum of squares (SSW)
    ssw = 0.0
    
    for c in unique_labels:
        cluster_pts = X[labels == c]
        n_c = len(cluster_pts)
        c_mean = np.mean(cluster_pts, axis=0)
        ssb += n_c * np.sum((c_mean - overall_mean)**2)
        ssw += np.sum((cluster_pts - c_mean)**2)
        
    ssw = max(ssw, 1e-12)
    ch_score = (ssb / (k - 1)) / (ssw / (n - k))
    return float(ch_score)
