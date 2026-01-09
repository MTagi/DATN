"""
Script import dữ liệu mẫu vào GraphRAG để demo cho báo cáo.
Tạo một đồ thị mẫu về chương trình Toán lớp 10.

Chạy: cd backend && python scripts/import_sample_graph.py
"""

import os
import sys

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# Neo4j connection
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

def create_sample_graph(driver):
    """Tạo đồ thị mẫu về chương trình Toán lớp 10"""

    with driver.session() as session:
        # Xóa dữ liệu cũ của demo
        print("🗑️  Xóa dữ liệu demo cũ...")
        session.run("MATCH (n) WHERE n.demo = true DETACH DELETE n")

        print("📚 Tạo cấu trúc môn học...")

        # Tạo Subject (Môn học)
        session.run("""
            CREATE (s:Subject {
                id: 'demo_math_10',
                name: 'Toán học',
                grade: 10,
                demo: true
            })
        """)

        # Tạo Chapters (Chương)
        chapters = [
            ("ch1", "Chương 1: Mệnh đề và tập hợp", 1),
            ("ch2", "Chương 2: Hàm số bậc nhất và bậc hai", 2),
            ("ch3", "Chương 3: Phương trình và hệ phương trình", 3),
            ("ch4", "Chương 4: Bất đẳng thức và bất phương trình", 4),
        ]

        for ch_id, ch_name, order in chapters:
            session.run("""
                MATCH (s:Subject {id: 'demo_math_10'})
                CREATE (c:Chapter {
                    id: $id,
                    name: $name,
                    order: $order,
                    demo: true
                })
                CREATE (s)-[:CONTAINS]->(c)
                CREATE (c)-[:PART_OF]->(s)
            """, id=f"demo_{ch_id}", name=ch_name, order=order)

        print("📖 Tạo bài học...")

        # Tạo Lessons (Bài học)
        lessons = [
            ("ch1", "lesson1", "Mệnh đề", ["Mệnh đề", "Mệnh đề phủ định", "Mệnh đề kéo theo"]),
            ("ch1", "lesson2", "Tập hợp và các phép toán", ["Tập hợp", "Giao", "Hợp", "Hiệu", "Phần bù"]),
            ("ch2", "lesson1", "Hàm số", ["Hàm số", "Tập xác định", "Đồng biến", "Nghịch biến"]),
            ("ch2", "lesson2", "Hàm số bậc nhất", ["Hàm bậc nhất", "Đồ thị", "Hệ số góc"]),
            ("ch2", "lesson3", "Hàm số bậc hai", ["Parabol", "Đỉnh", "Trục đối xứng", "Biệt thức Delta"]),
            ("ch3", "lesson1", "Phương trình bậc nhất", ["Phương trình", "Nghiệm", "Vô nghiệm"]),
            ("ch3", "lesson2", "Phương trình bậc hai", ["Phương trình bậc hai", "Công thức nghiệm", "Định lý Viete"]),
            ("ch3", "lesson3", "Hệ phương trình bậc nhất", ["Hệ phương trình", "Phương pháp thế", "Phương pháp cộng"]),
            ("ch4", "lesson1", "Bất đẳng thức", ["Bất đẳng thức", "Bất đẳng thức Cauchy", "Chứng minh BĐT"]),
            ("ch4", "lesson2", "Bất phương trình bậc nhất", ["Bất phương trình", "Tập nghiệm"]),
        ]

        for ch_id, lesson_id, lesson_name, concepts in lessons:
            # Tạo lesson
            session.run("""
                MATCH (c:Chapter {id: $chapter_id})
                CREATE (l:Lesson {
                    id: $lesson_id,
                    name: $name,
                    demo: true
                })
                CREATE (c)-[:CONTAINS]->(l)
                CREATE (l)-[:PART_OF]->(c)
            """, chapter_id=f"demo_{ch_id}", lesson_id=f"demo_{lesson_id}_{ch_id}", name=lesson_name)

            # Tạo concepts và liên kết
            for concept_name in concepts:
                session.run("""
                    MERGE (con:Concept {name: $name, demo: true})
                    WITH con
                    MATCH (l:Lesson {id: $lesson_id})
                    MERGE (l)-[:TEACHES]->(con)
                """, name=concept_name, lesson_id=f"demo_{lesson_id}_{ch_id}")

        print("📄 Tạo tài liệu mẫu...")

        # Tạo Documents
        documents = [
            ("doc1", "SGK_Toan_10_Chuong1.pdf", "Sách giáo khoa Toán 10 - Chương 1"),
            ("doc2", "SGK_Toan_10_Chuong2.pdf", "Sách giáo khoa Toán 10 - Chương 2"),
            ("doc3", "De_cuong_on_tap.pdf", "Đề cương ôn tập học kỳ 1"),
        ]

        for doc_id, filename, title in documents:
            session.run("""
                CREATE (d:Document {
                    id: $id,
                    filename: $filename,
                    title: $title,
                    library_id: 'demo_library',
                    demo: true
                })
            """, id=f"demo_{doc_id}", filename=filename, title=title)

        print("📝 Tạo chunks và tags...")

        # Tạo Chunks từ documents
        chunks_data = [
            ("doc1", "chunk1", "Mệnh đề là một câu khẳng định có thể xác định được tính đúng sai. Mệnh đề đúng có giá trị chân lý là Đ, mệnh đề sai có giá trị chân lý là S.",
             ["Mệnh đề", "Giá trị chân lý", "Đúng", "Sai"]),
            ("doc1", "chunk2", "Phủ định của mệnh đề P là mệnh đề không P, ký hiệu là ¬P. Nếu P đúng thì ¬P sai và ngược lại.",
             ["Phủ định", "Mệnh đề", "Ký hiệu"]),
            ("doc1", "chunk3", "Tập hợp là một khái niệm cơ bản của toán học. Mỗi đối tượng trong tập hợp được gọi là phần tử của tập hợp đó.",
             ["Tập hợp", "Phần tử", "Khái niệm"]),
            ("doc2", "chunk1", "Hàm số y = ax + b (a ≠ 0) được gọi là hàm số bậc nhất. Đồ thị của hàm số bậc nhất là một đường thẳng.",
             ["Hàm bậc nhất", "Đồ thị", "Đường thẳng"]),
            ("doc2", "chunk2", "Hàm số y = ax² + bx + c (a ≠ 0) được gọi là hàm số bậc hai. Đồ thị là một parabol có đỉnh I(-b/2a; -Δ/4a).",
             ["Hàm bậc hai", "Parabol", "Đỉnh", "Delta"]),
            ("doc2", "chunk3", "Biệt thức Δ = b² - 4ac. Nếu Δ > 0: phương trình có 2 nghiệm phân biệt. Δ = 0: có nghiệm kép. Δ < 0: vô nghiệm.",
             ["Biệt thức", "Delta", "Nghiệm", "Phương trình bậc hai"]),
            ("doc3", "chunk1", "Định lý Viete: Nếu x1, x2 là hai nghiệm của phương trình ax² + bx + c = 0 thì x1 + x2 = -b/a và x1.x2 = c/a.",
             ["Viete", "Tổng nghiệm", "Tích nghiệm", "Phương trình bậc hai"]),
        ]

        for doc_id, chunk_id, content, tags in chunks_data:
            # Tạo chunk
            session.run("""
                MATCH (d:Document {id: $doc_id})
                CREATE (ch:Chunk {
                    id: $chunk_id,
                    content: $content,
                    demo: true
                })
                CREATE (d)-[:HAS_CHUNK]->(ch)
            """, doc_id=f"demo_{doc_id}", chunk_id=f"demo_{chunk_id}_{doc_id}", content=content)

            # Tạo tags và liên kết
            for tag_name in tags:
                session.run("""
                    MERGE (t:Tag {name: $name, demo: true})
                    WITH t
                    MATCH (ch:Chunk {id: $chunk_id})
                    MERGE (ch)-[:MENTIONS]->(t)
                    MERGE (t)-[:TAGGED]->(ch)
                    WITH t
                    MATCH (d:Document {id: $doc_id})
                    MERGE (d)-[:COVERS]->(t)
                """, name=tag_name, chunk_id=f"demo_{chunk_id}_{doc_id}", doc_id=f"demo_{doc_id}")

        print("🔗 Tạo quan hệ SIMILAR giữa các chunks...")

        # Tạo quan hệ SIMILAR (mô phỏng cosine similarity > 0.55)
        similar_pairs = [
            ("chunk1_doc1", "chunk2_doc1", 0.72),  # Cùng về mệnh đề
            ("chunk1_doc2", "chunk2_doc2", 0.68),  # Cùng về hàm số
            ("chunk2_doc2", "chunk3_doc2", 0.81),  # Cùng về phương trình bậc hai
            ("chunk3_doc2", "chunk1_doc3", 0.75),  # Delta và Viete
        ]

        for chunk1, chunk2, score in similar_pairs:
            session.run("""
                MATCH (c1:Chunk {id: $id1})
                MATCH (c2:Chunk {id: $id2})
                MERGE (c1)-[:SIMILAR {score: $score}]->(c2)
                MERGE (c2)-[:SIMILAR {score: $score}]->(c1)
            """, id1=f"demo_{chunk1}", id2=f"demo_{chunk2}", score=score)

        print("🔗 Tạo quan hệ NEXT (thứ tự chunks)...")

        # Tạo quan hệ NEXT
        session.run("""
            MATCH (c1:Chunk {id: 'demo_chunk1_doc1'})
            MATCH (c2:Chunk {id: 'demo_chunk2_doc1'})
            MATCH (c3:Chunk {id: 'demo_chunk3_doc1'})
            MERGE (c1)-[:NEXT]->(c2)
            MERGE (c2)-[:NEXT]->(c3)
        """)

        session.run("""
            MATCH (c1:Chunk {id: 'demo_chunk1_doc2'})
            MATCH (c2:Chunk {id: 'demo_chunk2_doc2'})
            MATCH (c3:Chunk {id: 'demo_chunk3_doc2'})
            MERGE (c1)-[:NEXT]->(c2)
            MERGE (c2)-[:NEXT]->(c3)
        """)

        print("🔗 Tạo quan hệ RELATED_TO giữa concepts...")

        # Quan hệ giữa các concepts
        related_concepts = [
            ("Mệnh đề", "Phủ định"),
            ("Mệnh đề", "Giá trị chân lý"),
            ("Hàm bậc nhất", "Đồ thị"),
            ("Hàm bậc hai", "Parabol"),
            ("Hàm bậc hai", "Delta"),
            ("Phương trình bậc hai", "Công thức nghiệm"),
            ("Phương trình bậc hai", "Định lý Viete"),
            ("Delta", "Nghiệm"),
        ]

        for c1, c2 in related_concepts:
            session.run("""
                MATCH (con1:Concept {name: $name1})
                MATCH (con2:Concept {name: $name2})
                MERGE (con1)-[:RELATED_TO]->(con2)
            """, name1=c1, name2=c2)

        # Liên kết Document với Chapter
        session.run("""
            MATCH (d:Document {id: 'demo_doc1'})
            MATCH (c:Chapter {id: 'demo_ch1'})
            MERGE (d)-[:COVERS_CHAPTER]->(c)
        """)

        session.run("""
            MATCH (d:Document {id: 'demo_doc2'})
            MATCH (c:Chapter {id: 'demo_ch2'})
            MERGE (d)-[:COVERS_CHAPTER]->(c)
        """)

        print("\n✅ Hoàn thành import dữ liệu mẫu!")

        # Thống kê
        result = session.run("""
            MATCH (n) WHERE n.demo = true
            RETURN labels(n)[0] as label, count(*) as count
            ORDER BY count DESC
        """)

        print("\n📊 Thống kê:")
        for record in result:
            print(f"   {record['label']}: {record['count']}")

        result = session.run("""
            MATCH ()-[r]->()
            WHERE startNode(r).demo = true OR endNode(r).demo = true
            RETURN type(r) as type, count(*) as count
            ORDER BY count DESC
        """)

        print("\n🔗 Relationships:")
        for record in result:
            print(f"   {record['type']}: {record['count']}")


def main():
    print("=" * 60)
    print("  IMPORT DỮ LIỆU MẪU VÀO GRAPHRAG - EXAMAI")
    print("=" * 60)
    print(f"\n🔌 Kết nối Neo4j: {NEO4J_URI}")

    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        driver.verify_connectivity()
        print("✅ Kết nối thành công!")

        create_sample_graph(driver)

        print("\n" + "=" * 60)
        print("  HƯỚNG DẪN XEM ĐỒ THỊ")
        print("=" * 60)
        print(f"""
1. Mở Neo4j Browser: http://localhost:7474

2. Đăng nhập với:
   - Username: {NEO4J_USER}
   - Password: {NEO4J_PASSWORD}

3. Chạy các câu lệnh Cypher sau để xem đồ thị:

   📌 Xem toàn bộ đồ thị demo:
   MATCH (n) WHERE n.demo = true
   RETURN n LIMIT 100

   📌 Xem cấu trúc môn học:
   MATCH path = (s:Subject)-[:CONTAINS*]->(l:Lesson)-[:TEACHES]->(c:Concept)
   WHERE s.demo = true
   RETURN path

   📌 Xem Documents và Chunks:
   MATCH path = (d:Document)-[:HAS_CHUNK]->(ch:Chunk)-[:MENTIONS]->(t:Tag)
   WHERE d.demo = true
   RETURN path

   📌 Xem quan hệ SIMILAR:
   MATCH path = (c1:Chunk)-[r:SIMILAR]->(c2:Chunk)
   WHERE c1.demo = true
   RETURN path

   📌 Đồ thị đẹp nhất (toàn bộ):
   MATCH (n) WHERE n.demo = true
   OPTIONAL MATCH (n)-[r]->(m) WHERE m.demo = true
   RETURN n, r, m

4. Chụp ảnh bằng cách click nút 📷 ở Neo4j Browser
""")

        driver.close()

    except Exception as e:
        print(f"❌ Lỗi: {e}")
        print("\n💡 Đảm bảo Neo4j đang chạy và thông tin kết nối đúng.")
        sys.exit(1)


if __name__ == "__main__":
    main()
