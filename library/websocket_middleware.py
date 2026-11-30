
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import AccessToken


@database_sync_to_async
def get_user_from_token(token):
    User = get_user_model()

    try:
        validated_token = AccessToken(token)

        user_id = validated_token[api_settings.USER_ID_CLAIM]

        user = User.objects.get(
            **{api_settings.USER_ID_FIELD: user_id}
        )

        if not user.is_active:
            return AnonymousUser()

        return user

    except (
        TokenError,
        KeyError,
        User.DoesNotExist,
        ValueError,
        TypeError,
    ):
        return AnonymousUser()


class JWTAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        query_string = scope.get(
            "query_string", b""
        ).decode("utf-8")

        query_params = parse_qs(query_string)

        token = query_params.get("token", [None])[0]

        if token:
            scope["user"] = await get_user_from_token(token)
        else:
            scope["user"] = AnonymousUser()

        return await self.app(scope, receive, send)
