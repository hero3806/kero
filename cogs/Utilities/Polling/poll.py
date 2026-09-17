import threading
import discord

from EventHorizon import Event

class Poll:
    def __init__(self, question: str, options: list, expiry: int):
        self._options = options
        self._voted: dict[str, set[int]] = {
            option: set()
            for option in options
        }
        self.question = question
        self.on_expire = Event("OnExpire")
        self.expiry = expiry
        
        threading.Timer(
            float(self.expiry), 
            lambda: self.on_expire.Fire(self)
        ).start()
        
    @property
    def options(self) -> dict[str]:
        return self._voted.copy()
    
    def _validate(self, option_name: str):
        if option_name not in self._voted:
            raise KeyError("[UTILITIES.MAIN.POLL] Invalid option!")
        
    def clear_votes(self, user: discord.User):
        for option in self.options:
            if user in self._voted[option]:
                self._voted[option].remove(user)
    
    def increment_vote(self, user: discord.User, option_name: str):
        self._validate(option_name)
        self.clear_votes(user)
        
        if user in self._voted[option_name]:
            return False

        self._voted[option_name].add(user.id)
        return True
        
    def decrement_vote(self, user: discord.User, option_name: str):
        self._validate(option_name)
        
        if user not in self._voted[option_name]:
            return False

        self._voted[option_name].remove(user.id)
        return True
                
    def get_amount_of_votes(self, option_name: str):
        self._validate(option_name)

        return len(self._voted[option_name])
    
    def get_total_amount_of_votes(self) -> int:
        return sum(len(votes) for votes in self._voted.values())
    
    def get_winning_votes(self) -> int:
        return max(
            (self.get_amount_of_votes(option) for option in self.options),
            default=0
        )
        
    def get_winners(self) -> list[str]:
        winning_votes = self.get_winning_votes()

        if winning_votes == 0:
            return []

        return [
            option
            for option in self.options
            if self.get_amount_of_votes(option) == winning_votes
        ]