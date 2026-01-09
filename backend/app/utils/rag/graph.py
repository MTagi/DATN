from typing import Dict, Iterable, List, Sequence

from neo4j import GraphDatabase, Session

from .chunker import Chunk
from .loaders import Document


class GraphWriter:
    def __init__(self, uri: str, user: str, password: str, database: str = "neo4j"):
        self.uri = uri
        self.user = user
        self.password = password
        self.database = database
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self) -> None:
        self.driver.close()

    def ensure_indexes(self, embedding_dim: int) -> None:
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._create_constraints)
            session.execute_write(self._create_vector_index, embedding_dim)
            session.execute_write(self._create_fulltext_index)

    @staticmethod
    def _create_constraints(tx: Session) -> None:
        tx.run("CREATE CONSTRAINT doc_id IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT chunk_id IF NOT EXISTS FOR (c:Chunk) REQUIRE c.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT tag_name IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE")
        tx.run("CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
        tx.run("CREATE CONSTRAINT subject_name IF NOT EXISTS FOR (s:Subject) REQUIRE s.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT chapter_id IF NOT EXISTS FOR (c:Chapter) REQUIRE c.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT lesson_id IF NOT EXISTS FOR (l:Lesson) REQUIRE l.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT resource_id IF NOT EXISTS FOR (r:Resource) REQUIRE r.id IS UNIQUE")
        tx.run("CREATE CONSTRAINT concept_name IF NOT EXISTS FOR (c:Concept) REQUIRE c.name IS UNIQUE")
        tx.run("CREATE CONSTRAINT skill_name IF NOT EXISTS FOR (s:Skill) REQUIRE s.name IS UNIQUE")

    @staticmethod
    def _create_vector_index(tx: Session, embedding_dim: int) -> None:
        query = """
        SHOW INDEXES WHERE name = $index_name
        """
        result = tx.run(query, index_name="chunk_embeddings")
        if result.peek() is None:
            tx.run(
                """
                CALL db.index.vector.createNodeIndex(
                    $index_name,
                    'Chunk',
                    'embedding',
                    $dimension,
                    'cosine'
                )
                """,
                index_name="chunk_embeddings",
                dimension=embedding_dim,
            )

    @staticmethod
    def _create_fulltext_index(tx: Session) -> None:
        tx.run("CREATE FULLTEXT INDEX chunk_fulltext IF NOT EXISTS FOR (c:Chunk) ON EACH [c.text]")

    def write_documents(self, documents: Sequence[Document]) -> None:
        payload = [
            {"id": doc.id, "name": doc.name, "path": str(doc.path), "text": doc.text} for doc in documents
        ]
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_documents, payload)

    @staticmethod
    def _merge_documents(tx: Session, documents: List[dict]) -> None:
        tx.run(
            """
            UNWIND $documents AS doc
            MERGE (d:Document {id: doc.id})
            SET d.name = doc.name,
                d.path = doc.path,
                d.word_count = size(split(doc.text, ' ')),
                d.updated_at = timestamp()
            """,
            documents=documents,
        )

    def write_chunks(self, chunks: Sequence[Chunk]) -> None:
        payload = [chunk.__dict__ for chunk in chunks]
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_chunks, payload)

    @staticmethod
    def _merge_chunks(tx: Session, chunks: List[dict]) -> None:
        tx.run(
            """
            UNWIND $chunks AS chunk
            MATCH (d:Document {id: chunk.doc_id})
            MERGE (c:Chunk {id: chunk.id})
            SET c.text = chunk.text,
                c.order = chunk.order,
                c.embedding = chunk.embedding,
                c.updated_at = timestamp()
            MERGE (d)-[:HAS_CHUNK]->(c)
            """,
            chunks=chunks,
        )

    def write_tags(self, tag_to_chunks: Dict[str, List[str]]) -> None:
        rows = [{"tag": tag, "chunk_ids": chunk_ids} for tag, chunk_ids in tag_to_chunks.items()]
        if not rows:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_tags, rows)

    @staticmethod
    def _merge_tags(tx: Session, rows: List[dict]) -> None:
        tx.run(
            """
            UNWIND $rows AS row
            MERGE (t:Tag {name: row.tag})
            WITH t, row
            UNWIND row.chunk_ids AS chunk_id
            MATCH (c:Chunk {id: chunk_id})
            MERGE (c)-[:MENTIONS]->(t)
            MERGE (t)-[:TAGGED]->(c)
            """,
            rows=rows,
        )

    def write_entities(self, entities: List[dict]) -> None:
        if not entities:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_entities, entities)

    @staticmethod
    def _merge_entities(tx: Session, entities: List[dict]) -> None:
        tx.run(
            """
            UNWIND $entities AS ent
            MERGE (e:Entity {name: ent.name})
            SET e.label = coalesce(e.label, ent.label),
                e.updated_at = timestamp()
            WITH e, ent
            MATCH (c:Chunk {id: ent.chunk_id})
            MERGE (c)-[r:MENTIONS_ENTITY]->(e)
            SET r.score = ent.score,
                r.label = ent.label,
                r.updated_at = timestamp()
            MERGE (e)-[:MENTIONED_IN]->(c)
            """,
            entities=entities,
        )

    def write_subject(self, subject: dict) -> None:
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_subject, subject)

    @staticmethod
    def _merge_subject(tx: Session, subject: dict) -> None:
        tx.run(
            """
            MERGE (s:Subject {id: $id})
            SET s.name = $name,
                s.updated_at = timestamp()
            """,
            subject,
        )

    def write_chapters(self, chapters: List[dict]) -> None:
        if not chapters:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_chapters, chapters)

    @staticmethod
    def _merge_chapters(tx: Session, chapters: List[dict]) -> None:
        tx.run(
            """
            UNWIND $chapters AS ch
            MERGE (c:Chapter {id: ch.id})
            SET c.name = ch.name,
                c.order = ch.order,
                c.updated_at = timestamp()
            WITH c, ch
            MERGE (s:Subject {id: ch.subject_id})
            MERGE (s)-[:CONTAINS]->(c)
            MERGE (c)-[:PART_OF]->(s)
            """,
            chapters=chapters,
        )

    def write_lessons(self, lessons: List[dict]) -> None:
        if not lessons:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_lessons, lessons)

    @staticmethod
    def _merge_lessons(tx: Session, lessons: List[dict]) -> None:
        tx.run(
            """
            UNWIND $lessons AS l
            MERGE (lesson:Lesson {id: l.id})
            SET lesson.name = l.name,
                lesson.order = l.order,
                lesson.updated_at = timestamp()
            WITH lesson, l
            MERGE (c:Chapter {id: l.chapter_id})
            MERGE (c)-[:CONTAINS]->(lesson)
            MERGE (lesson)-[:PART_OF]->(c)
            """,
            lessons=lessons,
        )

    def write_resources(self, resources: List[dict]) -> None:
        if not resources:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_resources, resources)

    @staticmethod
    def _merge_resources(tx: Session, resources: List[dict]) -> None:
        tx.run(
            """
            UNWIND $resources AS rsrc
            MERGE (r:Resource {id: rsrc.id})
            SET r.name = rsrc.name,
                r.path = rsrc.path,
                r.type = rsrc.type,
                r.updated_at = timestamp()
            WITH r, rsrc
            MERGE (l:Lesson {id: rsrc.lesson_id})
            MERGE (l)-[:HAS_RESOURCE]->(r)
            MERGE (r)-[:PART_OF]->(l)
            """,
            resources=resources,
        )

    def write_concepts(self, concepts: List[dict]) -> None:
        if not concepts:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_concepts, concepts)

    @staticmethod
    def _merge_concepts(tx: Session, concepts: List[dict]) -> None:
        tx.run(
            """
            UNWIND $concepts AS c
            MERGE (cn:Concept {name: c.name})
            SET cn.updated_at = timestamp()
            """,
            concepts=concepts,
        )

    def write_teaches(self, rows: List[dict]) -> None:
        if not rows:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_teaches, rows)

    @staticmethod
    def _merge_teaches(tx: Session, rows: List[dict]) -> None:
        tx.run(
            """
            UNWIND $rows AS row
            MATCH (l:Lesson {id: row.lesson_id})
            MERGE (c:Concept {name: row.concept})
            MERGE (l)-[r:TEACHES]->(c)
            SET r.weight = row.weight,
                r.updated_at = timestamp()
            """,
            rows=rows,
        )

    def write_explains(self, rows: List[dict]) -> None:
        if not rows:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_explains, rows)

    @staticmethod
    def _merge_explains(tx: Session, rows: List[dict]) -> None:
        tx.run(
            """
            UNWIND $rows AS row
            MATCH (r:Resource {id: row.resource_id})
            MERGE (c:Concept {name: row.concept})
            MERGE (r)-[rel:EXPLAINS]->(c)
            SET rel.weight = row.weight,
                rel.updated_at = timestamp()
            """,
            rows=rows,
        )

    def write_related_concepts(self, edges: List[dict]) -> None:
        if not edges:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_related_concepts, edges)

    @staticmethod
    def _merge_related_concepts(tx: Session, edges: List[dict]) -> None:
        tx.run(
            """
            UNWIND $edges AS e
            MERGE (c1:Concept {name: e.source})
            MERGE (c2:Concept {name: e.target})
            MERGE (c1)-[r:RELATED_TO]->(c2)
            SET r.weight = coalesce(r.weight, 0) + e.weight,
                r.updated_at = timestamp()
            """,
            edges=edges,
        )

    def write_doc_tags(self, rows: List[dict]) -> None:
        if not rows:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_doc_tags, rows)

    @staticmethod
    def _merge_doc_tags(tx: Session, rows: List[dict]) -> None:
        tx.run(
            """
            UNWIND $rows AS row
            MATCH (d:Document {id: row.doc_id})
            MERGE (t:Tag {name: row.tag})
            MERGE (d)-[r:COVERS]->(t)
            SET r.weight = row.count,
                r.updated_at = timestamp()
            MERGE (t)-[:COVERED_IN]->(d)
            """,
            rows=rows,
        )

    def write_sequence_edges(self, edges: List[dict]) -> None:
        if not edges:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_sequence_edges, edges)

    @staticmethod
    def _merge_sequence_edges(tx: Session, edges: List[dict]) -> None:
        tx.run(
            """
            UNWIND $edges AS e
            MATCH (c1:Chunk {id: e.source})
            MATCH (c2:Chunk {id: e.target})
            MERGE (c1)-[r:NEXT]->(c2)
            SET r.gap = e.gap,
                r.updated_at = timestamp()
            """,
            edges=edges,
        )

    def write_similarities(self, edges: Sequence[dict]) -> None:
        if not edges:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._merge_similarities, edges)

    @staticmethod
    def _merge_similarities(tx: Session, edges: List[dict]) -> None:
        tx.run(
            """
            UNWIND $edges AS edge
            MATCH (c1:Chunk {id: edge.source})
            MATCH (c2:Chunk {id: edge.target})
            MERGE (c1)-[r:SIMILAR]->(c2)
            SET r.score = edge.score,
                r.updated_at = timestamp()
            """,
            edges=edges,
        )

    def delete_documents(self, doc_ids: Sequence[str]) -> None:
        if not doc_ids:
            return
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._delete_documents, list(doc_ids))

    @staticmethod
    def _delete_documents(tx: Session, doc_ids: List[str]) -> None:
        tx.run(
            """
            UNWIND $doc_ids AS id
            OPTIONAL MATCH (d:Document {id: id})
            OPTIONAL MATCH (l:Lesson {id: 'lesson::' + id})
            OPTIONAL MATCH (r:Resource {id: 'resource::' + id})
            OPTIONAL MATCH (c:Chunk {doc_id: id})
            DETACH DELETE d, l, r, c
            """,
            doc_ids=doc_ids,
        )

    def prune_orphans(self) -> None:
        with self.driver.session(database=self.database) as session:
            session.execute_write(self._prune_orphans)

    @staticmethod
    def _prune_orphans(tx: Session) -> None:
        tx.run("MATCH (n:Tag) WHERE NOT (n)--() DETACH DELETE n")
        tx.run("MATCH (n:Concept) WHERE NOT (n)--() DETACH DELETE n")
        tx.run("MATCH (n:Entity) WHERE NOT (n)--() DETACH DELETE n")

    def query_by_embedding(self, embedding: List[float], top_k: int = 5) -> List[dict]:
        with self.driver.session(database=self.database) as session:
            result = session.run(
                """
                CALL db.index.vector.queryNodes('chunk_embeddings', $top_k, $embedding)
                YIELD node, score
                OPTIONAL MATCH (d:Document)-[:HAS_CHUNK]->(node)
                OPTIONAL MATCH (node)-[:MENTIONS]->(t:Tag)
                RETURN node.id AS chunk_id,
                       node.text AS text,
                       d.id AS doc_id,
                       d.name AS document,
                       score,
                       collect(DISTINCT t.name) AS tags
                ORDER BY score DESC
                """,
                embedding=embedding,
                top_k=top_k,
            )
            return [record.data() for record in result]

    def query_fulltext(self, query: str, top_k: int = 5) -> List[dict]:
        with self.driver.session(database=self.database) as session:
            result = session.run(
                """
                CALL db.index.fulltext.queryNodes('chunk_fulltext', $q, {limit: $top_k})
                YIELD node, score
                OPTIONAL MATCH (d:Document)-[:HAS_CHUNK]->(node)
                OPTIONAL MATCH (node)-[:MENTIONS]->(t:Tag)
                RETURN node.id AS chunk_id,
                       node.text AS text,
                       d.id AS doc_id,
                       d.name AS document,
                       score,
                       collect(DISTINCT t.name) AS tags
                ORDER BY score DESC
                """,
                q=query,
                top_k=top_k,
            )
            return [record.data() for record in result]
