from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel 

from text2sql.llm import structured
from text2sql.prompts import get_prompt


class SQLAnswer(BaseModel):
    sql_query: str
    explanation: str
    conditions_applied: list[str]


sql_chain = get_prompt("sql") | structured(SQLAnswer) | RunnableLambda(lambda a: a.model_dump())


def no_sql(explanation, conditions):
    return {"sql_query": "", "explanation": explanation, "conditions_applied": conditions}


def vague_words(x):
    return [w for w in x["vague"] if w.strip(" .").lower() not in ("", "none")]


refused_reply = RunnableLambda(lambda x: no_sql(
    "Only questions that read data are supported.", ["REFUSED"]))

missing_reply = RunnableLambda(lambda x: no_sql(
    "The schema does not include: " + ", ".join(x["missing"].items),
    ["MISSING: " + item for item in x["missing"].items]))

clarify_reply = RunnableLambda(lambda x: no_sql(
    "Please define: " + ", ".join(vague_words(x)),
    ["UNCLEAR: " + word for word in vague_words(x)]))