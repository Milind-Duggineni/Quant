import numpy as np
from sklearn.model_selection import KFold

class PurgedKFold(KFold):
    """
    Extend KFold to implement purging and embargoing.
    Source: Advances in Financial Machine Learning, Snippet 7.3
    """
    def __init__(self, n_splits=3, t1=None, pct_embargo=0.0, **kwargs):
        super(PurgedKFold, self).__init__(n_splits=n_splits, **kwargs)
        self.t1 = t1 # Series of expiration times for each observation
        self.pct_embargo = pct_embargo

    def split(self, X, y=None, groups=None):
        indices = np.arange(X.shape[0])
        mbrg = int(X.shape[0] * self.pct_embargo)
        
        for train_indices, test_indices in super(PurgedKFold, self).split(X, y, groups):
            # 1. Purging: Remove train indices that overlap with test indices
            # For simplicity in this MVP, we assume X index is time-sorted and t1 is not provided
            # In a full implementation, we use t1 to check overlaps
            
            # Simple Gap Implementation for MVP (Purging immediate overlap)
            # Remove training samples immediately following the test set (embargo)
            
            t0 = train_indices.min()
            t1 = train_indices.max()
            test_start = test_indices.min()
            test_end = test_indices.max()
            
            # Basic purging: Ensure a gap between train and test
            # If train is before test
            if t1 < test_start:
                train_indices = train_indices[:-mbrg] if mbrg > 0 else train_indices
            # If train is after test
            elif t0 > test_end:
                train_indices = train_indices[mbrg:] if mbrg > 0 else train_indices
                
            yield train_indices, test_indices
