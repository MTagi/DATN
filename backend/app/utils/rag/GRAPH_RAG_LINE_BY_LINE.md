# GraphRAG line-by-line analysis

Tai lieu nay phan tich tung dong code trong `backend/app/utils/rag`.
So dong duoc lay tu phien ban hien tai (dua tren `nl -ba`); neu code thay doi, so dong se lech.
Chu y: Giai thich tap trung vao muc dich cua tung dong va tac dong trong luong RAG.

## backend/app/utils/rag/__init__.py
Vai tro: khai bao mo ta module va danh sach export.

| Line | Giai thich |
| --- | --- |
| 1 | Docstring mo ta module RAG va muc tieu dua tai lieu giao duc vao Neo4j. |
| 2 | Bat dau danh sach `__all__` de kiem soat cac ten duoc export khi import *. |
| 3 | Muc "config" duoc export de dung cau hinh ingest/query. |
| 4 | Muc "loaders" duoc export de doc tai lieu. |
| 5 | Muc "chunker" duoc export de chia doan. |
| 6 | Muc "embeddings" duoc export de tao vector. |
| 7 | Muc "graph" duoc export de thao tac Neo4j. |
| 8 | Muc "pipeline" duoc export de ingest batch. |
| 9 | Muc "cli" duoc export de dung CLI. |
| 10 | Muc "query" duoc export de truy van. |
| 11 | Dong ngoac ket thuc danh sach. |

## backend/app/utils/rag/config.py
Vai tro: dinh nghia cau hinh ingest va query, doc bien moi truong.

| Line | Giai thich |
| --- | --- |
| 1 | Import `os` de doc bien moi truong. |
| 2 | Import `dataclass` de tao class du lieu. |
| 3 | Import `Path` de thao tac duong dan. |
| 4 | Import `Optional` de mo ta gia tri co the None. |
| 5 | Dong trong de tach khoi import. |
| 6 | Dong trong de tang do ro rang. |
| 7 | Decorator `@dataclass` tu dong tao init/eq cho class. |
| 8 | Bat dau class `IngestConfig`. |
| 9 | Docstring mo ta muc dich cau hinh ingest. |
| 10 | Dong trong giua docstring va field. |
| 11 | Field `source_dir` la thu muc tai lieu can ingest. |
| 12 | Field `neo4j_uri` luu dia chi ket noi Neo4j. |
| 13 | Field `neo4j_user` luu user ket noi. |
| 14 | Field `neo4j_password` luu mat khau ket noi. |
| 15 | Field `neo4j_database` mac dinh "neo4j". |
| 16 | Field `embedding_model` mac dinh model sentence-transformers. |
| 17 | Comment giai thich chunking theo so cau va overlap. |
| 18 | Field `chunk_size` so cau moi chunk. |
| 19 | Field `chunk_overlap` so cau chong len. |
| 20 | Field `top_k_tags` so tag TF-IDF lay. |
| 21 | Field `similarity_top_k` so canh tuong dong moi chunk. |
| 22 | Field `similarity_threshold` nguong cosine de giu canh. |
| 23 | Field `enable_ner` bat/tat NER. |
| 24 | Field `ner_model` ten model NER. |
| 25 | Field `subject_name` ten mon hoc mac dinh. |
| 26 | Field `default_chapter_name` ten chuong mac dinh. |
| 27 | Field `state_path` duong dan file state, cho phep None. |
| 28 | Dong trong tach khoi field va method. |
| 29 | Decorator `@classmethod` khai bao method class. |
| 30 | Dinh nghia `from_env` voi tham so `source_dir` tuy chon. |
| 31 | Xac dinh `base` tu tham so hoac `SOURCE_DIR`. |
| 32 | Bat dau tra ve instance `IngestConfig`. |
| 33 | Gan `source_dir` bang `base`. |
| 34 | Doc `NEO4J_URI` hoac mac dinh. |
| 35 | Doc `NEO4J_USER` hoac mac dinh. |
| 36 | Doc `NEO4J_PASSWORD` hoac mac dinh. |
| 37 | Doc `NEO4J_DATABASE` hoac mac dinh. |
| 38 | Doc `EMBEDDING_MODEL` hoac mac dinh. |
| 39 | Doc `CHUNK_SIZE`, ep kieu int. |
| 40 | Doc `CHUNK_OVERLAP`, ep kieu int. |
| 41 | Doc `TOP_K_TAGS`, ep kieu int. |
| 42 | Doc `SIMILARITY_TOP_K`, ep kieu int. |
| 43 | Doc `SIMILARITY_THRESHOLD`, ep kieu float. |
| 44 | Doc `ENABLE_NER`, chuyen chuoi thanh bool. |
| 45 | Doc `NER_MODEL`. |
| 46 | Doc `SUBJECT_NAME`. |
| 47 | Doc `DEFAULT_CHAPTER_NAME`. |
| 48 | Doc `STATE_PATH`. |
| 49 | Dong ngoac ket thuc `return cls(...)`. |
| 50 | Dong trong tach giua 2 class. |
| 51 | Dong trong de tang do ro rang. |
| 52 | Decorator `@dataclass` cho `QueryConfig`. |
| 53 | Bat dau class `QueryConfig`. |
| 54 | Docstring mo ta cau hinh truy van. |
| 55 | Dong trong. |
| 56 | Field `neo4j_uri` cho ket noi. |
| 57 | Field `neo4j_user` cho user. |
| 58 | Field `neo4j_password` cho password. |
| 59 | Field `neo4j_database` mac dinh "neo4j". |
| 60 | Field `embedding_model` mac dinh model. |
| 61 | Field `top_k` so ket qua tra ve. |
| 62 | Field `use_hybrid` bat/tat hybrid search. |
| 63 | Field `hybrid_alpha` trong so cho vector score. |
| 64 | Field `bm25_top_k` so ket qua fulltext truoc khi fuse. |
| 65 | Dong trong. |
| 66 | Decorator `@classmethod` cho `from_env`. |
| 67 | Dinh nghia `from_env` cho `QueryConfig`. |
| 68 | Bat dau tra ve instance `QueryConfig`. |
| 69 | Doc `NEO4J_URI` hoac mac dinh. |
| 70 | Doc `NEO4J_USER` hoac mac dinh. |
| 71 | Doc `NEO4J_PASSWORD` hoac mac dinh. |
| 72 | Doc `NEO4J_DATABASE` hoac mac dinh. |
| 73 | Doc `EMBEDDING_MODEL` hoac mac dinh. |
| 74 | Doc `TOP_K_RESULTS`, ep kieu int. |
| 75 | Doc `USE_HYBRID`, chuyen chuoi thanh bool. |
| 76 | Doc `HYBRID_ALPHA`, ep kieu float. |
| 77 | Doc `BM25_TOP_K`, ep kieu int. |
| 78 | Dong ngoac ket thuc `return cls(...)`. |

## backend/app/utils/rag/loaders.py
Vai tro: dinh nghia Document va doc du lieu tu file.

| Line | Giai thich |
| --- | --- |
| 1 | Import `hashlib` de tao hash cho id. |
| 2 | Import `dataclass` de dinh nghia Document. |
| 3 | Import `Path` de thao tac duong dan. |
| 4 | Import `Iterable`, `List` cho typing. |
| 5 | Dong trong. |
| 6 | Import `docx` de doc file .docx. |
| 7 | Import `PdfReader` de doc file PDF. |
| 8 | Dong trong. |
| 9 | Dong trong de tach khoi. |
| 10 | Decorator `@dataclass` cho Document. |
| 11 | Bat dau class `Document`. |
| 12 | Field `id` la hash dinh danh. |
| 13 | Field `path` luu duong dan file. |
| 14 | Field `name` luu ten file. |
| 15 | Field `text` luu noi dung text. |
| 16 | Dong trong. |
| 17 | Dong trong de tach khoi class va ham. |
| 18 | Dinh nghia `_hash_path` tao id tu duong dan. |
| 19 | Tra ve SHA1 cua string duong dan. |
| 20 | Dong trong. |
| 21 | Dong trong de tach khoi. |
| 22 | Dinh nghia `_read_text_file` doc .txt/.md. |
| 23 | Tra ve noi dung file voi utf-8. |
| 24 | Dong trong. |
| 25 | Dong trong de tach khoi. |
| 26 | Dinh nghia `_read_pdf` doc PDF. |
| 27 | Tao `PdfReader` tu duong dan. |
| 28 | Lay text moi trang, neu None thi thay bang chuoi rong. |
| 29 | Noi cac trang bang dau xuong dong. |
| 30 | Dong trong. |
| 31 | Dong trong de tach khoi. |
| 32 | Dinh nghia `_read_docx` doc file DOCX. |
| 33 | Mo document bang `docx.Document`. |
| 34 | Lay text moi paragraph. |
| 35 | Noi cac paragraph bang dau xuong dong. |
| 36 | Dong trong. |
| 37 | Dong trong de tach khoi. |
| 38 | Dinh nghia `read_document` doc 1 file. |
| 39 | Lay suffix va chuyen thanh lower. |
| 40 | Neu la .txt/.md thi doc text. |
| 41 | Goi `_read_text_file` va gan vao `text`. |
| 42 | Neu la .pdf thi doc PDF. |
| 43 | Goi `_read_pdf` va gan vao `text`. |
| 44 | Neu la .docx thi doc DOCX. |
| 45 | Goi `_read_docx` va gan vao `text`. |
| 46 | Truong hop khac. |
| 47 | Nem loi file khong ho tro. |
| 48 | Dong trong. |
| 49 | Tra ve `Document` voi id/hash va text. |
| 50 | Dong trong. |
| 51 | Dong trong de tach khoi. |
| 52 | Dinh nghia `path_to_id` doi duong dan sang id. |
| 53 | Tra ve hash cua path. |
| 54 | Dong trong. |
| 55 | Dong trong de tach khoi. |
| 56 | Dinh nghia `load_documents` doc tat ca file trong folder. |
| 57 | Lay danh sach file hop le va sap xep. |
| 58 | Dieu kien loc: file va suffix trong tap ho tro. |
| 59 | Dong ngoac dong lenh tao danh sach. |
| 60 | Doc tung file thanh `Document`. |
| 61 | Neu khong co tai lieu hop le. |
| 62 | Nem loi `FileNotFoundError`. |
| 63 | Tra ve danh sach `docs`. |

## backend/app/utils/rag/chunker.py
Vai tro: chia van ban thanh cac chunk theo cau.

| Line | Giai thich |
| --- | --- |
| 1 | Import `re` de tach chuoi bang regex. |
| 2 | Import `dataclass` de tao `Chunk`. |
| 3 | Import `List`, `Optional` cho typing. |
| 4 | Dong trong. |
| 5 | Dong trong de tach khoi. |
| 6 | Decorator `@dataclass` cho `Chunk`. |
| 7 | Bat dau class `Chunk`. |
| 8 | Field `id` la dinh danh chunk. |
| 9 | Field `doc_id` link ve document. |
| 10 | Field `text` la noi dung chunk. |
| 11 | Field `order` la thu tu trong document. |
| 12 | Field `embedding` co the None. |
| 13 | Dong trong. |
| 14 | Dong trong de tach khoi. |
| 15 | Dinh nghia `_split_paragraphs`. |
| 16 | Comment: tach doan bang dong trong. |
| 17 | Tra ve danh sach doan da strip. |
| 18 | Dong trong. |
| 19 | Dong trong de tach khoi. |
| 20 | Dinh nghia `_split_sentences`. |
| 21 | Comment: tach cau nhe, tranh deps nang. |
| 22 | Dung regex tach sau dau cau .!?. |
| 23 | Tra ve danh sach cau da strip. |
| 24 | Dong trong. |
| 25 | Dong trong de tach khoi. |
| 26 | Dinh nghia `chunk_text` tao chunk theo so cau. |
| 27 | Docstring bat dau. |
| 28 | Mo ta cach gom cau theo doan. |
| 29 | Mo ta cua so cau co overlap. |
| 30 | Chu thich chunk_size/overlap la theo cau. |
| 31 | Docstring ket thuc. |
| 32 | Tach van ban thanh danh sach doan. |
| 33 | Khoi tao danh sach `sentences`. |
| 34 | Lap qua tung doan. |
| 35 | Them cau cua doan vao `sentences`. |
| 36 | Dong trong. |
| 37 | Neu khong co cau nao. |
| 38 | Tra ve danh sach rong. |
| 39 | Dong trong. |
| 40 | Khoi tao danh sach `chunks`. |
| 41 | Dat chi so bat dau `i = 0`. |
| 42 | Lap khi i chua vuot so cau. |
| 43 | Cat cua so cau tu i den i+chunk_size. |
| 44 | Noi cau thanh chunk va them vao list. |
| 45 | Neu da den cuoi danh sach cau. |
| 46 | Dung vong lap. |
| 47 | Tinh buoc nhay co overlap; dam bao >= 1. |
| 48 | Tang i theo buoc nhay. |
| 49 | Tra ve danh sach chunk. |

## backend/app/utils/rag/embeddings.py
Vai tro: tao vector embedding cho van ban.

| Line | Giai thich |
| --- | --- |
| 1 | Import `Path` de tao duong dan model. |
| 2 | Import `Iterable`, `List`, `Optional` cho typing. |
| 3 | Dong trong. |
| 4 | Import `tokenize` tu Pyvi cho tien xu ly tieng Viet. |
| 5 | Import `SentenceTransformer` de tao embedding. |
| 6 | Dong trong. |
| 7 | `DEFAULT_MODEL_PATH` chi toi thu muc model mac dinh. |
| 8 | Dong trong. |
| 9 | Dong trong de tach khoi. |
| 10 | Bat dau class `Embedder`. |
| 11 | Docstring: wrapper nhe de load model mot lan. |
| 12 | Dong trong. |
| 13 | Dinh nghia `__init__` voi `model_name` tuy chon. |
| 14 | Neu khong truyen, dung `DEFAULT_MODEL_PATH`. |
| 15 | Tao `SentenceTransformer` tu model. |
| 16 | Gan `self.model` = `self.embed` de tuong thich. |
| 17 | Dong trong. |
| 18 | Dinh nghia `embed_texts` cho danh sach text. |
| 19 | Chuyen `texts` thanh list de duyet nhieu lan. |
| 20 | Tokenize tung text bang Pyvi. |
| 21 | Encode danh sach tokenized thanh vector numpy. |
| 22 | Tra ve list python tu numpy array. |
| 23 | Dong trong. |
| 24 | Dinh nghia `embed_query` cho 1 cau hoi. |
| 25 | Goi `embed_texts` va lay phan tu dau. |
| 26 | Dong trong. |
| 27 | Decorator `@property` cho dimension. |
| 28 | Dinh nghia getter `dimension`. |
| 29 | Tra ve kich thuoc vector embedding. |

## backend/app/utils/rag/enrichment.py
Vai tro: trich xuat thuc the (NER) tu chunk.

| Line | Giai thich |
| --- | --- |
| 1 | Import `defaultdict` de tao dict dem. |
| 2 | Import `Dict`, `List` cho typing. |
| 3 | Dong trong. |
| 4 | Import `pipeline` tu transformers. |
| 5 | Dong trong. |
| 6 | Import `Chunk` de lay text. |
| 7 | Dong trong. |
| 8 | Dong trong de tach khoi. |
| 9 | Dinh nghia `extract_entities`. |
| 10 | Tham so `chunks` la danh sach chunk. |
| 11 | Tham so `model_name` mac dinh BERT NER. |
| 12 | Tham so `min_score` loc do tin cay. |
| 13 | Tham so `max_entities_per_chunk` gioi han so entity. |
| 14 | Dong ket thuc khai bao ham. |
| 15 | Docstring bat dau. |
| 16 | Mo ta chay NER va trich xuat entity. |
| 17 | Mo ta dinh dang dict tra ve. |
| 18 | Docstring ket thuc. |
| 19 | Neu `chunks` rong thi return []. |
| 20 | Tra ve danh sach rong. |
| 21 | Dong trong. |
| 22 | Tao pipeline NER voi aggregation strategy. |
| 23 | Khoi tao danh sach `results`. |
| 24 | Lap qua tung `chunk`. |
| 25 | Chay NER tren `chunk.text`. |
| 26 | Comment: sap xep theo score giam dan. |
| 27 | Sap xep `raw_entities` theo score. |
| 28 | Tao tap `seen` de loai trung. |
| 29 | Dat bien dem `kept`. |
| 30 | Lap qua tung entity. |
| 31 | Lay `name` tu cac truong kha dung. |
| 32 | Trim khoang trang. |
| 33 | Kiem tra neu `name` rong. |
| 34 | `continue` neu `name` rong. |
| 35 | Kiem tra `score` co du lon khong. |
| 36 | `continue` neu score < min_score. |
| 37 | Tao `key` lower-case de so sanh trung. |
| 38 | Kiem tra neu `key` da ton tai. |
| 39 | `continue` neu bi trung. |
| 40 | Them `key` vao `seen`. |
| 41 | Bat dau `results.append`. |
| 42 | Bat dau dict entity. |
| 43 | Gan `chunk_id` cho entity. |
| 44 | Gan `name` cho entity. |
| 45 | Gan `label` tu entity_group/ entity. |
| 46 | Gan `score` va ep kieu float. |
| 47 | Dong dict. |
| 48 | Dong `append`. |
| 49 | Tang bien dem `kept`. |
| 50 | Neu da du `max_entities_per_chunk` thi dung. |
| 51 | `break` khoi vong lap entity. |
| 52 | Tra ve `results`. |

## backend/app/utils/rag/state.py
Vai tro: luu va doc state de phat hien thay doi tai lieu.

| Line | Giai thich |
| --- | --- |
| 1 | Import `json` de doc/ghi state. |
| 2 | Import `Path` de thao tac duong dan. |
| 3 | Import `Dict` cho typing. |
| 4 | Dong trong. |
| 5 | Dong trong de tach khoi. |
| 6 | Dinh nghia `read_state`. |
| 7 | Neu file state khong ton tai thi return {}. |
| 8 | Tra ve dict rong cho truong hop khong co file. |
| 9 | Bat dau khoi `try`. |
| 10 | Doc file va parse JSON thanh dict. |
| 11 | Bat dau khoi `except`. |
| 12 | Neu co loi thi return dict rong. |
| 13 | Dong trong. |
| 14 | Dong trong de tach khoi. |
| 15 | Dinh nghia `write_state`. |
| 16 | Ghi manifest ra file JSON voi indent=2. |

## backend/app/utils/rag/query.py
Vai tro: truy van graph bang vector hoac hybrid.

| Line | Giai thich |
| --- | --- |
| 1 | Import `List` (typing) cho khai bao kieu. |
| 2 | Dong trong. |
| 3 | Import `Dict` va `List` (List bi lap lai). |
| 4 | Dong trong. |
| 5 | Import `QueryConfig` cho cau hinh truy van. |
| 6 | Import `Embedder` de tao embedding cho query. |
| 7 | Import `GraphWriter` de truy van Neo4j. |
| 8 | Dong trong. |
| 9 | Dong trong de tach khoi. |
| 10 | Dinh nghia `_normalize_scores`. |
| 11 | Neu `rows` rong thi return {}. |
| 12 | Tra ve dict rong khi khong co diem. |
| 13 | Tim `max_score` de chuan hoa, tranh chia 0. |
| 14 | Tra ve dict `chunk_id -> score` da chuan hoa. |
| 15 | Dong trong. |
| 16 | Dong trong de tach khoi. |
| 17 | Dinh nghia `_merge_results` (fusion vector + text). |
| 18 | Tham so `vec_rows`. |
| 19 | Tham so `text_rows`. |
| 20 | Tham so `alpha` (trong so). |
| 21 | Tham so `top_k`. |
| 22 | Dong ket thuc khai bao ham. |
| 23 | Chuan hoa diem vector. |
| 24 | Chuan hoa diem text. |
| 25 | Dong trong. |
| 26 | Khoi tao dict `merged`. |
| 27 | Vong lap gan ket qua vector vao `merged`. |
| 28 | Luu `_vec_score` va `_text_score` mac dinh 0. |
| 29 | Vong lap gan ket qua text vao `merged`. |
| 30 | Neu chunk da co thi cap nhat `_text_score`. |
| 31 | Cap nhat diem text cho chunk ton tai. |
| 32 | Neu chua co thi tao entry moi. |
| 33 | Gan `_vec_score` = 0 khi chi co text. |
| 34 | Dong trong. |
| 35 | Duyet tat ca entry de tinh `hybrid_score`. |
| 36 | Tinh diem hop nhat alpha * vec + (1-alpha) * text. |
| 37 | Dong trong. |
| 38 | Sap xep theo `hybrid_score` giam dan. |
| 39 | Tra ve top_k ket qua. |
| 40 | Dong trong. |
| 41 | Dong trong de tach khoi. |
| 42 | Dinh nghia `retrieve` cho 1 cau hoi. |
| 43 | Tao `Embedder` theo config. |
| 44 | Embed cau hoi va lay vector dau. |
| 45 | Tao `GraphWriter` voi thong so ket noi. |
| 46 | Truyen `neo4j_uri`. |
| 47 | Truyen `neo4j_user`. |
| 48 | Truyen `neo4j_password`. |
| 49 | Truyen `neo4j_database`. |
| 50 | Dong ngoac ket thuc khoi tao writer. |
| 51 | Neu `use_hybrid` bat thi truy van 2 kenh. |
| 52 | Lay ket qua vector. |
| 53 | Lay ket qua fulltext (BM25). |
| 54 | Hop nhat 2 danh sach ket qua. |
| 55 | Nhanh else: chi truy van vector. |
| 56 | Lay ket qua vector theo top_k. |
| 57 | Dong `writer` de giai phong ket noi. |
| 58 | Tra ve danh sach ket qua. |
## backend/app/utils/rag/pipeline.py
Vai tro: luong ingest batch, tao graph day du tu tap tai lieu.

| Line | Giai thich |
| --- | --- |
| 1 | Import `defaultdict` de tao dict dem. |
| 2 | Import `Dict`, `List` cho typing. |
| 3 | Dong trong. |
| 4 | Import `numpy` de xu ly ma tran. |
| 5 | Import `TfidfVectorizer` de tao tag TF-IDF. |
| 6 | Dong trong. |
| 7 | Import `Chunk` va `chunk_text` de tao chunk. |
| 8 | Import `IngestConfig` cho cau hinh ingest. |
| 9 | Import `Embedder` de tao embedding. |
| 10 | Import `extract_entities` de NER. |
| 11 | Import `GraphWriter` de ghi Neo4j. |
| 12 | Import `Document`, `load_documents`, `path_to_id`. |
| 13 | Import `read_state`, `write_state` de quan ly state. |
| 14 | Import `hashlib` de tao hash. |
| 15 | Import `Path` de thao tac duong dan. |
| 16 | Dong trong. |
| 17 | Dong trong de tach khoi. |
| 18 | Dinh nghia `create_chunks`. |
| 19 | Khoi tao list `chunks`. |
| 20 | Lap qua tung `doc`. |
| 21 | Chia `doc.text` thanh chunk text. |
| 22 | Lap qua tung `text` va chi so. |
| 23 | Tao `chunk_id` theo format doc.id::c{idx}. |
| 24 | Tao `Chunk` va them vao list. |
| 25 | Tra ve danh sach chunk. |
| 26 | Dong trong. |
| 27 | Dong trong de tach khoi. |
| 28 | Dinh nghia `build_tag_map`. |
| 29 | Neu khong co chunk thi return {}. |
| 30 | Tra ve dict rong. |
| 31 | Dong trong. |
| 32 | Khoi tao `TfidfVectorizer` voi stop words va n-gram. |
| 33 | Fit-transform text chunk thanh ma tran TF-IDF. |
| 34 | Lay danh sach feature names. |
| 35 | Dong trong. |
| 36 | Khoi tao `tag_to_chunks` la dict tag -> set chunk. |
| 37 | Lap qua tung row cua TF-IDF. |
| 38 | Lay row hien tai. |
| 39 | Neu row khong co non-zero thi bo qua. |
| 40 | Tiep tuc vong lap neu row empty. |
| 41 | Sap xep chi so theo diem giam dan. |
| 42 | Lay top_k chi so. |
| 43 | Lap qua tung chi so top. |
| 44 | Lay token tu `feature_names`. |
| 45 | Neu token qua ngan thi bo qua. |
| 46 | Tiep tuc vong lap neu token ngan. |
| 47 | Gan chunk id vao set cua tag. |
| 48 | Dong trong. |
| 49 | Tra ve dict tag -> danh sach chunk id da sort. |
| 50 | Dong trong. |
| 51 | Dong trong de tach khoi. |
| 52 | Dinh nghia `build_chunk_tag_lookup`. |
| 53 | Khoi tao dict `chunk_tags`. |
| 54 | Lap qua tung tag va chunk_ids. |
| 55 | Lap qua tung chunk_id. |
| 56 | Append tag vao list cua chunk. |
| 57 | Tra ve `chunk_tags`. |
| 58 | Dong trong. |
| 59 | Dong trong de tach khoi. |
| 60 | Dinh nghia `build_related_concept_edges`. |
| 61 | Khoi tao `pair_weights` dem so lan tag cung xuat hien. |
| 62 | Lap qua danh sach tag cua tung chunk. |
| 63 | Tao list tag duy nhat va sort. |
| 64 | Lap qua tung i trong tag list. |
| 65 | Lap qua tung j sau i. |
| 66 | Tang dem cho cap tag. |
| 67 | Tao danh sach edge tu `pair_weights`. |
| 68 | Tao dict `source`, `target`, `weight` cho moi cap. |
| 69 | Dong list comprehension. |
| 70 | Tra ve danh sach edge. |
| 71 | Dong trong. |
| 72 | Dong trong de tach khoi. |
| 73 | Dinh nghia `build_lesson_concept_rows`. |
| 74 | Khoi tao dict dem tag theo doc. |
| 75 | Lap qua tung tag va chunk_ids. |
| 76 | Lap qua tung chunk_id. |
| 77 | Tach doc_id tu chunk_id. |
| 78 | Tang dem tag cho doc. |
| 79 | Dong trong. |
| 80 | Khoi tao list `rows`. |
| 81 | Lap qua tung `doc`. |
| 82 | Tao `lesson_id` theo format lesson::doc.id. |
| 83 | Lay `tag_counts` cua doc. |
| 84 | Lap qua tung tag va count. |
| 85 | Append row `lesson_id`, `concept`, `weight`. |
| 86 | Tra ve `rows`. |
| 87 | Dong trong. |
| 88 | Dong trong de tach khoi. |
| 89 | Dinh nghia `build_resource_concept_rows`. |
| 90 | Khoi tao dict dem tag theo doc. |
| 91 | Lap qua tung tag va chunk_ids. |
| 92 | Lap qua tung chunk_id. |
| 93 | Tach doc_id tu chunk_id. |
| 94 | Tang dem tag cho doc. |
| 95 | Dong trong. |
| 96 | Khoi tao list `rows`. |
| 97 | Lap qua tung `doc`. |
| 98 | Tao `resource_id` theo format resource::doc.id. |
| 99 | Lay `tag_counts` cua doc. |
| 100 | Lap qua tung tag va count. |
| 101 | Append row `resource_id`, `concept`, `weight`. |
| 102 | Tra ve `rows`. |
| 103 | Dong trong. |
| 104 | Dong trong de tach khoi. |
| 105 | Dinh nghia `build_similarity_edges`. |
| 106 | Tham so `chunks`. |
| 107 | Tham so `embeddings`. |
| 108 | Tham so `top_k` mac dinh 3. |
| 109 | Tham so `threshold` mac dinh 0.55. |
| 110 | Dong ket thuc khai bao ham. |
| 111 | Neu it hon 2 chunk thi return []. |
| 112 | Tra ve danh sach rong. |
| 113 | Dong trong. |
| 114 | Chuyen embeddings sang ma tran numpy. |
| 115 | Tinh norm tung vector, cong epsilon tranh chia 0. |
| 116 | Chuan hoa ma tran theo norm. |
| 117 | Tinh ma tran tuong dong cosine (dot product). |
| 118 | Dong trong. |
| 119 | Khoi tao list `edges`. |
| 120 | Lap qua tung dong cua ma tran tuong dong. |
| 121 | Comment: bo qua tuong dong voi chinh no va cap da gap. |
| 122 | Sap xep chi so theo diem giam dan. |
| 123 | Dat bien dem `added`. |
| 124 | Lap qua tung chi so j. |
| 125 | Neu j == i thi bo qua. |
| 126 | Tiep tuc vong lap. |
| 127 | Neu diem < threshold thi dung. |
| 128 | Dung vong lap trong. |
| 129 | Neu j < i thi bo qua de tranh trung lap. |
| 130 | Comment: chi giu cap i < j. |
| 131 | Tiep tuc vong lap. |
| 132 | Them edge tuong dong vao list. |
| 133 | Tang bien dem `added`. |
| 134 | Neu da du top_k thi dung. |
| 135 | Dung vong lap trong. |
| 136 | Tra ve danh sach edge. |
| 137 | Dong trong. |
| 138 | Dong trong de tach khoi. |
| 139 | Dinh nghia `build_sequence_edges`. |
| 140 | Khoi tao dict `by_doc` gom chunk theo doc. |
| 141 | Lap qua tung chunk. |
| 142 | Gom chunk vao dict theo `doc_id`. |
| 143 | Dong trong. |
| 144 | Khoi tao list `edges`. |
| 145 | Lap qua tung doc_id va list chunk. |
| 146 | Sap xep chunk theo thu tu. |
| 147 | Lap qua tung cap chunk lien ke. |
| 148 | Them edge NEXT voi gap thu tu. |
| 149 | Tra ve danh sach edge. |
| 150 | Dong trong. |
| 151 | Dong trong de tach khoi. |
| 152 | Dinh nghia `build_doc_tag_rows`. |
| 153 | Khoi tao dict dem tag theo doc. |
| 154 | Lap qua tung tag va chunk_ids. |
| 155 | Lap qua tung chunk_id. |
| 156 | Tach doc_id tu chunk_id. |
| 157 | Tang dem tag cho doc. |
| 158 | Dong trong. |
| 159 | Khoi tao list `rows`. |
| 160 | Lap qua tung doc_id va dict tags. |
| 161 | Lap qua tung tag va count. |
| 162 | Append row doc-tag voi `count`. |
| 163 | Tra ve danh sach rows. |
| 164 | Dong trong. |
| 165 | Dong trong de tach khoi. |
| 166 | Dinh nghia `ingest_corpus`. |
| 167 | Doc tat ca tai lieu tu `source_dir`. |
| 168 | Dong trong. |
| 169 | Comment: tinh manifest de detect thay doi. |
| 170 | Tao manifest path -> sha1(text). |
| 171 | Khoi tao `prev_manifest` rong. |
| 172 | Khoi tao `removed_doc_ids` rong. |
| 173 | Neu co `state_path`. |
| 174 | Tao `state_path` thanh Path. |
| 175 | Doc state cu tu file. |
| 176 | Tim file bi xoa trong lan ingest nay. |
| 177 | Doi duong dan bi xoa thanh doc_id. |
| 178 | Tao chunks cho tat ca documents. |
| 179 | Dong trong. |
| 180 | Tao `Embedder` theo model. |
| 181 | Tao embeddings cho text moi chunk. |
| 182 | Lap qua chunk va embedding. |
| 183 | Gan embedding vao tung chunk. |
| 184 | Dong trong. |
| 185 | Tao `tag_map` bang TF-IDF. |
| 186 | Khoi tao danh sach entity rong. |
| 187 | Neu `enable_ner` thi chay NER. |
| 188 | Goi `extract_entities` voi chunks. |
| 189 | Truyen `chunks`. |
| 190 | Truyen `ner_model`. |
| 191 | Dong ngoac ket thuc goi ham. |
| 192 | Tao `chunk_tags` tu `tag_map`. |
| 193 | Tao canh tuong dong. |
| 194 | Truyen `chunks` cho similarity. |
| 195 | Truyen `embeddings`. |
| 196 | Truyen `similarity_top_k`. |
| 197 | Truyen `similarity_threshold`. |
| 198 | Dong ngoac ket thuc similarity. |
| 199 | Tao canh NEXT theo thu tu. |
| 200 | Tao quan he doc-tag. |
| 201 | Tao canh concept lien quan. |
| 202 | Tao rows lesson->concept. |
| 203 | Tao rows resource->concept. |
| 204 | Dong trong. |
| 205 | Tao `GraphWriter` voi thong so ket noi. |
| 206 | Truyen `neo4j_uri`. |
| 207 | Truyen `neo4j_user`. |
| 208 | Truyen `neo4j_password`. |
| 209 | Truyen `neo4j_database`. |
| 210 | Dong ngoac ket thuc writer. |
| 211 | Tao index va constraint can thiet. |
| 212 | Xoa documents da bi loai bo. |
| 213 | Tao `subject_id` tu `subject_name`. |
| 214 | Tao `chapter_id` mac dinh. |
| 215 | Ghi node Subject. |
| 216 | Ghi node Chapter mac dinh. |
| 217 | Dong trong. |
| 218 | Khoi tao list `lessons`. |
| 219 | Khoi tao list `resources`. |
| 220 | Lap qua documents kem chi so. |
| 221 | Tao `lesson_id` theo doc. |
| 222 | Tao `resource_id` theo doc. |
| 223 | Append thong tin lesson. |
| 224 | Bat dau append thong tin resource. |
| 225 | Them resource voi path, type, lesson_id. |
| 226 | Dong ngoac ket thuc append resource. |
| 227 | Dong trong. |
| 228 | Ghi documents vao graph. |
| 229 | Ghi chunks vao graph. |
| 230 | Ghi lessons vao graph. |
| 231 | Ghi resources vao graph. |
| 232 | Ghi tags vao graph. |
| 233 | Ghi entities vao graph. |
| 234 | Ghi doc-tag relations. |
| 235 | Ghi sequence edges. |
| 236 | Ghi concepts (tu tag_map). |
| 237 | Ghi TEACHES relations. |
| 238 | Ghi EXPLAINS relations. |
| 239 | Ghi RELATED_TO relations giua concepts. |
| 240 | Ghi SIMILAR edges giua chunks. |
| 241 | Xoa cac node orphans. |
| 242 | Dong ket noi writer. |
| 243 | Dong trong. |
| 244 | Neu co `state_path` thi ghi manifest. |
| 245 | Ghi state ra file. |
| 246 | Dong trong. |
| 247 | Bat dau tra ve dict thong ke. |
| 248 | So `documents`. |
| 249 | So `chunks`. |
| 250 | So `tags`. |
| 251 | So `entities`. |
| 252 | So quan he doc-tag. |
| 253 | So canh NEXT. |
| 254 | So canh SIMILAR. |
| 255 | So `concepts`. |
| 256 | So quan he TEACHES. |
| 257 | So quan he EXPLAINS. |
| 258 | So canh related concepts. |
| 259 | Dong ngoac ket thuc dict tra ve. |
## backend/app/utils/rag/graph.py
Vai tro: thao tac Neo4j (index, merge, delete, query).

### Lines 1-120
| Line | Giai thich |
| --- | --- |
| 1 | Import `Dict`, `Iterable`, `List`, `Sequence` cho typing. |
| 2 | Dong trong. |
| 3 | Import `GraphDatabase`, `Session` tu neo4j driver. |
| 4 | Dong trong. |
| 5 | Import `Chunk` de ghi chunk. |
| 6 | Import `Document` de ghi tai lieu. |
| 7 | Dong trong. |
| 8 | Dong trong de tach khoi. |
| 9 | Bat dau class `GraphWriter`. |
| 10 | Dinh nghia `__init__` voi tham so ket noi. |
| 11 | Luu `uri` vao instance. |
| 12 | Luu `user` vao instance. |
| 13 | Luu `password` vao instance. |
| 14 | Luu `database` vao instance. |
| 15 | Tao `driver` ket noi Neo4j. |
| 16 | Dong trong. |
| 17 | Dinh nghia `close`. |
| 18 | Dong driver Neo4j. |
| 19 | Dong trong. |
| 20 | Dinh nghia `ensure_indexes`. |
| 21 | Mo session voi database. |
| 22 | Tao constraints (unique). |
| 23 | Tao vector index cho embedding. |
| 24 | Tao fulltext index cho text. |
| 25 | Dong trong. |
| 26 | Decorator `@staticmethod` cho helper. |
| 27 | Dinh nghia `_create_constraints`. |
| 28 | Constraint unique cho Document.id. |
| 29 | Constraint unique cho Chunk.id. |
| 30 | Constraint unique cho Tag.name. |
| 31 | Constraint unique cho Entity.name. |
| 32 | Constraint unique cho Subject.id. |
| 33 | Constraint unique cho Chapter.id. |
| 34 | Constraint unique cho Lesson.id. |
| 35 | Constraint unique cho Resource.id. |
| 36 | Constraint unique cho Concept.name. |
| 37 | Constraint unique cho Skill.name. |
| 38 | Dong trong. |
| 39 | Decorator `@staticmethod` cho vector index. |
| 40 | Dinh nghia `_create_vector_index`. |
| 41 | Khoi tao chuoi query `SHOW INDEXES`. |
| 42 | Noi dung query kiem tra index theo ten. |
| 43 | Dong chuoi query. |
| 44 | Thuc thi query kiem tra index. |
| 45 | Neu chua co index (peek None). |
| 46 | Goi `tx.run` tao vector index. |
| 47 | Bat dau query tao vector index. |
| 48 | Goi `db.index.vector.createNodeIndex`. |
| 49 | Truyen tham so `index_name`. |
| 50 | Chi dinh label `Chunk`. |
| 51 | Chi dinh property `embedding`. |
| 52 | Truyen kich thuoc vector. |
| 53 | Su dung cosine similarity. |
| 54 | Dong ham tao index. |
| 55 | Dong chuoi query. |
| 56 | Truyen `index_name` cho query. |
| 57 | Truyen `dimension` cho query. |
| 58 | Dong goi `tx.run`. |
| 59 | Dong trong. |
| 60 | Decorator `@staticmethod` cho fulltext. |
| 61 | Dinh nghia `_create_fulltext_index`. |
| 62 | Tao fulltext index tren `Chunk.text`. |
| 63 | Dong trong. |
| 64 | Dinh nghia `write_documents`. |
| 65 | Tao payload tu danh sach documents. |
| 66 | Moi doc thanh dict {id,name,path,text}. |
| 67 | Dong list payload. |
| 68 | Mo session Neo4j. |
| 69 | Ghi documents bang `_merge_documents`. |
| 70 | Dong trong. |
| 71 | Decorator `@staticmethod` cho merge. |
| 72 | Dinh nghia `_merge_documents`. |
| 73 | Bat dau `tx.run` voi Cypher. |
| 74 | Bat dau chuoi Cypher. |
| 75 | UNWIND danh sach documents thanh dong. |
| 76 | MERGE node Document theo id. |
| 77 | SET name cho Document. |
| 78 | SET path cho Document. |
| 79 | SET word_count dua tren text. |
| 80 | SET updated_at timestamp. |
| 81 | Dong chuoi Cypher. |
| 82 | Truyen tham so `documents`. |
| 83 | Dong goi `tx.run`. |
| 84 | Dong trong. |
| 85 | Dinh nghia `write_chunks`. |
| 86 | Tao payload tu `chunk.__dict__`. |
| 87 | Mo session Neo4j. |
| 88 | Ghi chunks bang `_merge_chunks`. |
| 89 | Dong trong. |
| 90 | Decorator `@staticmethod` cho merge. |
| 91 | Dinh nghia `_merge_chunks`. |
| 92 | Bat dau `tx.run` cho chunk. |
| 93 | Bat dau chuoi Cypher. |
| 94 | UNWIND danh sach chunks. |
| 95 | MATCH Document theo doc_id. |
| 96 | MERGE Chunk theo id. |
| 97 | SET text cho Chunk. |
| 98 | SET order cho Chunk. |
| 99 | SET embedding cho Chunk. |
| 100 | SET updated_at cho Chunk. |
| 101 | MERGE quan he Document-[:HAS_CHUNK]->Chunk. |
| 102 | Dong chuoi Cypher. |
| 103 | Truyen tham so `chunks`. |
| 104 | Dong goi `tx.run`. |
| 105 | Dong trong. |
| 106 | Dinh nghia `write_tags`. |
| 107 | Chuyen tag_map thanh danh sach row. |
| 108 | Neu khong co tag thi return. |
| 109 | Thoat ham khi `rows` rong. |
| 110 | Mo session Neo4j. |
| 111 | Ghi tags bang `_merge_tags`. |
| 112 | Dong trong. |
| 113 | Decorator `@staticmethod` cho merge tags. |
| 114 | Dinh nghia `_merge_tags`. |
| 115 | Bat dau `tx.run` cho tag. |
| 116 | Bat dau chuoi Cypher. |
| 117 | UNWIND rows thanh tung row. |
| 118 | MERGE Tag theo name. |
| 119 | WITH de giu context row. |
| 120 | UNWIND danh sach chunk_ids. |
### Lines 121-240
| Line | Giai thich |
| --- | --- |
| 121 | MATCH chunk theo `chunk_id`. |
| 122 | MERGE quan he Chunk-[:MENTIONS]->Tag. |
| 123 | MERGE quan he Tag-[:TAGGED]->Chunk. |
| 124 | Dong chuoi Cypher. |
| 125 | Truyen tham so `rows`. |
| 126 | Dong goi `tx.run`. |
| 127 | Dong trong. |
| 128 | Dinh nghia `write_entities`. |
| 129 | Neu khong co entity thi return. |
| 130 | Thoat ham khi danh sach rong. |
| 131 | Mo session Neo4j. |
| 132 | Ghi entities bang `_merge_entities`. |
| 133 | Dong trong. |
| 134 | Decorator `@staticmethod` cho merge entity. |
| 135 | Dinh nghia `_merge_entities`. |
| 136 | Bat dau `tx.run` cho entity. |
| 137 | Bat dau chuoi Cypher. |
| 138 | UNWIND danh sach entities. |
| 139 | MERGE Entity theo name. |
| 140 | SET label (neu chua co) va timestamp. |
| 141 | Cap nhat `updated_at` cho Entity. |
| 142 | WITH de giu `ent` va `e`. |
| 143 | MATCH Chunk theo `ent.chunk_id`. |
| 144 | MERGE quan he MENTIONS_ENTITY. |
| 145 | SET score cho quan he. |
| 146 | SET label cho quan he. |
| 147 | SET updated_at cho quan he. |
| 148 | MERGE quan he Entity-[:MENTIONED_IN]->Chunk. |
| 149 | Dong chuoi Cypher. |
| 150 | Truyen tham so `entities`. |
| 151 | Dong goi `tx.run`. |
| 152 | Dong trong. |
| 153 | Dinh nghia `write_subject`. |
| 154 | Mo session Neo4j. |
| 155 | Ghi subject bang `_merge_subject`. |
| 156 | Dong trong. |
| 157 | Decorator `@staticmethod` cho merge subject. |
| 158 | Dinh nghia `_merge_subject`. |
| 159 | Bat dau `tx.run` cho subject. |
| 160 | Bat dau chuoi Cypher. |
| 161 | MERGE Subject theo id. |
| 162 | SET name cho Subject. |
| 163 | SET updated_at cho Subject. |
| 164 | Dong chuoi Cypher. |
| 165 | Truyen tham so `subject`. |
| 166 | Dong goi `tx.run`. |
| 167 | Dong trong. |
| 168 | Dinh nghia `write_chapters`. |
| 169 | Neu khong co chapter thi return. |
| 170 | Thoat ham khi danh sach rong. |
| 171 | Mo session Neo4j. |
| 172 | Ghi chapters bang `_merge_chapters`. |
| 173 | Dong trong. |
| 174 | Decorator `@staticmethod` cho merge chapter. |
| 175 | Dinh nghia `_merge_chapters`. |
| 176 | Bat dau `tx.run` cho chapter. |
| 177 | Bat dau chuoi Cypher. |
| 178 | UNWIND danh sach chapters. |
| 179 | MERGE Chapter theo id. |
| 180 | SET name cho Chapter. |
| 181 | SET order cho Chapter. |
| 182 | SET updated_at cho Chapter. |
| 183 | WITH de giu chapter va du lieu. |
| 184 | MERGE Subject theo subject_id. |
| 185 | MERGE quan he Subject-[:CONTAINS]->Chapter. |
| 186 | MERGE quan he Chapter-[:PART_OF]->Subject. |
| 187 | Dong chuoi Cypher. |
| 188 | Truyen tham so `chapters`. |
| 189 | Dong goi `tx.run`. |
| 190 | Dong trong. |
| 191 | Dinh nghia `write_lessons`. |
| 192 | Neu khong co lesson thi return. |
| 193 | Thoat ham khi danh sach rong. |
| 194 | Mo session Neo4j. |
| 195 | Ghi lessons bang `_merge_lessons`. |
| 196 | Dong trong. |
| 197 | Decorator `@staticmethod` cho merge lesson. |
| 198 | Dinh nghia `_merge_lessons`. |
| 199 | Bat dau `tx.run` cho lesson. |
| 200 | Bat dau chuoi Cypher. |
| 201 | UNWIND danh sach lessons. |
| 202 | MERGE Lesson theo id. |
| 203 | SET name cho Lesson. |
| 204 | SET order cho Lesson. |
| 205 | SET updated_at cho Lesson. |
| 206 | WITH de giu lesson va du lieu. |
| 207 | MERGE Chapter theo chapter_id. |
| 208 | MERGE quan he Chapter-[:CONTAINS]->Lesson. |
| 209 | MERGE quan he Lesson-[:PART_OF]->Chapter. |
| 210 | Dong chuoi Cypher. |
| 211 | Truyen tham so `lessons`. |
| 212 | Dong goi `tx.run`. |
| 213 | Dong trong. |
| 214 | Dinh nghia `write_resources`. |
| 215 | Neu khong co resource thi return. |
| 216 | Thoat ham khi danh sach rong. |
| 217 | Mo session Neo4j. |
| 218 | Ghi resources bang `_merge_resources`. |
| 219 | Dong trong. |
| 220 | Decorator `@staticmethod` cho merge resource. |
| 221 | Dinh nghia `_merge_resources`. |
| 222 | Bat dau `tx.run` cho resource. |
| 223 | Bat dau chuoi Cypher. |
| 224 | UNWIND danh sach resources. |
| 225 | MERGE Resource theo id. |
| 226 | SET name cho Resource. |
| 227 | SET path cho Resource. |
| 228 | SET type cho Resource. |
| 229 | SET updated_at cho Resource. |
| 230 | WITH de giu resource va du lieu. |
| 231 | MERGE Lesson theo lesson_id. |
| 232 | MERGE quan he Lesson-[:HAS_RESOURCE]->Resource. |
| 233 | MERGE quan he Resource-[:PART_OF]->Lesson. |
| 234 | Dong chuoi Cypher. |
| 235 | Truyen tham so `resources`. |
| 236 | Dong goi `tx.run`. |
| 237 | Dong trong. |
| 238 | Dinh nghia `write_concepts`. |
| 239 | Neu khong co concept thi return. |
| 240 | Thoat ham khi danh sach rong. |
### Lines 241-360
| Line | Giai thich |
| --- | --- |
| 241 | Mo session Neo4j. |
| 242 | Ghi concepts bang `_merge_concepts`. |
| 243 | Dong trong. |
| 244 | Decorator `@staticmethod` cho merge concept. |
| 245 | Dinh nghia `_merge_concepts`. |
| 246 | Bat dau `tx.run` cho concept. |
| 247 | Bat dau chuoi Cypher. |
| 248 | UNWIND danh sach concepts. |
| 249 | MERGE Concept theo name. |
| 250 | SET updated_at cho Concept. |
| 251 | Dong chuoi Cypher. |
| 252 | Truyen tham so `concepts`. |
| 253 | Dong goi `tx.run`. |
| 254 | Dong trong. |
| 255 | Dinh nghia `write_teaches`. |
| 256 | Neu khong co rows thi return. |
| 257 | Thoat ham khi danh sach rong. |
| 258 | Mo session Neo4j. |
| 259 | Ghi TEACHES bang `_merge_teaches`. |
| 260 | Dong trong. |
| 261 | Decorator `@staticmethod` cho merge teaches. |
| 262 | Dinh nghia `_merge_teaches`. |
| 263 | Bat dau `tx.run` cho teaches. |
| 264 | Bat dau chuoi Cypher. |
| 265 | UNWIND danh sach rows. |
| 266 | MATCH Lesson theo lesson_id. |
| 267 | MERGE Concept theo concept name. |
| 268 | MERGE quan he Lesson-[:TEACHES]->Concept. |
| 269 | SET weight cho quan he. |
| 270 | SET updated_at cho quan he. |
| 271 | Dong chuoi Cypher. |
| 272 | Truyen tham so `rows`. |
| 273 | Dong goi `tx.run`. |
| 274 | Dong trong. |
| 275 | Dinh nghia `write_explains`. |
| 276 | Neu khong co rows thi return. |
| 277 | Thoat ham khi danh sach rong. |
| 278 | Mo session Neo4j. |
| 279 | Ghi EXPLAINS bang `_merge_explains`. |
| 280 | Dong trong. |
| 281 | Decorator `@staticmethod` cho merge explains. |
| 282 | Dinh nghia `_merge_explains`. |
| 283 | Bat dau `tx.run` cho explains. |
| 284 | Bat dau chuoi Cypher. |
| 285 | UNWIND danh sach rows. |
| 286 | MATCH Resource theo resource_id. |
| 287 | MERGE Concept theo concept name. |
| 288 | MERGE quan he Resource-[:EXPLAINS]->Concept. |
| 289 | SET weight cho quan he. |
| 290 | SET updated_at cho quan he. |
| 291 | Dong chuoi Cypher. |
| 292 | Truyen tham so `rows`. |
| 293 | Dong goi `tx.run`. |
| 294 | Dong trong. |
| 295 | Dinh nghia `write_related_concepts`. |
| 296 | Neu khong co edges thi return. |
| 297 | Thoat ham khi danh sach rong. |
| 298 | Mo session Neo4j. |
| 299 | Ghi RELATED_TO bang `_merge_related_concepts`. |
| 300 | Dong trong. |
| 301 | Decorator `@staticmethod` cho merge related. |
| 302 | Dinh nghia `_merge_related_concepts`. |
| 303 | Bat dau `tx.run` cho related concepts. |
| 304 | Bat dau chuoi Cypher. |
| 305 | UNWIND danh sach edges. |
| 306 | MERGE Concept 1 theo source. |
| 307 | MERGE Concept 2 theo target. |
| 308 | MERGE quan he Concept-[:RELATED_TO]->Concept. |
| 309 | SET weight cong don va timestamp. |
| 310 | Cap nhat updated_at cho quan he. |
| 311 | Dong chuoi Cypher. |
| 312 | Truyen tham so `edges`. |
| 313 | Dong goi `tx.run`. |
| 314 | Dong trong. |
| 315 | Dinh nghia `write_doc_tags`. |
| 316 | Neu khong co rows thi return. |
| 317 | Thoat ham khi danh sach rong. |
| 318 | Mo session Neo4j. |
| 319 | Ghi doc-tag bang `_merge_doc_tags`. |
| 320 | Dong trong. |
| 321 | Decorator `@staticmethod` cho merge doc-tags. |
| 322 | Dinh nghia `_merge_doc_tags`. |
| 323 | Bat dau `tx.run` cho doc-tags. |
| 324 | Bat dau chuoi Cypher. |
| 325 | UNWIND danh sach rows. |
| 326 | MATCH Document theo doc_id. |
| 327 | MERGE Tag theo name. |
| 328 | MERGE quan he Document-[:COVERS]->Tag. |
| 329 | SET weight cho quan he. |
| 330 | SET updated_at cho quan he. |
| 331 | MERGE quan he Tag-[:COVERED_IN]->Document. |
| 332 | Dong chuoi Cypher. |
| 333 | Truyen tham so `rows`. |
| 334 | Dong goi `tx.run`. |
| 335 | Dong trong. |
| 336 | Dinh nghia `write_sequence_edges`. |
| 337 | Neu khong co edges thi return. |
| 338 | Thoat ham khi danh sach rong. |
| 339 | Mo session Neo4j. |
| 340 | Ghi sequence edges bang `_merge_sequence_edges`. |
| 341 | Dong trong. |
| 342 | Decorator `@staticmethod` cho merge sequence. |
| 343 | Dinh nghia `_merge_sequence_edges`. |
| 344 | Bat dau `tx.run` cho sequence. |
| 345 | Bat dau chuoi Cypher. |
| 346 | UNWIND danh sach edges. |
| 347 | MATCH Chunk 1 theo source. |
| 348 | MATCH Chunk 2 theo target. |
| 349 | MERGE quan he Chunk-[:NEXT]->Chunk. |
| 350 | SET gap cho quan he. |
| 351 | SET updated_at cho quan he. |
| 352 | Dong chuoi Cypher. |
| 353 | Truyen tham so `edges`. |
| 354 | Dong goi `tx.run`. |
| 355 | Dong trong. |
| 356 | Dinh nghia `write_similarities`. |
| 357 | Neu khong co edges thi return. |
| 358 | Thoat ham khi danh sach rong. |
| 359 | Mo session Neo4j. |
| 360 | Ghi similarity edges bang `_merge_similarities`. |
### Lines 361-446
| Line | Giai thich |
| --- | --- |
| 361 | Dong trong. |
| 362 | Decorator `@staticmethod` cho merge similarity. |
| 363 | Dinh nghia `_merge_similarities`. |
| 364 | Bat dau `tx.run` cho similarity. |
| 365 | Bat dau chuoi Cypher. |
| 366 | UNWIND danh sach edges. |
| 367 | MATCH Chunk 1 theo source. |
| 368 | MATCH Chunk 2 theo target. |
| 369 | MERGE quan he Chunk-[:SIMILAR]->Chunk. |
| 370 | SET score cho quan he. |
| 371 | SET updated_at cho quan he. |
| 372 | Dong chuoi Cypher. |
| 373 | Truyen tham so `edges`. |
| 374 | Dong goi `tx.run`. |
| 375 | Dong trong. |
| 376 | Dinh nghia `delete_documents`. |
| 377 | Neu `doc_ids` rong thi return. |
| 378 | Thoat ham khi danh sach rong. |
| 379 | Mo session Neo4j. |
| 380 | Xoa documents bang `_delete_documents`. |
| 381 | Dong trong. |
| 382 | Decorator `@staticmethod` cho delete. |
| 383 | Dinh nghia `_delete_documents`. |
| 384 | Bat dau `tx.run` cho delete. |
| 385 | Bat dau chuoi Cypher. |
| 386 | UNWIND danh sach doc_ids. |
| 387 | OPTIONAL MATCH Document theo id. |
| 388 | OPTIONAL MATCH Lesson theo id prefix. |
| 389 | OPTIONAL MATCH Resource theo id prefix. |
| 390 | OPTIONAL MATCH Chunk theo doc_id. |
| 391 | DETACH DELETE cac node lien quan. |
| 392 | Dong chuoi Cypher. |
| 393 | Truyen tham so `doc_ids`. |
| 394 | Dong goi `tx.run`. |
| 395 | Dong trong. |
| 396 | Dinh nghia `prune_orphans`. |
| 397 | Mo session Neo4j. |
| 398 | Xoa node mo coi bang `_prune_orphans`. |
| 399 | Dong trong. |
| 400 | Decorator `@staticmethod` cho prune. |
| 401 | Dinh nghia `_prune_orphans`. |
| 402 | Xoa Tag khong con quan he. |
| 403 | Xoa Concept khong con quan he. |
| 404 | Xoa Entity khong con quan he. |
| 405 | Dong trong. |
| 406 | Dinh nghia `query_by_embedding`. |
| 407 | Mo session Neo4j. |
| 408 | Chay query vector index. |
| 409 | Bat dau chuoi Cypher. |
| 410 | Query vector index theo embedding. |
| 411 | Lay node va score. |
| 412 | Optional match Document cua chunk. |
| 413 | Optional match Tag cua chunk. |
| 414 | RETURN chunk_id. |
| 415 | RETURN text. |
| 416 | RETURN doc_id. |
| 417 | RETURN document name. |
| 418 | RETURN score. |
| 419 | RETURN danh sach tag. |
| 420 | ORDER BY score DESC. |
| 421 | Dong chuoi Cypher. |
| 422 | Truyen tham so embedding. |
| 423 | Truyen tham so top_k. |
| 424 | Dong goi `session.run`. |
| 425 | Tra ve list dict tu record.data(). |
| 426 | Dong trong. |
| 427 | Dinh nghia `query_fulltext`. |
| 428 | Mo session Neo4j. |
| 429 | Chay query fulltext index. |
| 430 | Bat dau chuoi Cypher. |
| 431 | Query fulltext index theo cau hoi. |
| 432 | Lay node va score. |
| 433 | Optional match Document cua chunk. |
| 434 | Optional match Tag cua chunk. |
| 435 | RETURN chunk_id. |
| 436 | RETURN text. |
| 437 | RETURN doc_id. |
| 438 | RETURN document name. |
| 439 | RETURN score. |
| 440 | RETURN danh sach tag. |
| 441 | ORDER BY score DESC. |
| 442 | Dong chuoi Cypher. |
| 443 | Truyen tham so query. |
| 444 | Truyen tham so top_k. |
| 445 | Dong goi `session.run`. |
| 446 | Tra ve list dict tu record.data(). |
## backend/app/utils/rag/graph_rag.py
Vai tro: service GraphRAG theo thu vien (library) voi namespace rieng.

### Lines 1-120
| Line | Giai thich |
| --- | --- |
| 1 | Bat dau docstring module. |
| 2 | Tieu de "GraphRAG Service". |
| 3 | Mo ta service quan ly thu vien tai lieu. |
| 4 | Mo ta namespace prefix theo library_id. |
| 5 | Dong docstring. |
| 6 | Import `os` de doc bien moi truong. |
| 7 | Import `logging` de ghi log. |
| 8 | Import `tempfile` (dang co, chua dung). |
| 9 | Import typing: `List`, `Dict`, `Any`, `Optional`. |
| 10 | Import `Path` de thao tac duong dan. |
| 11 | Dong trong. |
| 12 | Import `IngestConfig`, `QueryConfig` (chua dung trong file). |
| 13 | Import `Embedder`. |
| 14 | Import `GraphWriter`. |
| 15 | Import `Document`, `load_documents`, `read_document` (load_documents chua dung). |
| 16 | Import `Chunk` va alias `chunk_text_fn`. |
| 17 | Bat dau import tu `pipeline`. |
| 18 | Import `create_chunks`. |
| 19 | Import `build_tag_map`. |
| 20 | Import `build_chunk_tag_lookup` (chua dung). |
| 21 | Import `build_similarity_edges`. |
| 22 | Import `build_sequence_edges`. |
| 23 | Import `build_doc_tag_rows`. |
| 24 | Dong ngoac import. |
| 25 | Dong trong. |
| 26 | Tao logger theo `__name__`. |
| 27 | Dong trong. |
| 28 | Dong trong de tach khoi. |
| 29 | Bat dau class `GraphRAGService`. |
| 30 | Docstring bat dau. |
| 31 | Mo ta service theo thu vien. |
| 32 | Mo ta namespace prefix. |
| 33 | Docstring ket thuc. |
| 34 | Dong trong. |
| 35 | Dinh nghia `__init__`. |
| 36 | Tham so `self`. |
| 37 | Tham so `neo4j_uri` tuy chon. |
| 38 | Tham so `neo4j_user` tuy chon. |
| 39 | Tham so `neo4j_password` tuy chon. |
| 40 | Tham so `neo4j_database` mac dinh. |
| 41 | Tham so `embedding_model` mac dinh. |
| 42 | Dong ngoac ket thuc chu ky. |
| 43 | Doc NEO4J_URI hoac dung gia tri truyen vao. |
| 44 | Doc NEO4J_USER hoac dung gia tri truyen vao. |
| 45 | Doc NEO4J_PASSWORD hoac dung gia tri truyen vao. |
| 46 | Gan `neo4j_database` vao instance. |
| 47 | Gan `embedding_model` vao instance. |
| 48 | Khoi tao `_embedder` la None de lazy load. |
| 49 | Dong trong. |
| 50 | Dinh nghia `_get_embedder`. |
| 51 | Neu `_embedder` chua co thi tao moi. |
| 52 | Khoi tao `Embedder` voi model. |
| 53 | Tra ve embedder. |
| 54 | Dong trong. |
| 55 | Dinh nghia `_get_writer`. |
| 56 | Tao `GraphWriter` voi thong so ket noi. |
| 57 | Truyen `uri`. |
| 58 | Truyen `user`. |
| 59 | Truyen `password`. |
| 60 | Truyen `database`. |
| 61 | Dong khoi tao writer. |
| 62 | Dong trong. |
| 63 | Dinh nghia `_prefix_id`. |
| 64 | Docstring: prefix doc_id bang library_id. |
| 65 | Tra ve chuoi `lib:{library_id}::{doc_id}`. |
| 66 | Dong trong. |
| 67 | Dinh nghia `index_document`. |
| 68 | Tham so `self`. |
| 69 | Tham so `library_id`. |
| 70 | Tham so `file_path`. |
| 71 | Tham so `file_name`. |
| 72 | Tham so `file_content` tuy chon. |
| 73 | Dong ket thuc khai bao ham. |
| 74 | Docstring bat dau. |
| 75 | Mo ta index 1 tai lieu. |
| 76 | Dong trong. |
| 77 | Mo ta khoi Args. |
| 78 | Mo ta `library_id`. |
| 79 | Mo ta `file_path`. |
| 80 | Mo ta `file_name`. |
| 81 | Mo ta `file_content`. |
| 82 | Dong trong. |
| 83 | Mo ta khoi Returns. |
| 84 | Mo ta thong ke tra ve. |
| 85 | Docstring ket thuc. |
| 86 | Bat dau khoi `try`. |
| 87 | Comment: load document content. |
| 88 | Neu co `file_content` thi dung no. |
| 89 | Gan text tu `file_content`. |
| 90 | Nhanh else. |
| 91 | Doc file tu duong dan. |
| 92 | Lay text tu `doc` neu doc ton tai. |
| 93 | Dong trong. |
| 94 | Neu text rong thi return error. |
| 95 | Tra ve dict loi va chunks=0. |
| 96 | Dong trong. |
| 97 | Comment: tao doc_id co prefix. |
| 98 | Tao `doc_id` bang `_prefix_id`. |
| 99 | Tao `Document` voi id, name, path, text. |
| 100 | Dong trong. |
| 101 | Comment: tao chunks. |
| 102 | Goi `chunk_text_fn` voi chunk_size=6, overlap=1. |
| 103 | Khoi tao list `chunks`. |
| 104 | Lap qua tung chunk_text va chi so. |
| 105 | Tao `chunk_id` theo doc_id va index. |
| 106 | Tao `Chunk` va them vao list. |
| 107 | Dong trong. |
| 108 | Neu khong co chunk thi return error. |
| 109 | Tra ve dict loi va chunks=0. |
| 110 | Dong trong. |
| 111 | Comment: tao embeddings. |
| 112 | Lay embedder (lazy). |
| 113 | Embed danh sach chunk text. |
| 114 | Lap qua chunk va embedding. |
| 115 | Gan embedding vao chunk. |
| 116 | Dong trong. |
| 117 | Comment: build graph structures. |
| 118 | Tao `tag_map` tu TF-IDF. |
| 119 | Tao canh tuong dong. |
| 120 | Tao canh theo thu tu chunk. |
### Lines 121-240
| Line | Giai thich |
| --- | --- |
| 121 | Tao `doc_tag_rows` tu tag_map. |
| 122 | Dong trong. |
| 123 | Comment: ghi du lieu vao Neo4j. |
| 124 | Lay `GraphWriter`. |
| 125 | Bat dau khoi `try` de dam bao close. |
| 126 | Ensure index va constraint can thiet. |
| 127 | Ghi document vao graph. |
| 128 | Ghi chunks vao graph. |
| 129 | Ghi tags vao graph. |
| 130 | Ghi doc-tag relations. |
| 131 | Ghi sequence edges. |
| 132 | Ghi similarity edges. |
| 133 | `finally` de dong ket noi. |
| 134 | Dong writer. |
| 135 | Dong trong. |
| 136 | Bat dau return thong ke. |
| 137 | Tra ve `document_id`. |
| 138 | Tra ve so chunks. |
| 139 | Tra ve so tags. |
| 140 | Tra ve so similarity edges. |
| 141 | Dong dict return. |
| 142 | Dong trong. |
| 143 | Bat dau `except` neu co loi. |
| 144 | Log loi khi index document that bai. |
| 145 | Tra ve dict loi. |
| 146 | Dong trong. |
| 147 | Dinh nghia `remove_document`. |
| 148 | Docstring bat dau. |
| 149 | Mo ta xoa document va chunk. |
| 150 | Dong trong. |
| 151 | Mo ta Args. |
| 152 | Mo ta `library_id`. |
| 153 | Mo ta `file_name`. |
| 154 | Dong trong. |
| 155 | Mo ta Returns. |
| 156 | Tra ve True neu thanh cong. |
| 157 | Docstring ket thuc. |
| 158 | Bat dau khoi `try`. |
| 159 | Tao `doc_id` co prefix. |
| 160 | Lay writer. |
| 161 | Bat dau `try` trong de dong writer. |
| 162 | Xoa document va chunk. |
| 163 | Prune orphans sau khi xoa. |
| 164 | `finally` de dong writer. |
| 165 | Dong writer. |
| 166 | Tra ve True neu thanh cong. |
| 167 | Bat dau `except`. |
| 168 | Log loi xoa document. |
| 169 | Tra ve False neu that bai. |
| 170 | Dong trong. |
| 171 | Dinh nghia `remove_library`. |
| 172 | Docstring bat dau. |
| 173 | Mo ta xoa toan bo library. |
| 174 | Dong trong. |
| 175 | Mo ta Args. |
| 176 | Mo ta `library_id`. |
| 177 | Dong trong. |
| 178 | Mo ta Returns. |
| 179 | Tra ve True neu thanh cong. |
| 180 | Docstring ket thuc. |
| 181 | Bat dau khoi `try`. |
| 182 | Lay writer. |
| 183 | Bat dau `try` trong de dong writer. |
| 184 | Comment: xoa documents theo prefix. |
| 185 | Mo session Neo4j. |
| 186 | Chay query xoa Document. |
| 187 | Bat dau chuoi Cypher. |
| 188 | MATCH Document theo prefix. |
| 189 | WHERE id STARTS WITH prefix. |
| 190 | DETACH DELETE Document. |
| 191 | Dong chuoi Cypher. |
| 192 | Truyen tham so prefix. |
| 193 | Dong goi `session.run`. |
| 194 | Chay query xoa Chunk. |
| 195 | Bat dau chuoi Cypher. |
| 196 | MATCH Chunk theo prefix. |
| 197 | WHERE id STARTS WITH prefix. |
| 198 | DETACH DELETE Chunk. |
| 199 | Dong chuoi Cypher. |
| 200 | Truyen tham so prefix. |
| 201 | Dong goi `session.run`. |
| 202 | Prune orphans sau khi xoa. |
| 203 | `finally` de dong writer. |
| 204 | Dong writer. |
| 205 | Tra ve True neu thanh cong. |
| 206 | Bat dau `except` neu loi. |
| 207 | Log loi xoa library. |
| 208 | Tra ve False neu that bai. |
| 209 | Dong trong. |
| 210 | Dinh nghia `query`. |
| 211 | Tham so `self`. |
| 212 | Tham so `query` la cau hoi. |
| 213 | Tham so `library_id` tuy chon. |
| 214 | Tham so `top_k`. |
| 215 | Tham so `use_hybrid` (hien chua dung). |
| 216 | Dong ket thuc khai bao ham. |
| 217 | Docstring bat dau. |
| 218 | Mo ta query graph. |
| 219 | Dong trong. |
| 220 | Mo ta Args. |
| 221 | Mo ta `query`. |
| 222 | Mo ta `library_id`. |
| 223 | Mo ta `top_k`. |
| 224 | Dong trong. |
| 225 | Mo ta Returns. |
| 226 | Tra ve text chunk gop lai. |
| 227 | Docstring ket thuc. |
| 228 | Bat dau khoi `try`. |
| 229 | Lay embedder. |
| 230 | Embed cau hoi va lay vector dau. |
| 231 | Dong trong. |
| 232 | Lay writer. |
| 233 | Bat dau `try` trong de dong writer. |
| 234 | Comment: loc theo library neu co. |
| 235 | Neu co `library_id` thi query theo library. |
| 236 | Goi `_query_by_library`. |
| 237 | Nhanh else: query toan bo. |
| 238 | Goi `writer.query_by_embedding`. |
| 239 | Dong trong. |
| 240 | Neu khong co ket qua thi return rong. |
### Lines 241-313
| Line | Giai thich |
| --- | --- |
| 241 | Tra ve chuoi rong khi khong co ket qua. |
| 242 | Dong trong. |
| 243 | Comment: gop text tu ket qua. |
| 244 | Lay list text tu results. |
| 245 | Noi text bang 2 dau xuong dong. |
| 246 | Dong trong. |
| 247 | `finally` de dong writer. |
| 248 | Dong writer. |
| 249 | Dong trong. |
| 250 | Bat dau `except`. |
| 251 | Log loi khi query that bai. |
| 252 | Tra ve chuoi rong. |
| 253 | Dong trong. |
| 254 | Dinh nghia `_query_by_library`. |
| 255 | Tham so `self`. |
| 256 | Tham so `writer`. |
| 257 | Tham so `embedding`. |
| 258 | Tham so `library_id`. |
| 259 | Tham so `top_k`. |
| 260 | Dong ket thuc khai bao ham. |
| 261 | Docstring: query theo prefix library. |
| 262 | Bat dau khoi `try`. |
| 263 | Mo session Neo4j. |
| 264 | Chay query vector index co loc prefix. |
| 265 | Bat dau chuoi Cypher. |
| 266 | Query vector index voi top_k * 2. |
| 267 | Lay node va score. |
| 268 | Loc node theo prefix. |
| 269 | RETURN chunk_id, text, score. |
| 270 | ORDER BY score DESC. |
| 271 | LIMIT $top_k. |
| 272 | Dong chuoi Cypher. |
| 273 | Truyen tham so embedding. |
| 274 | Truyen tham so prefix. |
| 275 | Truyen tham so top_k. |
| 276 | Dong goi `session.run`. |
| 277 | Tra ve list dict tu record. |
| 278 | Bat dau `except` neu query loi. |
| 279 | Log warning khi query theo library that bai. |
| 280 | Tra ve danh sach rong. |
| 281 | Dong trong. |
| 282 | Dinh nghia `get_library_stats`. |
| 283 | Docstring: lay thong ke library. |
| 284 | Bat dau khoi `try`. |
| 285 | Lay writer. |
| 286 | Bat dau `try` trong de dong writer. |
| 287 | Mo session Neo4j. |
| 288 | Chay query dem Document. |
| 289 | Bat dau chuoi Cypher. |
| 290 | MATCH Document theo prefix. |
| 291 | WHERE id STARTS WITH prefix. |
| 292 | RETURN count(d). |
| 293 | Dong chuoi Cypher. |
| 294 | Truyen tham so prefix. |
| 295 | Dong goi `session.run`. |
| 296 | Lay `doc_count` tu ket qua. |
| 297 | Dong trong. |
| 298 | Chay query dem Chunk. |
| 299 | Bat dau chuoi Cypher. |
| 300 | MATCH Chunk theo prefix. |
| 301 | WHERE id STARTS WITH prefix. |
| 302 | RETURN count(c). |
| 303 | Dong chuoi Cypher. |
| 304 | Truyen tham so prefix. |
| 305 | Dong goi `session.run`. |
| 306 | Lay `chunk_count` tu ket qua. |
| 307 | Dong trong. |
| 308 | Tra ve dict thong ke. |
| 309 | `finally` de dong writer. |
| 310 | Dong writer. |
| 311 | Bat dau `except` neu loi. |
| 312 | Log loi khi lay thong ke. |
| 313 | Tra ve dict 0 neu that bai. |
## backend/app/utils/rag/cli.py
Vai tro: cung cap CLI ingest/query/watch cho GraphRAG.

| Line | Giai thich |
| --- | --- |
| 1 | Import `argparse` de parse CLI. |
| 2 | Import `json` de in ket qua. |
| 3 | Import `hashlib` de tao signature. |
| 4 | Import `time` de sleep trong watch. |
| 5 | Import `Path` de xu ly duong dan. |
| 6 | Dong trong. |
| 7 | Import `IngestConfig`, `QueryConfig`. |
| 8 | Import `ingest_corpus`. |
| 9 | Import `retrieve`. |
| 10 | Dong trong. |
| 11 | Dong trong de tach khoi. |
| 12 | Dinh nghia `_add_common_neo4j_args`. |
| 13 | Them tham so `--neo4j-uri`. |
| 14 | Them tham so `--neo4j-user`. |
| 15 | Them tham so `--neo4j-password`. |
| 16 | Them tham so `--neo4j-database`. |
| 17 | Dong trong. |
| 18 | Dong trong de tach khoi. |
| 19 | Dinh nghia `main`. |
| 20 | Tao parser voi description. |
| 21 | Tao subparsers voi `command` bat buoc. |
| 22 | Dong trong. |
| 23 | Tao subparser `ingest`. |
| 24 | Them tham so `--source`. |
| 25 | Them tham so `--chunk-size`. |
| 26 | Them tham so `--chunk-overlap`. |
| 27 | Them tham so `--top-k-tags`. |
| 28 | Them tham so `--similarity-top-k`. |
| 29 | Them tham so `--similarity-threshold`. |
| 30 | Them co `--enable-ner`. |
| 31 | Them co `--disable-ner` de tat NER. |
| 32 | Them tham so `--ner-model`. |
| 33 | Them tham so `--subject-name`. |
| 34 | Them tham so `--default-chapter-name`. |
| 35 | Them tham so `--state-path`. |
| 36 | Them tham so `--embedding-model`. |
| 37 | Them cac tham so Neo4j chung. |
| 38 | Dong trong. |
| 39 | Tao subparser `query`. |
| 40 | Them tham so bat buoc `question`. |
| 41 | Them tham so `--top-k`. |
| 42 | Them co `--hybrid` de bat hybrid. |
| 43 | Them tham so `--hybrid-alpha`. |
| 44 | Them tham so `--bm25-top-k`. |
| 45 | Them tham so `--embedding-model`. |
| 46 | Them cac tham so Neo4j chung. |
| 47 | Dong trong. |
| 48 | Tao subparser `watch`. |
| 49 | Them tham so `--source`. |
| 50 | Them tham so `--interval`. |
| 51 | Them tham so `--chunk-size`. |
| 52 | Them tham so `--chunk-overlap`. |
| 53 | Them tham so `--top-k-tags`. |
| 54 | Them tham so `--similarity-top-k`. |
| 55 | Them tham so `--similarity-threshold`. |
| 56 | Them co `--enable-ner`. |
| 57 | Them co `--disable-ner` de tat NER. |
| 58 | Them tham so `--ner-model`. |
| 59 | Them tham so `--subject-name`. |
| 60 | Them tham so `--default-chapter-name`. |
| 61 | Them tham so `--state-path`. |
| 62 | Them tham so `--embedding-model`. |
| 63 | Them cac tham so Neo4j chung. |
| 64 | Dong trong. |
| 65 | Parse CLI args. |
| 66 | Neu command la `ingest`. |
| 67 | Tao `IngestConfig` tu args. |
| 68 | Truyen `source_dir`. |
| 69 | Truyen `neo4j_uri`. |
| 70 | Truyen `neo4j_user`. |
| 71 | Truyen `neo4j_password`. |
| 72 | Truyen `neo4j_database`. |
| 73 | Truyen `embedding_model`. |
| 74 | Truyen `chunk_size`. |
| 75 | Truyen `chunk_overlap`. |
| 76 | Truyen `top_k_tags`. |
| 77 | Truyen `similarity_top_k`. |
| 78 | Truyen `similarity_threshold`. |
| 79 | Truyen `enable_ner`. |
| 80 | Truyen `ner_model`. |
| 81 | Truyen `subject_name`. |
| 82 | Truyen `default_chapter_name`. |
| 83 | Truyen `state_path`. |
| 84 | Dong khoi tao config. |
| 85 | Chay ingest va lay ket qua. |
| 86 | In ket qua JSON. |
| 87 | Nhanh `query`. |
| 88 | Tao `QueryConfig` tu args. |
| 89 | Truyen `neo4j_uri`. |
| 90 | Truyen `neo4j_user`. |
| 91 | Truyen `neo4j_password`. |
| 92 | Truyen `neo4j_database`. |
| 93 | Truyen `embedding_model`. |
| 94 | Truyen `top_k`. |
| 95 | Truyen `use_hybrid`. |
| 96 | Truyen `hybrid_alpha`. |
| 97 | Truyen `bm25_top_k`. |
| 98 | Dong khoi tao config. |
| 99 | Chay `retrieve` voi cau hoi. |
| 100 | In ket qua JSON (giu unicode). |
| 101 | Nhanh `watch`. |
| 102 | Dinh nghia ham `snapshot_signature`. |
| 103 | Khoi tao list `parts`. |
| 104 | Lap qua file trong folder. |
| 105 | Neu la file thi xu ly. |
| 106 | Lay stat file. |
| 107 | Them string mtime+size vao parts. |
| 108 | Tra ve hash cua signature. |
| 109 | Dong trong. |
| 110 | Khoi tao `prev_sig` = None. |
| 111 | Vong lap vo han. |
| 112 | Tinh signature hien tai. |
| 113 | Neu signature thay doi. |
| 114 | Tao `IngestConfig` tu args. |
| 115 | Truyen `source_dir`. |
| 116 | Truyen `neo4j_uri`. |
| 117 | Truyen `neo4j_user`. |
| 118 | Truyen `neo4j_password`. |
| 119 | Truyen `neo4j_database`. |
| 120 | Truyen `embedding_model`. |
| 121 | Truyen `chunk_size`. |
| 122 | Truyen `chunk_overlap`. |
| 123 | Truyen `top_k_tags`. |
| 124 | Truyen `similarity_top_k`. |
| 125 | Truyen `similarity_threshold`. |
| 126 | Truyen `enable_ner`. |
| 127 | Truyen `ner_model`. |
| 128 | Truyen `subject_name`. |
| 129 | Truyen `default_chapter_name`. |
| 130 | Truyen `state_path`. |
| 131 | Dong khoi tao config. |
| 132 | In thong bao change detected. |
| 133 | Chay ingest va lay ket qua. |
| 134 | In ket qua JSON. |
| 135 | Cap nhat `prev_sig`. |
| 136 | Sleep theo `interval`. |
| 137 | Dong trong. |
| 138 | Dong trong de tach khoi. |
| 139 | Guard `if __name__ == "__main__"`. |
| 140 | Goi `main()`. |
## backend/app/utils/rag/README.md
Vai tro: tai lieu huong dan va mo ta module RAG.

### Lines 1-120
| Line | Giai thich |
| --- | --- |
| 1 | Tieu de H1 cua README. |
| 2 | Dong trong. |
| 3 | Tieu de H2 "Overview". |
| 4 | Mo ta tong quan pipeline RAG va chuc nang. |
| 5 | Dong trong. |
| 6 | Tieu de H2 "Features". |
| 7 | Bullet: doc tai lieu (PDF/DOCX/OCR). |
| 8 | Bullet: chunking co overlap. |
| 9 | Bullet: entity extraction. |
| 10 | Bullet: luu do thi trong Neo4j. |
| 11 | Bullet: semantic search bang embedding. |
| 12 | Bullet: query interface. |
| 13 | Dong trong. |
| 14 | Tieu de H2 "Architecture". |
| 15 | Dong trong. |
| 16 | Bat dau code block (tree). |
| 17 | Duong dan goc module. |
| 18 | __init__.py va mo ta. |
| 19 | config.py va mo ta. |
| 20 | pipeline.py va mo ta. |
| 21 | query.py va mo ta. |
| 22 | graph.py va mo ta. |
| 23 | chunker.py va mo ta. |
| 24 | loaders.py va mo ta. |
| 25 | embeddings.py va mo ta. |
| 26 | enrichment.py va mo ta. |
| 27 | state.py va mo ta. |
| 28 | Ket thuc code block. |
| 29 | Dong trong. |
| 30 | Tieu de H2 "Usage". |
| 31 | Dong trong. |
| 32 | Tieu de H3 "Document Ingestion". |
| 33 | Dong trong. |
| 34 | Bat dau code block Python. |
| 35 | Import `IngestConfig`. |
| 36 | Import `ingest_corpus`. |
| 37 | Dong trong. |
| 38 | Comment cau hinh ingest. |
| 39 | Khoi tao `IngestConfig` (bat dau). |
| 40 | Tham so neo4j_uri. |
| 41 | Tham so neo4j_user. |
| 42 | Tham so neo4j_password. |
| 43 | Tham so embedding_model. |
| 44 | Tham so chunk_size. |
| 45 | Tham so chunk_overlap. |
| 46 | Dong khoi tao config. |
| 47 | Dong trong. |
| 48 | Comment ingest documents. |
| 49 | Gan `corpus_path`. |
| 50 | Goi `ingest_corpus`. |
| 51 | Ket thuc code block. |
| 52 | Dong trong. |
| 53 | Tieu de H3 "Querying". |
| 54 | Dong trong. |
| 55 | Bat dau code block Python. |
| 56 | Import `QueryConfig`. |
| 57 | Import `retrieve`. |
| 58 | Dong trong. |
| 59 | Comment cau hinh query. |
| 60 | Khoi tao `QueryConfig` (bat dau). |
| 61 | Tham so neo4j_uri. |
| 62 | Tham so neo4j_user. |
| 63 | Tham so neo4j_password. |
| 64 | Tham so embedding_model. |
| 65 | Tham so top_k. |
| 66 | Dong khoi tao config. |
| 67 | Dong trong. |
| 68 | Comment retrieve chunks. |
| 69 | Gan bien `question`. |
| 70 | Goi `retrieve`. |
| 71 | Dong trong. |
| 72 | Vong lap in ket qua. |
| 73 | In diem (score). |
| 74 | In text cua chunk. |
| 75 | Ket thuc code block. |
| 76 | Dong trong. |
| 77 | Tieu de H3 "Integration with RAG Service". |
| 78 | Dong trong. |
| 79 | Mo ta diem tich hop chinh. |
| 80 | Dong trong. |
| 81 | Bat dau code block Python. |
| 82 | Import cac ham tu rag_service. |
| 83 | Ten ham `extract_text_from_file`. |
| 84 | Ten ham `build_graph_rag_index`. |
| 85 | Ten ham `query_graph_rag`. |
| 86 | Dong khoi import. |
| 87 | Dong trong. |
| 88 | Comment: extract text. |
| 89 | Goi `extract_text_from_file`. |
| 90 | Dong trong. |
| 91 | Comment: build RAG index. |
| 92 | Bat dau goi `build_graph_rag_index`. |
| 93 | Truyen `corpus_path`. |
| 94 | Truyen `neo4j_uri`. |
| 95 | Dong goi build index. |
| 96 | Dong trong. |
| 97 | Comment: query index. |
| 98 | Bat dau goi `query_graph_rag`. |
| 99 | Truyen `question`. |
| 100 | Truyen `neo4j_uri`. |
| 101 | Dong goi query. |
| 102 | Ket thuc code block. |
| 103 | Dong trong. |
| 104 | Tieu de H2 "Configuration". |
| 105 | Dong trong. |
| 106 | Tieu de H3 "Environment Variables". |
| 107 | Dong trong. |
| 108 | Bat dau code block bash. |
| 109 | Comment: ket noi Neo4j. |
| 110 | Bien `NEO4J_URI`. |
| 111 | Bien `NEO4J_USER`. |
| 112 | Bien `NEO4J_PASSWORD`. |
| 113 | Dong trong. |
| 114 | Comment: embedding model. |
| 115 | Bien `EMBEDDING_MODEL`. |
| 116 | Dong trong. |
| 117 | Comment: chunking parameters. |
| 118 | Bien `CHUNK_SIZE`. |
| 119 | Bien `CHUNK_OVERLAP`. |
| 120 | Ket thuc code block. |
### Lines 121-235
| Line | Giai thich |
| --- | --- |
| 121 | Dong trong. |
| 122 | Tieu de H3 "IngestConfig". |
| 123 | Dong trong. |
| 124 | Bat dau code block Python. |
| 125 | Annotation `@dataclass` (vi du). |
| 126 | Dinh nghia class IngestConfig (vi du). |
| 127 | Field `neo4j_uri` (vi du). |
| 128 | Field `neo4j_user` (vi du). |
| 129 | Field `neo4j_password` (vi du). |
| 130 | Field `embedding_model` (vi du). |
| 131 | Field `chunk_size` (vi du). |
| 132 | Field `chunk_overlap` (vi du). |
| 133 | Ket thuc code block. |
| 134 | Dong trong. |
| 135 | Tieu de H3 "QueryConfig". |
| 136 | Dong trong. |
| 137 | Bat dau code block Python. |
| 138 | Annotation `@dataclass` (vi du). |
| 139 | Dinh nghia class QueryConfig (vi du). |
| 140 | Field `neo4j_uri` (vi du). |
| 141 | Field `neo4j_user` (vi du). |
| 142 | Field `neo4j_password` (vi du). |
| 143 | Field `embedding_model` (vi du). |
| 144 | Field `top_k` (vi du). |
| 145 | Ket thuc code block. |
| 146 | Dong trong. |
| 147 | Tieu de H2 "Dependencies". |
| 148 | Dong trong. |
| 149 | Bat dau code block bash. |
| 150 | Comment: core dependencies. |
| 151 | Phu thuoc `neo4j`. |
| 152 | Phu thuoc `sentence-transformers`. |
| 153 | Phu thuoc `scikit-learn`. |
| 154 | Dong trong. |
| 155 | Comment: document processing. |
| 156 | Phu thuoc `pypdf`. |
| 157 | Phu thuoc `python-docx`. |
| 158 | Dong trong. |
| 159 | Comment: OCR optional. |
| 160 | Phu thuoc `pytesseract`. |
| 161 | Phu thuoc `opencv-python`. |
| 162 | Phu thuoc `pillow`. |
| 163 | Ket thuc code block. |
| 164 | Dong trong. |
| 165 | Tieu de H2 "Graph Schema". |
| 166 | Dong trong. |
| 167 | Mo ta cau truc do thi. |
| 168 | Dong trong. |
| 169 | Bat dau code block (schema). |
| 170 | Quan he Document-Chunk. |
| 171 | Quan he Chunk-Entity. |
| 172 | Quan he Entity-Entity. |
| 173 | Mo ta thuoc tinh Chunk. |
| 174 | Ket thuc code block. |
| 175 | Dong trong. |
| 176 | Tieu de H2 "Migration Notes". |
| 177 | Dong trong. |
| 178 | Mo ta viec di chuyen module sang vi tri moi. |
| 179 | Dong trong. |
| 180 | Nhac de "Old imports". |
| 181 | Bat dau code block Python. |
| 182 | Vi du import cu (old). |
| 183 | Vi du import cu (old). |
| 184 | Ket thuc code block. |
| 185 | Dong trong. |
| 186 | Nhac de "New imports". |
| 187 | Bat dau code block Python. |
| 188 | Vi du import moi (new). |
| 189 | Vi du import moi (new). |
| 190 | Ket thuc code block. |
| 191 | Dong trong. |
| 192 | Tieu de H2 "CLI Usage". |
| 193 | Dong trong. |
| 194 | Cau mo ta co CLI tool. |
| 195 | Dong trong. |
| 196 | Bat dau code block bash. |
| 197 | Comment: ingest documents. |
| 198 | Vi du lenh ingest. |
| 199 | Dong trong. |
| 200 | Comment: query. |
| 201 | Vi du lenh query. |
| 202 | Ket thuc code block. |
| 203 | Dong trong. |
| 204 | Tieu de H2 "Performance Considerations". |
| 205 | Dong trong. |
| 206 | Bullet: chunking lon nho. |
| 207 | Bullet: embedding model nho/nhanh. |
| 208 | Bullet: top-k cao thi cham. |
| 209 | Bullet: can index trong Neo4j. |
| 210 | Dong trong. |
| 211 | Tieu de H2 "Troubleshooting". |
| 212 | Dong trong. |
| 213 | Tieu de H3 "Neo4j Connection Errors". |
| 214 | Bat dau code block Python. |
| 215 | Comment: kiem tra Neo4j dang chay. |
| 216 | Lenh docker ps | grep neo4j. |
| 217 | Dong trong. |
| 218 | Comment: kiem tra ket noi. |
| 219 | Import GraphDatabase. |
| 220 | Tao driver ket noi. |
| 221 | Goi verify_connectivity. |
| 222 | Ket thuc code block. |
| 223 | Dong trong. |
| 224 | Tieu de H3 "Embedding Errors". |
| 225 | Bat dau code block Python. |
| 226 | Comment: tai model thu cong. |
| 227 | Import SentenceTransformer. |
| 228 | Tao model tu ten. |
| 229 | Ket thuc code block. |
| 230 | Dong trong. |
| 231 | Tieu de H3 "OCR Issues". |
| 232 | Bat dau code block bash. |
| 233 | Comment: cai Tesseract. |
| 234 | Lenh apt-get install. |
| 235 | Ket thuc code block. |
