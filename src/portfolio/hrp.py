import pandas as pd
import numpy as np
import scipy.cluster.hierarchy as sch

class HRPPortfolio:
    def __init__(self, returns):
        self.returns = returns
        self.cov = returns.cov()
        self.corr = returns.corr()

    def get_quasi_diag(self, link):
        """
        Sort clustered items by distance.
        """
        link = link.astype(int)
        sort_ix = pd.Series([link[-1, 0], link[-1, 1]])
        num_items = link[-1, 3]
        
        while sort_ix.max() >= num_items:
            sort_ix.index = range(0, sort_ix.shape[0] * 2, 2)
            df0 = sort_ix[sort_ix >= num_items]
            i = df0.index
            j = df0.values - num_items
            sort_ix[i] = link[j, 0]
            df0 = pd.Series(link[j, 1], index=i + 1)
            sort_ix = pd.concat([sort_ix, df0]) # Replaced append with concat
            sort_ix = sort_ix.sort_index()
            sort_ix.index = range(sort_ix.shape[0])
            
        return sort_ix.tolist()

    def get_rec_bipart(self, cov, sort_ix):
        """
        Compute HRP allocation.
        """
        w = pd.Series(1, index=sort_ix)
        c_items = [sort_ix]
        
        while len(c_items) > 0:
            c_items = [i[j:k] for i in c_items for j, k in ((0, len(i) // 2), (len(i) // 2, len(i))) if len(i) > 1]
            
            for i in range(0, len(c_items), 2):
                c_items0 = c_items[i]
                c_items1 = c_items[i + 1]
                
                c_var0 = self.get_cluster_var(cov, c_items0)
                c_var1 = self.get_cluster_var(cov, c_items1)
                
                alpha = 1 - c_var0 / (c_var0 + c_var1)
                w[c_items0] *= alpha
                w[c_items1] *= 1 - alpha
                
        return w

    def get_cluster_var(self, cov, c_items):
        """
        Compute variance per cluster.
        """
        cov_slice = cov.loc[c_items, c_items]
        w = self.get_ivp(cov_slice).reshape(-1, 1)
        c_var = np.dot(np.dot(w.T, cov_slice), w)[0, 0]
        return c_var

    def get_ivp(self, cov):
        """
        Compute Inverse Variance Portfolio.
        """
        ivp = 1. / np.diag(cov)
        ivp /= ivp.sum()
        return ivp

    def optimize(self):
        """
        Main method to run HRP optimization.
        """
        # 1. Clustering
        dist = np.sqrt((1 - self.corr) / 2)
        link = sch.linkage(dist, 'single')
        
        # 2. Quasi-Diagonalization
        sort_ix = self.get_quasi_diag(link)
        sort_ix = self.corr.index[sort_ix].tolist()
        
        # 3. Recursive Bisection
        hrp = self.get_rec_bipart(self.cov, sort_ix)
        return hrp.sort_index()
