class Queue:
    queue: list[int] = []
    connections = {}

    @classmethod
    def add(cls, value: int):
        cls.queue.append(value)

    @classmethod
    def remove(cls, searching: int):
        if searching in cls.queue:
            cls.queue.remove(searching)
            
            
            
    @classmethod
    def new_connection(cls, ch1_id:int, ch2_id:int):
        cls.connections[ch1_id] = ch2_id
        cls.connections[ch2_id] = ch1_id
        
    @classmethod
    def get_connection(cls, channel_id : int):
        return cls.connections.get(channel_id, None)
    
    @classmethod
    def remove_connection(cls, channel_id : int):
        connected_channel_id = cls.get_connection(channel_id)
            
        cls.connections.pop(channel_id)
        if connected_channel_id:
            cls.connections.pop(connected_channel_id)