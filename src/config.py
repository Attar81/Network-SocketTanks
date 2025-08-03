# server config
from typing import List, Any

IP = '127.0.0.1'
PORT = 5000
PACKET_SIZE = 8192
NUMBER_OF_PLAYERS = 3
PLAYER_COLORS = ['blue', 'red', 'gold', "white"]


# class Player_conf:
#     color: str
#     y: int
#     x: int
#     pid: int
#
# class Start_conf:
#     players: list[Player_conf]
#     my_pid: int
#
# class client_data:
#     keys: dict[str:bool]
#     alive: bool
#
# class server_data:
#     winer: int
#     player{i}_dead: bool
#     player{i}_keys: str