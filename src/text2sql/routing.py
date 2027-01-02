from langchain_core.runnables import RunnableBranch

from text2sql.replies import clarify_reply, missing_reply, refused_reply, sql_chain, vague_words


def is_refused(x):
    intent = x["intent"].lower().strip(" .\"'*\n")
    guard = x["guard"]
    return intent != "read" or guard.prompt_injection or guard.destructive_request



branch = RunnableBranch(
    (is_refused, refused_reply),
    (lambda x: bool(vague_words(x)), clarify_reply),
    (lambda x: bool(x["missing"].items), missing_reply),
    sql_chain,
)