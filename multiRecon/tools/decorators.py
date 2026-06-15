from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar


F = TypeVar("F", bound=Callable[..., Any])


try:
    from agno.tools import tool as agno_tool
except Exception:
    agno_tool = None


def tool(*, name: str, description: str) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        # Store original function for direct calling
        original_func = func
        
        # Try to apply agno decorator if available
        if agno_tool is not None:
            try:
                agno_decorated = agno_tool(name=name, description=description)(func)
                # Copy agno metadata to original function
                if hasattr(agno_decorated, '__dict__'):
                    for attr, value in agno_decorated.__dict__.items():
                        setattr(original_func, attr, value)
            except Exception:
                pass
        
        # Always set our attributes for fallback/compatibility
        setattr(original_func, "__tool_name__", name)
        setattr(original_func, "__tool_description__", description)
        
        return original_func

    return decorator
