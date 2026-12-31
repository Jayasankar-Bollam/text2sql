from langchain_core.output_parsers import CommaSeparatedListOutputParser, StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from pydantic import BaseModel

from text2sql.guard import guard_chain
from text2sql.llm import llm, structured
from text2sql.prompts import get_prompt


class Missing(BaseModel):
    items: list[str]


list_parser = CommaSeparatedListOutputParser()
vague_prompt = get_prompt("vague").partial(
    format_instructions=list_parser.get_format_instructions()
)

analysis = RunnableParallel(
    intent=get_prompt("intent") | llm | StrOutputParser(),
    vague=vague_prompt | llm | list_parser,
    missing=get_prompt("missing") | structured(Missing),
    guard=guard_chain,
    schema=RunnablePassthrough().pick("schema"),
    question=RunnablePassthrough().pick("question"),
)