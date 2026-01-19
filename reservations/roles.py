from __future__ import annotations

from functools import wraps
from typing import Callable, Any

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse

OWNER_ADMIN = "OwnerAdmin"
MANAGER = "Manager"
FRONT_DESK = "FrontDesk"


def user_in_any_group(user, groups: set[str]) -> bool:
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    user_groups = set(user.groups.values_list("name", flat=True))
    return bool(user_groups.intersection(groups))


def require_groups(*group_names: str) -> Callable:
    allowed = set(group_names)

    def decorator(view_func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
        @login_required
        @wraps(view_func)
        def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
            if not user_in_any_group(request.user, allowed):
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
