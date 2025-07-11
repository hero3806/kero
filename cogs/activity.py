import datetime
import discord
from discord.ext import commands

class PaginationView(discord.ui.View):
    def __init__(self, activities, user: discord.Member, author_id: int):
        super().__init__(timeout=None)
        self.page = 0
        self.activities = activities
        self.user = user
        self.author_id = author_id
        
    def get_activity_type(self, activity):
        activity_type_map = {
            "listening": "Listening to",
            "playing": "Playing",
            "competing": "Competing in",
            "streaming": "Streaming",
            "watching": "Watching",
            "unknown": "Doing something unknown"
        }
            
        return activity_type_map.get(activity.type.name, "Doing Something")
        
    async def render_page(self, page: int) -> discord.Embed:
        activity = self.activities[page]
        activity_type = self.get_activity_type(activity)

        if activity_type == "Listening to":
            description = f"{activity_type} `{getattr(activity, 'title', 'Unknown')}`\nby `{', '.join(artist for artist in activity.artists)}`\nFrom: `{activity.album.title() if activity.album.title() else "Unknown"}`"
        else:
            description = f"{activity_type} {activity.name or 'N/A'}"

        embed = discord.Embed(
            title=f"{self.user.display_name}'s Activity",
            description=description,
            color=discord.Colour.from_rgb(224, 200, 255)
        )

        if hasattr(activity, "details") and activity.details:
            embed.add_field(name="Details", value=f"`{activity.details}`", inline=False)
        if hasattr(activity, "state") and activity.state:
            embed.add_field(name="State", value=f"`{activity.state}`", inline=False)

        if isinstance(activity, discord.Spotify):
            start_time = activity.start
            end_time = activity.end
            now = datetime.datetime.now(datetime.timezone.utc)
            if start_time and end_time:
                total_duration = end_time - start_time
                elapsed_duration = now - start_time
                def format_time(seconds):
                    minutes, seconds = divmod(int(seconds.total_seconds()), 60)
                    return f"{minutes}:{str(seconds).zfill(2)}"
                formatted_time = f"`{format_time(elapsed_duration)} / {format_time(total_duration)}`"
                embed.add_field(name="Progress", value=formatted_time, inline=False)
                if activity.album_cover_url:
                    embed.set_image(url=activity.album_cover_url)
        else:
            # Show elapsed time if activity has a start timestamp
            if hasattr(activity, "start") and activity.start:
                now = datetime.datetime.now(datetime.timezone.utc)
                elapsed_duration = now - activity.start

                def format_time(td):
                    minutes, seconds = divmod(int(td.total_seconds()), 60)
                    hours, minutes = divmod(minutes, 60)
                    if hours:
                        return f"{hours}h {minutes}m {seconds}s"
                    return f"{minutes}m {seconds}s"

                embed.add_field(name="Duration", value=f"`{format_time(elapsed_duration)}`", inline=False)

            # Set thumbnail if available
            large_image = getattr(activity, "large_image_url", None)
            small_image = getattr(activity, "small_image_url", None)
            if large_image:
                embed.set_thumbnail(url=large_image)
            elif small_image:
                embed.set_thumbnail(url=small_image)

        icon_url = "https://cdn-icons-png.flaticon.com/512/174/174872.png" if activity_type == "Listening to" else "https://i.ibb.co/j9NdsS1b/discord-logo-discord-icon-transparent-free-png.webp"
        embed.set_author(name=activity_type, icon_url=icon_url)
        embed.timestamp = activity.created_at
        embed.set_footer(text=f"Page {page + 1}/{len(self.activities)}")
        return embed
    
    
    @discord.ui.button(label="<<", style=discord.ButtonStyle.blurple)
    async def first_page(self, inter: discord.Interaction, button:discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page == 0:
            await inter.response.defer()
            return
        
        self.page = 0
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label="<-", style=discord.ButtonStyle.blurple)
    async def back(self, inter: discord.Interaction, button:discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page <= 0:
            await inter.response.defer()
            return
        self.page -= 1
        
        embed = await self.render_page(self.page)
        self.page -= 1
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label="->", style=discord.ButtonStyle.blurple)
    async def next_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page  >= len(self.activities) - 1:
            await inter.response.defer()
            return
        self.page += 1
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label=">>", style=discord.ButtonStyle.blurple)
    async def last_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        
        if self.page == len(self.activities)-1:
            await inter.response.defer()
            return
        
        self.page = len(self.activities)-1
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)

class Activity(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.command(name="activity", aliases=["ac"])
    async def activity(self, ctx:commands.Context, user:discord.Member = None):
        try:
            if not user:
                user = ctx.author

            activity = next((a for a in user.activities if a.type.name != "custom"), None)
            if not activity:
                await ctx.send(f"{user.display_name} is not doing anything right now.")
                return

            
            view = PaginationView(activities=user.activities, user=user, author_id=ctx.author.id)
            embed = await view.render_page(0)
            await ctx.send(embed=embed, view=view)
        except Exception as e:
            print(e)
            
async def setup(bot):
    await bot.add_cog(Activity(bot))