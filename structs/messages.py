import discord


class Messages:
    
    # Helper function that creates a success embed that is customizable.
    def success(title: str, description: str = None):
        return discord.Embed(
            title=f"<:tick:1352674451099095180> Successfully {title}",
            description=description,
            color=discord.Color.green()
        )
        
    # Helper function taht creates an error embed that is customizable.
    def error(title: str, description: str = None):
        return discord.Embed(
            title=f"<:x1:1352897564625862656> An error occured: {title}",
            description=description,
            color=discord.Color.red()
        )