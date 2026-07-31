from functools import wraps

from .messages import Messages

def require_attachment():
    def decorator(func):
        @wraps(func)
        async def wrapper(self, ctx, *args, **kwargs):
            if not ctx.message.attachments:
                return await ctx.send(embed=Messages.error("No valid attachments!"))
            
            attachment = ctx.message.attachments[0]
            return await func(self, ctx, attachment, *args, **kwargs)
        return wrapper
    return decorator