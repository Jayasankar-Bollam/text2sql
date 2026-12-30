from langchain.chat_models import init_chat_model

from text2sql import cache  # turns the cache on
from text2sql import config

options = {"max_retries": config.MAX_RETRIES}
# from langchain_core.rate_limiters import InMemoryRateLimiter  # [rate limit]
# options["rate_limiter"] = InMemoryRateLimiter(requests_per_second=14 / 60, max_bucket_size=1)  # [rate limit]

main_model = init_chat_model(config.MAIN_MODEL, **options)
fallback_model = init_chat_model(config.FALLBACK_MODEL, **options)
llm = main_model.with_fallbacks([fallback_model])


def structured(shape):
    """Make the model answer in a fixed shape, with the same backup."""
    return main_model.with_structured_output(shape).with_fallbacks(
        [fallback_model.with_structured_output(shape)]
    )