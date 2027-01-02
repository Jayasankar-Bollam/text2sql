from fastapi import FastAPI
from pydantic import BaseModel, Field

from text2sql.pipeline import pipeline

api = FastAPI(title="Text-to-SQL")


class Request(BaseModel):
    database_context: str = Field(min_length=1, max_length=5000)
    question: str = Field(min_length=1, max_length=1000)


class Result(BaseModel):
    sql_query: str
    explanation: str
    tables_used: list[str]
    conditions_applied: list[str]


def to_input(item):
    return {"schema": item.database_context, "question": item.question}


@api.get("/health")
def health():
    return {"status": "ok"}


@api.post("/query", response_model=Result)
def query(item: Request):
    return pipeline.invoke(to_input(item), config={"metadata": {"langfuse_tags": ["single"]}})


@api.post("/queries", response_model=list[Result])
def queries(items: list[Request]):
    return pipeline.batch(
        [to_input(i) for i in items],
        config={"max_concurrency": 2, "metadata": {"langfuse_tags": ["batch"]}},
    )