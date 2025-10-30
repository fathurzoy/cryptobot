import time
import pickle
import os

class RateLimitManager:
    def __init__(self):
        self.state_file = '/home/yourusername/rate_limit_state.pkl'
        self.load_state()
        
    def load_state(self):
        """Load state dari file"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'rb') as f:
                    state = pickle.load(f)
                    self.last_run = state.get('last_run', 0)
                    self.run_count = state.get('run_count', 0)
            else:
                self.last_run = 0
                self.run_count = 0
        except:
            self.last_run = 0
            self.run_count = 0
            
    def save_state(self):
        """Save state ke file"""
        try:
            state = {
                'last_run': self.last_run,
                'run_count': self.run_count
            }
            with open(self.state_file, 'wb') as f:
                pickle.dump(state, f)
        except:
            pass
            
    def should_run_analysis(self):
        """Cek apakah boleh run analysis berdasarkan rate limit"""
        current_time = time.time()
        
        # Max 10 runs per hari
        if self.run_count >= 10:
            print("⏳ Daily limit reached, skipping...")
            return False
            
        # Minimal 2 jam antara runs
        if current_time - self.last_run < 7200:  # 2 hours
            print("⏳ Too soon since last run, skipping...")
            return False
            
        self.last_run = current_time
        self.run_count += 1
        self.save_state()
        return True