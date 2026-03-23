import json
import os
import hashlib
from datetime import datetime
from collections import defaultdict
import numpy as np

class VectorMemory:
    def __init__(self, dimension=512):
        self.dimension = dimension
        self.vectors = {}
        self.embeddings = {}
        
    def create_embedding(self, text):
        hash_obj = hashlib.sha256(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        np.random.seed(hash_int % (2**32))
        return np.random.randn(self.dimension)
    
    def store_vector(self, key, text):
        embedding = self.create_embedding(text)
        self.vectors[key] = embedding
        self.embeddings[key] = text
        
    def semantic_search(self, query_text, top_k=5):
        query_vector = self.create_embedding(query_text)
        similarities = {}
        
        for key, vector in self.vectors.items():
            similarity = np.dot(query_vector, vector) / (np.linalg.norm(query_vector) * np.linalg.norm(vector) + 1e-10)
            similarities[key] = similarity
            
        return sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:top_k]

class AdvancedMemoryManager:
    def __init__(self, storage_path='memory_db'):
        self.storage_path = storage_path
        self.long_term_memory = {}
        self.vector_memory = VectorMemory()
        os.makedirs(storage_path, exist_ok=True)
        self.load_memory()
    
    def load_memory(self):
        try:
            if os.path.exists(f'{self.storage_path}/long_term.json'):
                with open(f'{self.storage_path}/long_term.json', 'r') as f:
                    self.long_term_memory = json.load(f)
        except Exception as e:
            print(f"Error loading memory: {e}")
    
    def save_memory(self):
        try:
            with open(f'{self.storage_path}/long_term.json', 'w') as f:
                json.dump(self.long_term_memory, f, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")
    
    def remember(self, key, value):
        self.long_term_memory[key] = {'value': value, 'timestamp': datetime.now().isoformat()}
        self.vector_memory.store_vector(f"mem_{key}", str(value))
        self.save_memory()
    
    def recall(self, key):
        if key in self.long_term_memory:
            return self.long_term_memory[key]['value']
        return None
    
    def semantic_recall(self, query):
        return self.vector_memory.semantic_search(query)