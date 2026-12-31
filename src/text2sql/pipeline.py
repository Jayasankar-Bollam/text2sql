import os

from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langfuse.langchain import CallbackHandler

from text2sql import config
from text2sql.analysis import analysis
from text2sql.result import make_result
from text2sql.routing import branch


def preprocess(x):
    return {"schema": x["schema"].strip(), "question": x["question"].strip()}


pipeline = (
    RunnableLambda(preprocess)
    | analysis
    | RunnablePassthrough.assign(answer=branch)
    | RunnableLambda(make_result)
)

tracer = CallbackHandler() if os.environ.get("LANGFUSE_SECRET_KEY") else None
if tracer:
    pipeline = pipeline.with_config(run_name="text2sql", callbacks=[tracer])