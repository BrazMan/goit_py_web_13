from pyrate_limiter import Limiter, Rate, Duration

# За документацією лімітер працює по айпі. Тобто ставить ліміт не по користувачу, який залогінено, а по айпі користувача.
# FastAPILimiter більше немає в fastapi-limiter з версії 0.2.*. Посилання на гайд, яким користувався https://github.com/long2ice/fastapi-limiter/pull/79/changes/3cf7da0ab6d943a179be4fdf1c7fd251b21768c5

limiter = Limiter(Rate(1, Duration.SECOND * 1)) # Normal limiter (example)
limiter_for_create = Limiter(Rate(3, Duration.MINUTE)) # 3 per minute, no more
