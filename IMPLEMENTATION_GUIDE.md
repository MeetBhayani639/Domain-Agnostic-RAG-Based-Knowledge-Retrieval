# Implementation Guide: Master's Level Feature Development

## Quick Start: Which Features First?

**If you have 4 weeks:** Focus on Core 3
1. Evaluation metrics module
2. Baseline implementations  
3. Hybrid retrieval + Cross-encoder reranking

**If you have 8 weeks:** Add Advanced 2
4. Uncertainty quantification
5. Fine-tuning (embedding OR LLM)

**If you have 12+ weeks:** Add everything
6. Explainability module
7. Ablation framework
8. Human evaluation study

---

## 1. EVALUATION METRICS MODULE

Create: `src/evaluation.py`

```python
import numpy as np
from typing import List, Dict, Tuple
from sklearn.metrics import precision_recall_fscore_support, ndcg_score
import nltk
from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
from nltk.translate.meteor_score import meteor_score
from rouge_score import rouge_scorer
from sentence_transformers import CrossEncoder
import logging

logger = logging.getLogger(__name__)

class RetrievalMetrics:
    """Comprehensive retrieval evaluation metrics"""
    
    @staticmethod
    def mean_reciprocal_rank(rankings: List[List[int]], k: int = 10) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR)
        
        Args:
            rankings: List of ranking lists, where position of 1 indicates relevant item
            k: Cutoff for MRR calculation
            
        Returns:
            MRR score (0-1)
        """
        reciprocal_ranks = []
        for ranking in rankings:
            for i, is_relevant in enumerate(ranking[:k]):
                if is_relevant == 1:
                    reciprocal_ranks.append(1.0 / (i + 1))
                    break
            else:
                reciprocal_ranks.append(0.0)
        return np.mean(reciprocal_ranks)
    
    @staticmethod
    def normalized_discounted_cumulative_gain(
        relevance_scores: List[List[float]], k: int = 10
    ) -> float:
        """
        Calculate NDCG (Normalized Discounted Cumulative Gain)
        
        Args:
            relevance_scores: List of relevance score lists (higher = more relevant)
            k: Cutoff
            
        Returns:
            NDCG score (0-1)
        """
        dcgs = []
        for scores in relevance_scores:
            # Calculate DCG
            dcg = sum(score / np.log2(i + 2) for i, score in enumerate(scores[:k]))
            
            # Calculate IDCG (ideal DCG)
            ideal_scores = sorted(scores, reverse=True)
            idcg = sum(
                score / np.log2(i + 2) for i, score in enumerate(ideal_scores[:k])
            )
            
            # Calculate NDCG
            ndcg = dcg / idcg if idcg > 0 else 0.0
            dcgs.append(ndcg)
        
        return np.mean(dcgs)
    
    @staticmethod
    def mean_average_precision(
        relevance_scores: List[List[int]], k: int = 10
    ) -> float:
        """
        Calculate Mean Average Precision (MAP)
        
        Args:
            relevance_scores: Binary relevance labels
            k: Cutoff
            
        Returns:
            MAP score (0-1)
        """
        maps = []
        for scores in relevance_scores:
            precisions = []
            num_relevant = 0
            for i, is_relevant in enumerate(scores[:k]):
                if is_relevant == 1:
                    num_relevant += 1
                    precision = num_relevant / (i + 1)
                    precisions.append(precision)
            
            ap = np.mean(precisions) if precisions else 0.0
            maps.append(ap)
        
        return np.mean(maps)
    
    @staticmethod
    def precision_at_k(rankings: List[List[int]], k: int = 5) -> float:
        """Precision@K: fraction of top-K results that are relevant"""
        precisions = []
        for ranking in rankings:
            num_relevant = sum(ranking[:k])
            precision = num_relevant / k if k > 0 else 0.0
            precisions.append(precision)
        return np.mean(precisions)
    
    @staticmethod
    def recall_at_k(
        rankings: List[List[int]], k: int = 5, total_relevant: List[int] = None
    ) -> float:
        """Recall@K: fraction of all relevant items found in top-K"""
        recalls = []
        for i, ranking in enumerate(rankings):
            num_relevant = sum(ranking[:k])
            total_rel = total_relevant[i] if total_relevant else sum(ranking)
            recall = num_relevant / total_rel if total_rel > 0 else 0.0
            recalls.append(recall)
        return np.mean(recalls)
    
    @staticmethod
    def success_at_k(rankings: List[List[int]], k: int = 5) -> float:
        """Success@K: fraction of queries with at least one relevant result in top-K"""
        successes = [1.0 if sum(ranking[:k]) > 0 else 0.0 for ranking in rankings]
        return np.mean(successes)


class GenerationMetrics:
    """Response generation quality metrics"""
    
    @staticmethod
    def bleu_score(hypothesis: str, references: List[str]) -> float:
        """
        BLEU score for response quality
        Higher is better (0-1, typically 0.3-0.5 for generation)
        """
        smooth = SmoothingFunction().method4
        hyp_tokens = hypothesis.lower().split()
        ref_tokens_list = [ref.lower().split() for ref in references]
        
        # Use bigrams for better medical terminology matching
        return sentence_bleu(
            ref_tokens_list, hyp_tokens, weights=(0.5, 0.5), smoothing_function=smooth
        )
    
    @staticmethod
    def rouge_score(hypothesis: str, reference: str) -> Dict[str, float]:
        """
        ROUGE scores (ROUGE-1, ROUGE-2, ROUGE-L)
        Good metric for summarization-like tasks
        """
        scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"])
        scores = scorer.score(reference, hypothesis)
        
        return {
            "rouge1": scores["rouge1"].fmeasure,
            "rouge2": scores["rouge2"].fmeasure,
            "rougeL": scores["rougeL"].fmeasure,
        }
    
    @staticmethod
    def meteor_score(hypothesis: str, reference: str) -> float:
        """
        METEOR: Metric for Evaluation of Translation with Explicit ORdering
        Good for semantic similarity
        """
        return meteor_score(reference.split(), hypothesis.split())
    
    @staticmethod
    def bertscore(
        hypothesis: str, reference: str, model_name: str = "all-MiniLM-L6-v2"
    ) -> float:
        """
        BERTScore: Uses contextual embeddings to compute F1 score
        Correlates well with human judgments
        """
        from sentence_transformers import SentenceTransformer, util
        
        model = SentenceTransformer(model_name)
        hyp_emb = model.encode(hypothesis, convert_to_tensor=True)
        ref_emb = model.encode(reference, convert_to_tensor=True)
        
        # Cosine similarity as proxy for semantic similarity
        return float(util.pytorch_cos_sim(hyp_emb, ref_emb)[0][0])
    
    @staticmethod
    def semantic_similarity(hypothesis: str, reference: str) -> float:
        """Normalized semantic similarity using embeddings"""
        from sentence_transformers import SentenceTransformer, util
        
        model = SentenceTransformer("all-MiniLM-L6-v2")
        hyp_emb = model.encode(hypothesis, convert_to_tensor=True)
        ref_emb = model.encode(reference, convert_to_tensor=True)
        
        sim = util.pytorch_cos_sim(hyp_emb, ref_emb)[0][0]
        # Normalize to 0-1 range
        return float((sim + 1) / 2)
    
    @staticmethod
    def factuality_score(
        response: str, source_documents: List[str], threshold: float = 0.6
    ) -> float:
        """
        Measure factuality: how much of response is covered by source documents
        Uses semantic similarity to measure entailment
        """
        from sentence_transformers import SentenceTransformer, util
        
        model = SentenceTransformer("all-MiniLM-L6-v2")
        response_emb = model.encode(response, convert_to_tensor=True)
        
        # Check similarity with each source document
        similarities = []
        for doc in source_documents:
            doc_emb = model.encode(doc, convert_to_tensor=True)
            sim = util.pytorch_cos_sim(response_emb, doc_emb)[0][0]
            similarities.append(float(sim))
        
        # Factuality = average similarity to source docs (capped at max)
        if similarities:
            return np.mean(similarities)
        return 0.0
    
    @staticmethod
    def hallucination_detection(
        response: str, source_documents: List[str], nli_model: str = "deberta-large-mnli"
    ) -> float:
        """
        Detect hallucinations using Natural Language Inference (NLI)
        Returns: probability that response is supported by sources (0-1)
        
        Implementation note: Would need NLI model fine-tuned for medical domain
        For now, use embedding-based approach as approximation
        """
        # Simplified version: use semantic similarity
        # For production, integrate with NLI model
        from sentence_transformers import SentenceTransformer, util
        
        model = SentenceTransformer("all-MiniLM-L6-v2")
        response_emb = model.encode(response, convert_to_tensor=True)
        
        # Find max similarity to any source document
        max_similarity = 0.0
        for doc in source_documents:
            doc_emb = model.encode(doc, convert_to_tensor=True)
            sim = float(util.pytorch_cos_sim(response_emb, doc_emb)[0][0])
            max_similarity = max(max_similarity, sim)
        
        # Normalize to 0-1 (lower = more hallucination)
        return (max_similarity + 1) / 2


class SystemMetrics:
    """System performance and efficiency metrics"""
    
    def __init__(self):
        self.query_times = []
        self.memory_usage = []
    
    def record_query_time(self, time_ms: float):
        """Record query latency"""
        self.query_times.append(time_ms)
    
    def record_memory_usage(self, memory_mb: float):
        """Record memory consumption"""
        self.memory_usage.append(memory_mb)
    
    def latency_percentiles(self) -> Dict[str, float]:
        """Calculate latency percentiles"""
        if not self.query_times:
            return {}
        
        sorted_times = sorted(self.query_times)
        return {
            "p50": np.percentile(sorted_times, 50),
            "p95": np.percentile(sorted_times, 95),
            "p99": np.percentile(sorted_times, 99),
            "mean": np.mean(sorted_times),
            "std": np.std(sorted_times),
            "min": np.min(sorted_times),
            "max": np.max(sorted_times),
        }
    
    def throughput(self, time_window_seconds: float = 60) -> float:
        """Calculate throughput (queries per second)"""
        if time_window_seconds <= 0:
            return 0.0
        return len(self.query_times) / (sum(self.query_times) / 1000 / time_window_seconds)
    
    def memory_statistics(self) -> Dict[str, float]:
        """Memory usage statistics"""
        if not self.memory_usage:
            return {}
        
        return {
            "mean_mb": np.mean(self.memory_usage),
            "max_mb": np.max(self.memory_usage),
            "std_mb": np.std(self.memory_usage),
        }


class HumanEvaluationMetrics:
    """Metrics for human evaluation studies"""
    
    @staticmethod
    def inter_rater_agreement(evaluator_scores: List[List[int]]) -> Dict[str, float]:
        """
        Calculate inter-rater agreement (Cohen's kappa, Fleiss's kappa)
        
        Args:
            evaluator_scores: List of [evaluator1_scores, evaluator2_scores, ...]
        """
        from statsmodels.stats.inter_rater import cohen_kappa_score, fleiss_kappa
        
        metrics = {}
        
        # Pairwise Cohen's kappa (for 2 evaluators)
        if len(evaluator_scores) == 2:
            metrics["cohens_kappa"] = cohen_kappa_score(
                evaluator_scores[0], evaluator_scores[1]
            )
        
        # Fleiss's kappa (for multiple evaluators)
        if len(evaluator_scores) > 2:
            # Convert to required format
            data = np.array(evaluator_scores).T  # Transpose to [items, evaluators]
            try:
                metrics["fleiss_kappa"] = fleiss_kappa(data)
            except Exception as e:
                logger.warning(f"Could not compute Fleiss's kappa: {e}")
        
        # Krippendorff's alpha (most robust)
        try:
            import krippendorff
            
            metrics["krippendorff_alpha"] = krippendorff.alpha(
                np.array(evaluator_scores)
            )
        except ImportError:
            logger.warning("krippendorff not installed")
        
        return metrics
    
    @staticmethod
    def average_scores(
        evaluator_ratings: List[List[float]], metric_name: str = "relevance"
    ) -> Dict[str, float]:
        """Calculate average ratings across evaluators"""
        scores_array = np.array(evaluator_ratings)
        
        return {
            f"{metric_name}_mean": np.mean(scores_array),
            f"{metric_name}_std": np.std(scores_array),
            f"{metric_name}_min": np.min(scores_array),
            f"{metric_name}_max": np.max(scores_array),
        }
    
    @staticmethod
    def preference_statistics(preferences: List[str]) -> Dict[str, float]:
        """
        Analyze A/B preference judgments
        
        Args:
            preferences: List of preference labels ['A', 'B', 'Tie']
        """
        from collections import Counter
        
        counts = Counter(preferences)
        total = len(preferences)
        
        return {
            "preference_A_percent": counts.get("A", 0) / total * 100,
            "preference_B_percent": counts.get("B", 0) / total * 100,
            "tie_percent": counts.get("Tie", 0) / total * 100,
        }


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Example: Evaluate retrieval
    rankings = [
        [1, 0, 1, 0, 0],  # Query 1: relevant, not, relevant, not, not
        [0, 1, 0, 0, 1],  # Query 2
        [1, 1, 0, 1, 0],  # Query 3
    ]
    
    retrieval_metrics = RetrievalMetrics()
    print("=== RETRIEVAL METRICS ===")
    print(f"MRR@10: {retrieval_metrics.mean_reciprocal_rank(rankings, k=10):.4f}")
    print(f"Precision@3: {retrieval_metrics.precision_at_k(rankings, k=3):.4f}")
    print(f"Recall@5: {retrieval_metrics.recall_at_k(rankings, k=5):.4f}")
    print(f"Success@3: {retrieval_metrics.success_at_k(rankings, k=3):.4f}")
    
    # Example: Evaluate generation
    hypothesis = "Diabetes is a metabolic disorder affecting blood sugar regulation"
    reference = "Diabetes mellitus is characterized by high blood glucose levels"
    sources = [
        "Diabetes mellitus is a group of metabolic diseases",
        "High blood sugar is a hallmark of diabetes"
    ]
    
    gen_metrics = GenerationMetrics()
    print("\n=== GENERATION METRICS ===")
    print(f"BERTScore: {gen_metrics.bertscore(hypothesis, reference):.4f}")
    print(f"Semantic Similarity: {gen_metrics.semantic_similarity(hypothesis, reference):.4f}")
    print(f"ROUGE-L: {gen_metrics.rouge_score(hypothesis, reference)['rougeL']:.4f}")
    
    # Example: System metrics
    sys_metrics = SystemMetrics()
    for time_ms in [150, 200, 180, 250, 210]:
        sys_metrics.record_query_time(time_ms)
    
    print("\n=== SYSTEM METRICS ===")
    print(f"Latency P95: {sys_metrics.latency_percentiles()['p95']:.1f}ms")
    print(f"Mean Latency: {sys_metrics.latency_percentiles()['mean']:.1f}ms")
```

---

## 2. HYBRID RETRIEVAL WITH CROSS-ENCODER

Create: `src/hybrid_retriever.py`

```python
import numpy as np
from typing import List, Tuple, Dict
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder, util
import logging

logger = logging.getLogger(__name__)


class HybridRetriever:
    """
    Combine lexical (BM25) and semantic (dense embeddings) retrieval.
    Uses Reciprocal Rank Fusion (RRF) to combine rankings.
    """
    
    def __init__(
        self,
        documents: List[str],
        embedding_model: str = "all-MiniLM-L6-v2",
        cross_encoder_model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2",
        alpha: float = 0.5,  # Weight for semantic vs lexical
        k: int = 10,  # Number of results to return
    ):
        """
        Initialize hybrid retriever
        
        Args:
            documents: List of documents to index
            embedding_model: Sentence-Transformer model for dense retrieval
            cross_encoder_model: Cross-encoder for reranking
            alpha: Weight for semantic (1-alpha for lexical)
            k: Number of results to return
        """
        self.documents = documents
        self.k = k
        self.alpha = alpha
        
        # Initialize BM25 (lexical retriever)
        self.bm25 = BM25Okapi([doc.split() for doc in documents])
        logger.info("Initialized BM25 retriever")
        
        # Initialize dense retriever (semantic)
        self.embedder = SentenceTransformer(embedding_model)
        self.document_embeddings = self.embedder.encode(
            documents, convert_to_tensor=True
        )
        logger.info(f"Encoded {len(documents)} documents for dense retrieval")
        
        # Initialize cross-encoder for reranking
        self.cross_encoder = CrossEncoder(cross_encoder_model)
        logger.info("Initialized cross-encoder for reranking")
    
    def bm25_search(self, query: str, top_k: int = 100) -> List[Tuple[int, float]]:
        """
        Lexical search using BM25
        
        Returns:
            List of (document_index, bm25_score) tuples
        """
        scores = self.bm25.get_scores(query.split())
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        return [(idx, scores[idx]) for idx in top_indices]
    
    def dense_search(self, query: str, top_k: int = 100) -> List[Tuple[int, float]]:
        """
        Semantic search using dense embeddings
        
        Returns:
            List of (document_index, cosine_similarity) tuples
        """
        query_embedding = self.embedder.encode(query, convert_to_tensor=True)
        similarities = util.pytorch_cos_sim(query_embedding, self.document_embeddings)[0]
        
        top_k_values, top_k_indices = similarities.topk(k=min(top_k, len(self.documents)))
        
        return [(int(idx), float(score)) for idx, score in zip(top_k_indices, top_k_values)]
    
    def reciprocal_rank_fusion(
        self,
        bm25_results: List[Tuple[int, float]],
        dense_results: List[Tuple[int, float]],
        k: int = 60,  # RRF parameter
    ) -> Dict[int, float]:
        """
        Combine BM25 and dense results using Reciprocal Rank Fusion (RRF)
        
        RRF formula: score(d) = sum(1 / (k + rank(d)))
        """
        fused_scores = {}
        
        # Add BM25 contributions
        for rank, (doc_idx, score) in enumerate(bm25_results):
            rrf_score = 1.0 / (k + rank + 1)
            fused_scores[doc_idx] = fused_scores.get(doc_idx, 0) + rrf_score
        
        # Add dense contributions
        for rank, (doc_idx, score) in enumerate(dense_results):
            rrf_score = 1.0 / (k + rank + 1)
            fused_scores[doc_idx] = fused_scores.get(doc_idx, 0) + rrf_score
        
        return fused_scores
    
    def weighted_fusion(
        self,
        bm25_results: List[Tuple[int, float]],
        dense_results: List[Tuple[int, float]],
    ) -> Dict[int, float]:
        """
        Combine using weighted average (alternative to RRF)
        Formula: score(d) = alpha * dense_score + (1-alpha) * bm25_score
        """
        fused_scores = {}
        
        # Normalize and add BM25 scores
        if bm25_results:
            max_bm25 = max(score for _, score in bm25_results)
            for doc_idx, score in bm25_results:
                norm_score = score / max_bm25 if max_bm25 > 0 else 0
                fused_scores[doc_idx] = (1 - self.alpha) * norm_score
        
        # Normalize and add dense scores
        if dense_results:
            max_dense = max(score for _, score in dense_results)
            for doc_idx, score in dense_results:
                norm_score = score / max_dense if max_dense > 0 else 0
                fused_scores[doc_idx] = fused_scores.get(doc_idx, 0) + self.alpha * norm_score
        
        return fused_scores
    
    def cross_encoder_rerank(
        self, query: str, documents: List[str], top_k: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Rerank documents using cross-encoder (more accurate but slower)
        
        Cross-encoders are more powerful than bi-encoders because they
        consider the query-document pair jointly
        """
        if not documents:
            return []
        
        # Prepare query-document pairs
        query_doc_pairs = [(query, doc) for doc in documents]
        
        # Score all pairs
        scores = self.cross_encoder.predict(query_doc_pairs)
        
        # Sort by score (descending)
        ranked_indices = np.argsort(scores)[::-1][:top_k]
        
        return [(int(idx), float(scores[idx])) for idx in ranked_indices]
    
    def search(
        self,
        query: str,
        use_reranking: bool = True,
        return_scores: bool = False,
    ) -> List[str]:
        """
        Full hybrid search pipeline:
        1. BM25 search (fast, lexical)
        2. Dense search (semantic)
        3. Fuse results using RRF
        4. Optional: Rerank with cross-encoder
        
        Returns:
            List of top-k retrieved documents
        """
        # Step 1: Parallel retrieval from both methods
        logger.info(f"Querying: {query}")
        bm25_results = self.bm25_search(query, top_k=100)
        dense_results = self.dense_search(query, top_k=100)
        
        # Step 2: Fuse results
        fused_scores = self.reciprocal_rank_fusion(bm25_results, dense_results)
        
        # Sort by fused score
        sorted_docs = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)
        top_indices = [idx for idx, _ in sorted_docs[: self.k * 2]]  # Oversample for reranking
        top_documents = [self.documents[idx] for idx in top_indices]
        
        # Step 3: Optional cross-encoder reranking
        if use_reranking and len(top_documents) > 0:
            logger.info(f"Reranking {len(top_documents)} documents with cross-encoder")
            reranked = self.cross_encoder_rerank(query, top_documents, top_k=self.k)
            
            # Return top-k documents after reranking
            final_indices = [top_indices[idx] for idx, _ in reranked]
            results = [self.documents[idx] for idx in final_indices]
        else:
            results = top_documents[: self.k]
        
        return results


class QueryExpander:
    """
    Expand queries with synonyms and reformulations to improve recall.
    Especially useful for medical queries with domain-specific terminology.
    """
    
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2"):
        """Initialize query expander"""
        self.embedder = SentenceTransformer(embedding_model)
        
        # Medical synonym dictionary (simplified example)
        self.medical_synonyms = {
            "diabetes": ["diabetes mellitus", "blood sugar disorder", "hyperglycemia"],
            "hypertension": ["high blood pressure", "arterial hypertension"],
            "heart attack": ["myocardial infarction", "MI", "acute coronary syndrome"],
            "stroke": ["cerebrovascular accident", "CVA", "ischemic stroke", "hemorrhagic stroke"],
            "cancer": ["malignant neoplasm", "tumor", "carcinoma"],
            "treatment": ["therapy", "management", "intervention", "cure"],
            "symptom": ["sign", "manifestation", "indication"],
            "cause": ["etiology", "origin", "risk factor"],
        }
    
    def expand_with_synonyms(self, query: str) -> List[str]:
        """
        Expand query with medical synonyms
        
        Returns:
            List of expanded query variations
        """
        expanded = [query]  # Original query
        
        query_lower = query.lower()
        
        # Check for known medical terms
        for term, synonyms in self.medical_synonyms.items():
            if term in query_lower:
                # Add variations with synonyms
                for synonym in synonyms:
                    expanded.append(query_lower.replace(term, synonym))
        
        return list(set(expanded))  # Remove duplicates
    
    def expand_with_reformulation(self, query: str) -> List[str]:
        """
        Create alternative formulations of the query
        
        Example: "causes of diabetes" →
                 ["diabetes causes", "what causes diabetes", "diabetes etiology"]
        """
        expanded = [query]
        
        # Simple reformulation patterns
        words = query.split()
        
        # Reverse word order
        if len(words) > 1:
            expanded.append(" ".join(reversed(words)))
        
        # Add common medical prefixes
        expanded.append("what is " + query)
        expanded.append("symptoms of " + query)
        expanded.append("treatment for " + query)
        expanded.append("causes of " + query)
        
        return [q for q in expanded if len(q.split()) <= 10]  # Keep reasonable length
    
    def expand_query(self, query: str) -> List[str]:
        """
        Full query expansion pipeline
        
        Returns:
            List of expanded query variations (deduplicated)
        """
        expanded = []
        
        # Add synonym-based expansions
        expanded.extend(self.expand_with_synonyms(query))
        
        # Add reformulation-based expansions
        expanded.extend(self.expand_with_reformulation(query))
        
        # Remove duplicates while preserving order
        seen = set()
        result = []
        for q in expanded:
            q_lower = q.lower()
            if q_lower not in seen:
                seen.add(q_lower)
                result.append(q)
        
        logger.info(f"Expanded query '{query}' to {len(result)} variations")
        return result


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Sample medical documents
    docs = [
        "Diabetes mellitus is a metabolic disease characterized by elevated blood glucose levels",
        "Type 1 diabetes is an autoimmune condition where the pancreas fails to produce insulin",
        "Type 2 diabetes is typically associated with obesity and insulin resistance",
        "Treatment of diabetes includes lifestyle changes, medication, and regular monitoring",
        "Hypertension is elevated blood pressure that increases risk of heart disease",
        "Heart disease is a leading cause of mortality worldwide",
    ]
    
    # Initialize hybrid retriever
    retriever = HybridRetriever(docs, k=3)
    
    # Test queries
    test_queries = [
        "What causes diabetes?",
        "diabetes treatment options",
        "high blood pressure management",
    ]
    
    for query in test_queries:
        print(f"\n=== Query: {query} ===")
        
        # Get results
        results = retriever.search(query, use_reranking=True)
        
        print("Retrieved Documents:")
        for i, doc in enumerate(results, 1):
            print(f"{i}. {doc[:80]}...")
        
        # Test query expansion
        query_expander = QueryExpander()
        expanded = query_expander.expand_query(query)
        print(f"\nQuery Expansions: {expanded}")
```

---

## 3. UNCERTAINTY QUANTIFICATION

Create: `src/uncertainty.py`

```python
import numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer, util
import logging

logger = logging.getLogger(__name__)


class UncertaintyQuantifier:
    """
    Estimate confidence and uncertainty in retrieval and generation.
    Critical for medical applications where reliability matters.
    """
    
    def __init__(self, embedding_model: str = "all-MiniLM-L6-v2"):
        self.embedder = SentenceTransformer(embedding_model)
    
    def retrieval_confidence_from_scores(
        self,
        retrieval_scores: List[float],
        method: str = "max_margin"
    ) -> float:
        """
        Estimate confidence based on retrieval scores
        
        Methods:
        - max: Just use max score
        - margin: Difference between top-1 and top-2
        - variance: Standard deviation of top-K scores
        - entropy: Entropy of softmax scores
        """
        if not retrieval_scores:
            return 0.0
        
        sorted_scores = sorted(retrieval_scores, reverse=True)
        
        if method == "max":
            return float(sorted_scores[0])
        
        elif method == "margin":
            # Margin between best and second-best
            if len(sorted_scores) > 1:
                return float(sorted_scores[0] - sorted_scores[1])
            else:
                return float(sorted_scores[0])
        
        elif method == "variance":
            # Variance indicates uncertainty (low variance = confident)
            return 1.0 / (1.0 + np.var(sorted_scores))
        
        elif method == "entropy":
            # Normalize scores to probabilities
            scores_array = np.array(sorted_scores)
            if scores_array.sum() > 0:
                probs = scores_array / scores_array.sum()
            else:
                probs = scores_array
            
            # Calculate entropy
            entropy = -np.sum(probs * np.log(probs + 1e-10))
            # Normalize by max entropy
            max_entropy = np.log(len(probs))
            return 1.0 - (entropy / max_entropy)
        
        return 0.5  # Default
    
    def semantic_uncertainty_from_ensemble(
        self, retrieved_doc_sets: List[List[str]]
    ) -> float:
        """
        Estimate uncertainty by comparing results from multiple retrievers
        
        Args:
            retrieved_doc_sets: List of document sets from different retrievers
                               e.g., [retriever1_results, retriever2_results, ...]
        
        Returns:
            Uncertainty score (0 = certain, 1 = uncertain)
        """
        if not retrieved_doc_sets or len(retrieved_doc_sets) < 2:
            return 0.5  # No uncertainty estimation possible
        
        # Compute embeddings for all documents
        all_docs = set()
        for doc_set in retrieved_doc_sets:
            all_docs.update(doc_set)
        
        if not all_docs:
            return 1.0
        
        doc_to_idx = {doc: i for i, doc in enumerate(all_docs)}
        doc_embeddings = self.embedder.encode(list(all_docs), convert_to_tensor=True)
        
        # Create agreement matrix
        agreements = []
        for i, doc_set in enumerate(retrieved_doc_sets):
            for j, other_set in enumerate(retrieved_doc_sets[i+1:]):
                # Calculate similarity between sets
                set1_embs = doc_embeddings[[doc_to_idx[doc] for doc in doc_set]]
                set2_embs = doc_embeddings[[doc_to_idx[doc] for doc in other_set]]
                
                # Average pairwise similarity
                similarities = util.pytorch_cos_sim(set1_embs, set2_embs)
                avg_similarity = float(similarities.mean())
                agreements.append(avg_similarity)
        
        # Uncertainty = 1 - agreement
        agreement = np.mean(agreements) if agreements else 0.0
        uncertainty = 1.0 - agreement
        
        return float(max(0.0, min(1.0, uncertainty)))
    
    def generation_confidence_from_token_probs(
        self, token_log_probs: List[float]
    ) -> float:
        """
        Estimate confidence based on token-level probabilities
        
        Lower min probability = less confident overall
        Computed as harmonic mean of probabilities
        """
        if not token_log_probs:
            return 0.0
        
        # Convert log probabilities to probabilities
        probs = np.exp(np.array(token_log_probs))
        
        # Harmonic mean is more sensitive to low values
        harmonic_mean = len(probs) / np.sum(1.0 / (probs + 1e-10))
        
        return float(min(1.0, harmonic_mean))
    
    def consistency_check_with_sources(
        self,
        response: str,
        source_documents: List[str],
        nli_threshold: float = 0.5
    ) -> Dict[str, float]:
        """
        Check consistency of response with source documents
        using Natural Language Inference (NLI) concepts
        
        Returns:
            - consistency_score: How consistent with sources (0-1)
            - max_relevance: Max similarity to any source
            - avg_relevance: Average similarity to all sources
        """
        if not source_documents:
            return {
                "consistency_score": 0.5,
                "max_relevance": 0.0,
                "avg_relevance": 0.0,
            }
        
        # Encode response and sources
        response_emb = self.embedder.encode(response, convert_to_tensor=True)
        source_embs = self.embedder.encode(source_documents, convert_to_tensor=True)
        
        # Compute similarities
        similarities = util.pytorch_cos_sim(response_emb, source_embs)[0]
        similarities_np = similarities.cpu().numpy()
        
        max_relevance = float(np.max(similarities_np))
        avg_relevance = float(np.mean(similarities_np))
        
        # Consistency score: how much is explained by sources
        # Higher similarity = more consistent
        consistency_score = (max_relevance + avg_relevance) / 2
        
        return {
            "consistency_score": float(consistency_score),
            "max_relevance": float(max_relevance),
            "avg_relevance": float(avg_relevance),
        }
    
    def estimate_confidence_interval(
        self,
        predictions: List[float],
        confidence_level: float = 0.95
    ) -> Tuple[float, float]:
        """
        Estimate confidence interval for average prediction
        
        Args:
            predictions: List of similar predictions (e.g., from ensemble)
            confidence_level: e.g., 0.95 for 95% CI
        
        Returns:
            (lower_bound, upper_bound)
        """
        if len(predictions) < 2:
            return (np.mean(predictions), np.mean(predictions))
        
        mean = np.mean(predictions)
        std_err = np.std(predictions, ddof=1) / np.sqrt(len(predictions))
        
        # Use t-distribution
        from scipy import stats
        ci = stats.t.interval(confidence_level, len(predictions)-1, loc=mean, scale=std_err)
        
        return (float(ci[0]), float(ci[1]))
    
    def compute_uncertainty_score(
        self,
        retrieval_scores: List[float],
        retrieved_docs: List[str],
        response: str,
        token_log_probs: List[float] = None,
    ) -> Dict[str, float]:
        """
        Compute comprehensive uncertainty estimate
        
        Combines:
        - Retrieval uncertainty (is source document clear?)
        - Semantic uncertainty (is response consistent with sources?)
        - Generation uncertainty (is LLM confident in tokens?)
        
        Returns:
            Dictionary with multiple uncertainty estimates
        """
        uncertainties = {}
        
        # Retrieval uncertainty
        uncertainties["retrieval_uncertainty"] = 1.0 - self.retrieval_confidence_from_scores(
            retrieval_scores, method="margin"
        )
        
        # Source consistency
        consistency = self.consistency_check_with_sources(response, retrieved_docs)
        uncertainties["consistency_uncertainty"] = 1.0 - consistency["consistency_score"]
        uncertainties["consistency_score"] = consistency["consistency_score"]
        
        # Generation uncertainty
        if token_log_probs:
            uncertainties["generation_uncertainty"] = 1.0 - self.generation_confidence_from_token_probs(
                token_log_probs
            )
        
        # Overall uncertainty (average of components)
        uncertainty_components = [
            uncertainties["retrieval_uncertainty"],
            uncertainties["consistency_uncertainty"],
        ]
        if "generation_uncertainty" in uncertainties:
            uncertainty_components.append(uncertainties["generation_uncertainty"])
        
        uncertainties["overall_uncertainty"] = np.mean(uncertainty_components)
        uncertainties["overall_confidence"] = 1.0 - uncertainties["overall_uncertainty"]
        
        return uncertainties


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    quantifier = UncertaintyQuantifier()
    
    # Example 1: Retrieval confidence
    retrieval_scores = [0.85, 0.72, 0.68, 0.45]
    confidence = quantifier.retrieval_confidence_from_scores(
        retrieval_scores, method="margin"
    )
    print(f"Retrieval Confidence (margin): {confidence:.4f}")
    
    # Example 2: Consistency check
    response = "Diabetes is a metabolic disorder affecting blood sugar"
    sources = [
        "Diabetes mellitus is characterized by high blood glucose levels",
        "Type 2 diabetes is associated with insulin resistance",
    ]
    consistency = quantifier.consistency_check_with_sources(response, sources)
    print(f"\nConsistency with sources:")
    for key, val in consistency.items():
        print(f"  {key}: {val:.4f}")
    
    # Example 3: Comprehensive uncertainty
    token_log_probs = [-0.2, -0.3, -0.15, -0.5]  # Log probabilities
    uncertainties = quantifier.compute_uncertainty_score(
        retrieval_scores, sources, response, token_log_probs
    )
    print(f"\nComprehensive Uncertainty Estimate:")
    for key, val in uncertainties.items():
        print(f"  {key}: {val:.4f}")
```

---

## 4. ABLATION STUDY FRAMEWORK

Create: `src/ablation_study.py`

```python
import json
import pandas as pd
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class AblationConfig:
    """Configuration for a single ablation experiment"""
    
    name: str
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    retriever_type: str  # 'bm25', 'dense', 'hybrid'
    use_reranking: bool
    llm_model: str
    temperature: float
    max_tokens: int
    system_prompt: str
    query_expansion: bool
    top_k_retrieval: int
    
    def to_dict(self) -> Dict:
        return asdict(self)


class AblationStudy:
    """
    Framework for running systematic ablation experiments
    to understand contribution of each component
    """
    
    def __init__(self, output_dir: str = "ablation_results"):
        self.output_dir = output_dir
        self.results = []
        
        import os
        os.makedirs(output_dir, exist_ok=True)
    
    def add_result(
        self,
        config: AblationConfig,
        metrics: Dict[str, float],
        notes: str = ""
    ):
        """Add ablation study result"""
        result = {
            "timestamp": datetime.now().isoformat(),
            "config": config.to_dict(),
            "metrics": metrics,
            "notes": notes,
        }
        self.results.append(result)
        
        logger.info(f"Added result for: {config.name}")
        logger.info(f"  Metrics: {metrics}")
    
    def save_results(self, filename: str = "ablation_results.json"):
        """Save all results to JSON"""
        filepath = f"{self.output_dir}/{filename}"
        with open(filepath, "w") as f:
            json.dump(self.results, f, indent=2)
        logger.info(f"Saved results to {filepath}")
    
    def generate_results_table(self, metric_names: List[str] = None) -> pd.DataFrame:
        """
        Generate comparison table of all experiments
        
        Args:
            metric_names: Which metrics to include (default: all)
        """
        rows = []
        
        for result in self.results:
            row = {
                "Experiment": result["config"]["name"],
                "Embedding": result["config"]["embedding_model"],
                "Chunk Size": result["config"]["chunk_size"],
                "Retriever": result["config"]["retriever_type"],
                "Reranking": result["config"]["use_reranking"],
                "Query Exp": result["config"]["query_expansion"],
            }
            
            # Add metrics
            for metric_name, metric_value in result["metrics"].items():
                if metric_names is None or metric_name in metric_names:
                    row[metric_name] = round(metric_value, 4)
            
            rows.append(row)
        
        df = pd.DataFrame(rows)
        return df.sort_values("Experiment")
    
    def get_ablation_insights(self) -> Dict[str, Any]:
        """
        Analyze ablation results to find most important components
        """
        df = self.generate_results_table()
        
        insights = {}
        
        # Find best overall configuration
        if "NDCG@10" in df.columns:
            best_idx = df["NDCG@10"].idxmax()
            insights["best_configuration"] = df.iloc[best_idx]["Experiment"]
            insights["best_ndcg"] = float(df.iloc[best_idx]["NDCG@10"])
        
        # Analyze component effects
        if "Reranking" in df.columns:
            with_reranking = df[df["Reranking"] == True]
            without_reranking = df[df["Reranking"] == False]
            
            if len(with_reranking) > 0 and len(without_reranking) > 0 and "NDCG@10" in df.columns:
                reranking_effect = (
                    with_reranking["NDCG@10"].mean() - 
                    without_reranking["NDCG@10"].mean()
                )
                insights["reranking_effect"] = round(reranking_effect, 4)
        
        if "Query Exp" in df.columns:
            with_expansion = df[df["Query Exp"] == True]
            without_expansion = df[df["Query Exp"] == False]
            
            if len(with_expansion) > 0 and len(without_expansion) > 0 and "Recall@10" in df.columns:
                expansion_effect = (
                    with_expansion["Recall@10"].mean() - 
                    without_expansion["Recall@10"].mean()
                )
                insights["query_expansion_effect"] = round(expansion_effect, 4)
        
        return insights
    
    @staticmethod
    def generate_ablation_configs() -> List[AblationConfig]:
        """Generate standard set of ablation configurations"""
        configs = []
        
        # Baseline
        configs.append(AblationConfig(
            name="Baseline (Simple Dense)",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=512,
            chunk_overlap=20,
            retriever_type="dense",
            use_reranking=False,
            llm_model="groq/llama-3.1-8b",
            temperature=0.3,
            max_tokens=512,
            system_prompt="You are a medical assistant.",
            query_expansion=False,
            top_k_retrieval=5,
        ))
        
        # Component 1: Different embedders
        for embedder in ["all-mpnet-base-v2", "all-roberta-large-v1"]:
            configs.append(AblationConfig(
                name=f"Embedding Variant: {embedder}",
                embedding_model=embedder,
                chunk_size=512,
                chunk_overlap=20,
                retriever_type="dense",
                use_reranking=False,
                llm_model="groq/llama-3.1-8b",
                temperature=0.3,
                max_tokens=512,
                system_prompt="You are a medical assistant.",
                query_expansion=False,
                top_k_retrieval=5,
            ))
        
        # Component 2: Chunk sizes
        for chunk_size in [256, 512, 1024]:
            configs.append(AblationConfig(
                name=f"Chunk Size: {chunk_size}",
                embedding_model="all-MiniLM-L6-v2",
                chunk_size=chunk_size,
                chunk_overlap=20,
                retriever_type="dense",
                use_reranking=False,
                llm_model="groq/llama-3.1-8b",
                temperature=0.3,
                max_tokens=512,
                system_prompt="You are a medical assistant.",
                query_expansion=False,
                top_k_retrieval=5,
            ))
        
        # Component 3: Retriever types
        configs.append(AblationConfig(
            name="Hybrid Retriever (BM25 + Dense)",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=512,
            chunk_overlap=20,
            retriever_type="hybrid",
            use_reranking=False,
            llm_model="groq/llama-3.1-8b",
            temperature=0.3,
            max_tokens=512,
            system_prompt="You are a medical assistant.",
            query_expansion=False,
            top_k_retrieval=5,
        ))
        
        # Component 4: Reranking
        configs.append(AblationConfig(
            name="With Cross-Encoder Reranking",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=512,
            chunk_overlap=20,
            retriever_type="hybrid",
            use_reranking=True,
            llm_model="groq/llama-3.1-8b",
            temperature=0.3,
            max_tokens=512,
            system_prompt="You are a medical assistant.",
            query_expansion=False,
            top_k_retrieval=5,
        ))
        
        # Component 5: Query expansion
        configs.append(AblationConfig(
            name="With Query Expansion",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=512,
            chunk_overlap=20,
            retriever_type="hybrid",
            use_reranking=True,
            llm_model="groq/llama-3.1-8b",
            temperature=0.3,
            max_tokens=512,
            system_prompt="You are a medical assistant.",
            query_expansion=True,
            top_k_retrieval=5,
        ))
        
        # Best configuration (all components)
        configs.append(AblationConfig(
            name="Best Configuration (All Components)",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=512,
            chunk_overlap=20,
            retriever_type="hybrid",
            use_reranking=True,
            llm_model="groq/llama-3.1-8b",
            temperature=0.3,
            max_tokens=512,
            system_prompt="You are a medical assistant. Provide accurate, evidence-based responses.",
            query_expansion=True,
            top_k_retrieval=5,
        ))
        
        return configs
    
    def print_results_summary(self):
        """Print formatted results summary"""
        df = self.generate_results_table()
        
        print("\n" + "="*100)
        print("ABLATION STUDY RESULTS")
        print("="*100)
        print(df.to_string(index=False))
        print("="*100)
        
        insights = self.get_ablation_insights()
        print("\nKEY INSIGHTS:")
        for insight, value in insights.items():
            print(f"  {insight}: {value}")


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Create ablation study
    study = AblationStudy()
    
    # Generate and run standard configs
    configs = AblationStudy.generate_ablation_configs()
    
    print(f"Generated {len(configs)} ablation configurations")
    
    # Simulate running experiments and adding results
    for i, config in enumerate(configs):
        # In real scenario, would run RAG system with this config
        # and get actual metrics
        
        # Simulated metrics
        metrics = {
            "NDCG@10": 0.65 + (i * 0.02),
            "Recall@10": 0.70 + (i * 0.015),
            "Precision@3": 0.75 + (i * 0.01),
            "Latency_ms": 200 - (i * 5),  # Later components may be slower
        }
        
        study.add_result(config, metrics)
    
    # Save and display results
    study.save_results()
    study.print_results_summary()
```

---

## 5. IMPLEMENTATION PRIORITY

**Start with these (1-2 weeks):**
1. Evaluation Metrics Module
2. Hybrid Retriever + Cross-Encoder
3. Run on test dataset

**Then add (2-3 weeks):**
4. Uncertainty Quantification
5. Ablation Study Framework
6. Run full ablation studies

**Then enhance (optional, 2+ weeks):**
7. Fine-tuning components
8. Explainability module
9. Human evaluation

---

## 6. QUICK INTEGRATION WITH EXISTING CODE

**Modify `retrieve_result.py` to use new components:**

```python
from src.evaluation import RetrievalMetrics, GenerationMetrics
from src.hybrid_retriever import HybridRetriever, QueryExpander
from src.uncertainty import UncertaintyQuantifier
from src.ablation_study import AblationStudy

# In your retrieval function:
def retrieval_result(query):
    # Use hybrid retriever instead of simple search
    results, scores = hybrid_retriever.search(query, return_scores=True)
    
    # Quantify uncertainty
    uncertainty = quantifier.compute_uncertainty_score(
        retrieval_scores=scores,
        retrieved_docs=results,
        response=response
    )
    
    # Add confidence to response
    return {
        "answer": generated_answer,
        "confidence": 1 - uncertainty["overall_uncertainty"],
        "sources": results,
        "uncertainty_details": uncertainty,
    }
```

This gives you a complete framework to upgrade your project to master's level! 🎓
