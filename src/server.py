import json
import random
import socket
import time

import config


class Server:
    def __init__(self) -> None:
        try:
            conf = (config.IP, config.PORT)
            self.welcome_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.welcome_sock.bind(conf)
            print("server initialized successfully!")
        except:
            print("server initialization failed!")
        self.clients = []
        self.players_state = [True] * config.NUMBER_OF_PLAYERS

    def add_players(self):
        try:
            print("wait for players ...")
            self.welcome_sock.listen(config.NUMBER_OF_PLAYERS)
            for i in range(config.NUMBER_OF_PLAYERS):
                con, addr = self.welcome_sock.accept()
                self.clients.append((con, addr))
                print(f"player{i} added.")
            self.welcome_sock.close()
            print("all players added successfully!")
        except:
            print("add player error!")
        self.players_initialize()

    @staticmethod
    def random_start_coords(n=config.NUMBER_OF_PLAYERS):
        start_coords = []
        for _ in range(n):
            while True:
                x = random.randint(50, 750)
                y = random.randint(50, 350)
                flag = True
                for px, py in start_coords:
                    if (px - x) ** 2 + (py - y) ** 2 < 5050:
                        flag = False
                if flag: break
            start_coords.append((x, y))
        return start_coords

    def players_initialize(self):
        start_config = dict()
        start_config['players'] = []
        start_coords = self.random_start_coords()
        for i in range(config.NUMBER_OF_PLAYERS):
            player_conf = {'pid': i, 'x': start_coords[i][0], 'y': start_coords[i][1], 'color': config.PLAYER_COLORS[i]}
            start_config['players'].append(player_conf)
        for i, (con, _) in enumerate(self.clients):
            start_config['my_pid'] = i
            try:
                con.sendall(str(json.dumps(start_config)).encode())
            except:
                print("send data error!")

    def run_game_loop(self):
        while sum(self.players_state) > 1:
            send_data = dict()
            for i, (con, _) in enumerate(self.clients):
                if self.players_state[i]:
                    try:
                        txt = con.recv(config.PACKET_SIZE).decode()
                        data = json.loads(txt)
                    except:
                        print("receive data error!")
                        data = {}
                    if not data:
                        self.players_state[i] = False
                        send_data[f"player{i}_dead"] = True
                        continue
                    self.players_state[i] &= data["alive"]
                    send_data[f"player{i}_keys"] = data["keys"]
                    send_data[f"player{i}_dead"] = False
                else:
                    send_data[f"player{i}_dead"] = True
            for (con, _) in self.clients:
                try:
                    con.sendall(str(json.dumps(send_data)).encode())
                except:
                    print("send data error!")
        self.send_game_result()

    def send_game_result(self):
        try:
            winner_pid = self.players_state.index(True)
        except ValueError:
            winner_pid = -1

        if winner_pid == -1:
            print("Draw!")
        else:
            print(f"player{winner_pid} wins!")

        for con, _ in self.clients:
            cnt = 0
            while True:
                try:
                    if cnt >= 100: break
                    time.sleep(0.1)
                    cnt += 1
                    con.sendall(str(json.dumps({"winner": winner_pid})).encode())
                    con.close()
                    break
                except:
                    # print("send data error!")
                    pass


if __name__ == "__main__":
    server = Server()
    server.add_players()
    server.run_game_loop()
