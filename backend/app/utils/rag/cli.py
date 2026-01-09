import argparse
import json
import hashlib
import time
from pathlib import Path

from .config import IngestConfig, QueryConfig
from .pipeline import ingest_corpus
from .query import retrieve


def _add_common_neo4j_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--neo4j-uri", default="bolt://localhost:7687")
    parser.add_argument("--neo4j-user", default="neo4j")
    parser.add_argument("--neo4j-password", default="password")
    parser.add_argument("--neo4j-database", default="neo4j")


def main() -> None:
    parser = argparse.ArgumentParser(description="Graph RAG utility")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest", help="Ingest documents from a folder")
    ingest_parser.add_argument("--source", type=Path, default=Path("data/sample_course"))
    ingest_parser.add_argument("--chunk-size", type=int, default=6, help="Sentences per chunk")
    ingest_parser.add_argument("--chunk-overlap", type=int, default=1, help="Sentence overlap between chunks")
    ingest_parser.add_argument("--top-k-tags", type=int, default=3)
    ingest_parser.add_argument("--similarity-top-k", type=int, default=3)
    ingest_parser.add_argument("--similarity-threshold", type=float, default=0.55)
    ingest_parser.add_argument("--enable-ner", action="store_true", default=True)
    ingest_parser.add_argument("--disable-ner", action="store_false", dest="enable_ner")
    ingest_parser.add_argument("--ner-model", default="dslim/bert-base-NER")
    ingest_parser.add_argument("--subject-name", default="Sample Subject")
    ingest_parser.add_argument("--default-chapter-name", default="General")
    ingest_parser.add_argument("--state-path", default=".rag_state.json", help="Path to store file hash manifest")
    ingest_parser.add_argument("--embedding-model", default="sentence-transformers/all-MiniLM-L6-v2")
    _add_common_neo4j_args(ingest_parser)

    query_parser = subparsers.add_parser("query", help="Query the graph with a natural question")
    query_parser.add_argument("question", type=str)
    query_parser.add_argument("--top-k", type=int, default=5)
    query_parser.add_argument("--hybrid", action="store_true", help="Enable hybrid vector + BM25 search")
    query_parser.add_argument("--hybrid-alpha", type=float, default=0.6, help="Weight for vector score in hybrid")
    query_parser.add_argument("--bm25-top-k", type=int, default=5, help="BM25/fulltext top-k before fusion")
    query_parser.add_argument("--embedding-model", default="sentence-transformers/all-MiniLM-L6-v2")
    _add_common_neo4j_args(query_parser)

    watch_parser = subparsers.add_parser("watch", help="Watch a folder and auto-ingest on changes")
    watch_parser.add_argument("--source", type=Path, default=Path("data/sample_course"))
    watch_parser.add_argument("--interval", type=int, default=10, help="Polling interval (seconds)")
    watch_parser.add_argument("--chunk-size", type=int, default=6)
    watch_parser.add_argument("--chunk-overlap", type=int, default=1)
    watch_parser.add_argument("--top-k-tags", type=int, default=3)
    watch_parser.add_argument("--similarity-top-k", type=int, default=3)
    watch_parser.add_argument("--similarity-threshold", type=float, default=0.55)
    watch_parser.add_argument("--enable-ner", action="store_true", default=True)
    watch_parser.add_argument("--disable-ner", action="store_false", dest="enable_ner")
    watch_parser.add_argument("--ner-model", default="dslim/bert-base-NER")
    watch_parser.add_argument("--subject-name", default="Sample Subject")
    watch_parser.add_argument("--default-chapter-name", default="General")
    watch_parser.add_argument("--state-path", default=".rag_state.json")
    watch_parser.add_argument("--embedding-model", default="sentence-transformers/all-MiniLM-L6-v2")
    _add_common_neo4j_args(watch_parser)

    args = parser.parse_args()
    if args.command == "ingest":
        config = IngestConfig(
            source_dir=args.source,
            neo4j_uri=args.neo4j_uri,
            neo4j_user=args.neo4j_user,
            neo4j_password=args.neo4j_password,
            neo4j_database=args.neo4j_database,
            embedding_model=args.embedding_model,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap,
            top_k_tags=args.top_k_tags,
            similarity_top_k=args.similarity_top_k,
            similarity_threshold=args.similarity_threshold,
            enable_ner=args.enable_ner,
            ner_model=args.ner_model,
            subject_name=args.subject_name,
            default_chapter_name=args.default_chapter_name,
            state_path=args.state_path,
        )
        result = ingest_corpus(config)
        print(json.dumps(result, indent=2))
    elif args.command == "query":
        config = QueryConfig(
            neo4j_uri=args.neo4j_uri,
            neo4j_user=args.neo4j_user,
            neo4j_password=args.neo4j_password,
            neo4j_database=args.neo4j_database,
            embedding_model=args.embedding_model,
            top_k=args.top_k,
            use_hybrid=args.hybrid,
            hybrid_alpha=args.hybrid_alpha,
            bm25_top_k=args.bm25_top_k,
        )
        results = retrieve(args.question, config)
        print(json.dumps(results, indent=2, ensure_ascii=False))
    elif args.command == "watch":
        def snapshot_signature(folder: Path) -> str:
            parts = []
            for p in sorted(folder.rglob("*")):
                if p.is_file():
                    st = p.stat()
                    parts.append(f"{p}:{st.st_mtime_ns}:{st.st_size}")
            return hashlib.sha1("\n".join(parts).encode("utf-8")).hexdigest()

        prev_sig = None
        while True:
            sig = snapshot_signature(args.source)
            if sig != prev_sig:
                config = IngestConfig(
                    source_dir=args.source,
                    neo4j_uri=args.neo4j_uri,
                    neo4j_user=args.neo4j_user,
                    neo4j_password=args.neo4j_password,
                    neo4j_database=args.neo4j_database,
                    embedding_model=args.embedding_model,
                    chunk_size=args.chunk_size,
                    chunk_overlap=args.chunk_overlap,
                    top_k_tags=args.top_k_tags,
                    similarity_top_k=args.similarity_top_k,
                    similarity_threshold=args.similarity_threshold,
                    enable_ner=args.enable_ner,
                    ner_model=args.ner_model,
                    subject_name=args.subject_name,
                    default_chapter_name=args.default_chapter_name,
                    state_path=args.state_path,
                )
                print(f"[watch] Change detected, re-ingesting from {args.source} ...", flush=True)
                result = ingest_corpus(config)
                print(json.dumps(result, indent=2))
                prev_sig = sig
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
