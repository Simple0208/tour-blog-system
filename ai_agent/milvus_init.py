# ai_agent/milvus_init.py
from pymilvus import MilvusClient, DataType
import os
from dotenv import load_dotenv

load_dotenv()
MILVUS_HOST = os.getenv("MILVUS_HOST")
MILVUS_PORT = os.getenv("MILVUS_PORT")
COLLECTION_NAME = os.getenv("MILVUS_COLLECTION")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM"))

client = MilvusClient(uri=f"http://{MILVUS_HOST}:{MILVUS_PORT}")

def init_milvus_collection():
    # 删除旧集合
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)
        print(f"已删除旧集合: {COLLECTION_NAME}")

    # 创建schema
    schema = MilvusClient.create_schema(
        auto_id=True,
        primary_field="id"
    )
    schema.add_field(field_name="id", datatype=DataType.INT64, is_primary=True, auto_id=True)
    schema.add_field(field_name="post_id", datatype=DataType.INT64)
    schema.add_field(field_name="text", datatype=DataType.VARCHAR, max_length=65535)
    schema.add_field(field_name="embedding", datatype=DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM)

    # 创建集合
    client.create_collection(
        collection_name=COLLECTION_NAME,
        schema=schema
    )

    # ✅ 准备索引参数对象
    index_params = client.prepare_index_params()
    index_params.add_index(
        field_name="embedding",
        index_type="IVF_FLAT",
        metric_type="L2",
        params={"nlist": 128}
    )

    # ✅ 使用IndexParams对象创建索引
    client.create_index(
        collection_name=COLLECTION_NAME,
        index_params=index_params
    )

    # 加载集合
    client.load_collection(COLLECTION_NAME)
    print(f"Milvus集合 {COLLECTION_NAME} 创建并建立索引完成 ✅")

if __name__ == "__main__":
    init_milvus_collection()
