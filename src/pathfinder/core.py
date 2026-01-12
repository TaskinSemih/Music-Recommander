import numpy as np
from sentence_transformers import SentenceTransformer
from pymilvus import Collection

class PathFinder:
    def __init__(self, collection: Collection, model: SentenceTransformer):
        self.collection = collection
        self.model = model

    def resolve_vector(self, query: str):
        """
        Convert a text query into a vector.
        Ideally we want the specific album vector if it exists in DB,
        otherwise fallback to encoding the query.
        """
        # 1. Encode query
        query_vec = self.model.encode([query])[0]
        
        # 2. Try to find Nearest Neighbor (Start Point)
        # We search with limit=1 to get the actual "anchor" in our database
        # This aligns the path to a real album rather than an arbitrary text point
        search_params = {"metric_type": "IP", "params": {"nprobe": 10}}
        results = self.collection.search(
            data=[query_vec],
            anns_field="embedding",
            param=search_params,
            limit=1,
            output_fields=["embedding"]
        )
        
        if results and results[0]:
            # Use the actual vector of the top match as the start point
            # Note: Depending on Milvus version, embeddings might be in result entity
            # Assuming 'embedding' field is returned if requested
            # If standard search doesn't return embedding easily, fallback to query_vec
            # But let's try to trust the query vector to be "close enough" if fetching is hard
            # For simplicity in this iteration: return query_vec 
            # (Fetching raw vector from Milvus search result requires specific config)
            pass
            
        return query_vec

    def generate_path(self, start_query: str, end_query: str, steps: int = 5):
        """
        Generates a list of albums connecting start_query to end_query.
        """
        # 1. Get Vectors
        v_start = self.resolve_vector(start_query)
        v_end = self.resolve_vector(end_query)
        
        # 2. Determine Vectors to specific albums
        # To make it cool, we explicitly find the "Start Album" and "End Album" 
        # using the API logic (Search top 1)
        # But here we just have vectors.
        
        # 3. Interpolate
        # Linear Interpolation: v(t) = start + t * (end - start)
        # Slerp (Spherical) is better for high-dim normalized vectors but Linear is often fine for quick hack
        path_albums = []
        
        # Generate T values: 0.0, 0.2, 0.4 ... 1.0
        t_values = np.linspace(0, 1, steps)
        
        path_vectors = []
        for t in t_values:
            interpolated = v_start + t * (v_end - v_start)
            # Normalize if needed (IP metric usually prefers normalized)
            # But Milvus seems to handle unnormalized if configured. 
            # Assuming model output is normalized? SentenceTransformer usually is.
            path_vectors.append(interpolated.tolist())

        # 4. Search Nearest for EACH step
        search_params = {"metric_type": "IP", "params": {"nprobe": 10}}
        results = self.collection.search(
            data=path_vectors,
            anns_field="embedding",
            param=search_params,
            limit=10, # Get more candidates to skip duplicates
            output_fields=["album_name", "artist_name"]
        )

        seen_ids = set()
        path_results = []
        
        for i, hits in enumerate(results):
            if not hits: continue
            
            # Find the first candidate that hasn't been seen yet
            chosen_hit = None
            for hit in hits:
                if hit.id not in seen_ids:
                    chosen_hit = hit
                    break
            
            # If all candidates are duplicates, stick with the top one (edge case) or skip?
            # Better to allow duplicate visual but mark it? Or just skip?
            # Let's try to pick the best available, even if duplicate, ONLY if we found nothing new
            # BUT user complained about shortness. So better to pick something new.
            # If no new candidate found, we fallback to the closest even if duplicate, 
            # OR we try to skip. Given the complaints, let's just skip if absolutely nothing new.
            
            if chosen_hit:
                seen_ids.add(chosen_hit.id)
                path_results.append({
                    "id": chosen_hit.id,
                    "title": chosen_hit.entity.get("album_name"),
                    "artist": chosen_hit.entity.get("artist_name"),
                    "distance": chosen_hit.distance,
                    "step": i + 1,
                    "total_steps": steps
                })
            
        return path_results
