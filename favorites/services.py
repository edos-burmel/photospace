import uuid

VISITOR_COOKIE_NAME = "ps_visitor_token"
VISITOR_COOKIE_MAX_AGE = 60 * 60 * 24 * 365


def get_visitor_token(request):
    raw_token = request.COOKIES.get(VISITOR_COOKIE_NAME)

    if not raw_token:
        return None

    try:
        uid = uuid.UUID(raw_token)
        return uid

    except (ValueError, TypeError):
        return None
