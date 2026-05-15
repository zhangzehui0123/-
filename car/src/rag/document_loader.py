"""文档加载器 - 加载评测文章和相关文档"""
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import PROCESSED_DIR, SAMPLE_DATA_DIR


def load_review_documents() -> list[dict]:
    """加载评测文章文档"""
    docs = []

    # 从 sample_reviews.json 加载
    sample_file = PROCESSED_DIR / "sample_reviews.json"
    if sample_file.exists():
        with open(sample_file, "r", encoding="utf-8") as f:
            reviews = json.load(f)
            for r in reviews:
                docs.append({
                    "page_content": r["content"],
                    "metadata": {
                        "car_name": r.get("car_name", ""),
                        "title": r.get("title", ""),
                        "source": r.get("source", ""),
                        "review_type": r.get("review_type", ""),
                        "doc_type": "review",
                    },
                })

    # 从 processed 目录加载其他评测
    for f in PROCESSED_DIR.glob("*review*.json"):
        if f.name == "sample_reviews.json":
            continue
        try:
            with open(f, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                for r in (data if isinstance(data, list) else [data]):
                    docs.append({
                        "page_content": r.get("content", ""),
                        "metadata": {
                            "car_name": r.get("car_name", ""),
                            "title": r.get("title", ""),
                            "source": f.name,
                            "doc_type": "review",
                        },
                    })
        except Exception:
            pass

    return docs


def load_txt_documents(directory: Path = None) -> list[dict]:
    """加载TXT文本文档"""
    target = directory or PROCESSED_DIR
    docs = []
    for f in target.glob("**/*.txt"):
        try:
            content = f.read_text(encoding="utf-8")
            docs.append({
                "page_content": content,
                "metadata": {"source": str(f), "doc_type": "text"},
            })
        except Exception:
            pass
    return docs


def load_all_documents() -> list[dict]:
    """加载所有可用文档"""
    docs = []
    docs.extend(load_review_documents())
    docs.extend(load_txt_documents())
    print(f"共加载 {len(docs)} 篇文档")
    return docs
