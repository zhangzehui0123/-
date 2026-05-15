"""构建数据库和向量库"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.seed_data import seed_all, save_sample_json
from src.data_collection.review_scraper import ReviewScraper
from src.rag.document_loader import load_all_documents
from src.rag.text_splitter import split_documents
from src.rag.vector_store import VectorStore


def main():
    print("=== 构建数据库 ===")

    # 1. 初始化SQLite并填充数据
    print("\n[1/4] 初始化SQLite数据库...")
    seed_all()
    save_sample_json()

    # 2. 生成评测数据(如果不存在)
    print("\n[2/4] 准备评测数据...")
    review_scraper = ReviewScraper()
    review_scraper.generate_sample_reviews()

    # 3. 加载文档并切分
    print("\n[3/4] 加载并切分文档...")
    docs = load_all_documents()
    chunks = split_documents(docs)

    # 4. 构建向量库
    print("\n[4/4] 构建ChromaDB向量库...")
    vs = VectorStore()
    vs.clear()
    vs.add_documents(chunks)

    print("\n=== 构建完成 ===")
    print(f"SQLite数据库: data/car.db")
    print(f"ChromaDB向量库: data/chroma_db/")


if __name__ == "__main__":
    main()
