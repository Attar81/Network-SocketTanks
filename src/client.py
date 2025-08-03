import json
import math
import socket
import pygame as pg

import config


class Tank(pg.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.image = pg.Surface((50, 50))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.dx = 0
        self.dy = 0
        self.alive = True

    def apply_movement(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if self.rect.x < 20: self.rect.x = 20
        if self.rect.y < 20: self.rect.y = 20
        if self.rect.x > 730: self.rect.x = 730
        if self.rect.y > 330: self.rect.y = 330

    def shot(self, pos, bullet_group):
        if self.alive:
            bullet_group.add(Bullet(self, pos))

    def key_down_d(self):
        self.dx += 4

    def key_up_d(self):
        self.dx -= 4

    def key_down_a(self):
        self.dx -= 4

    def key_up_a(self):
        self.dx += 4

    def key_down_w(self):
        self.dy -= 4

    def key_up_w(self):
        self.dy += 4

    def key_down_s(self):
        self.dy += 4

    def key_up_s(self):
        self.dy -= 4

    def update(self):
        self.apply_movement()

    def kill(self):
        self.alive = False
        return super().kill()


class Bullet(pg.sprite.Sprite):
    def __init__(self, tank, mouse_pos):
        super().__init__()
        self.image = pg.Surface((2, 2))
        self.image.fill('black')
        dx_b = mouse_pos[0] - tank.rect.x
        dy_b = mouse_pos[1] - tank.rect.y
        L = math.sqrt(dx_b ** 2 + dy_b ** 2)
        self.dx = dx_b / L * 6
        self.dy = dy_b / L * 6
        self.rect = self.image.get_rect(
            center=(tank.rect.center[0] + 36 * dx_b / L, tank.rect.center[1] + 36 * dy_b / L)
        )

    def apply_movement(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if self.rect.x < 20: self.kill()
        if self.rect.y < 20: self.kill()
        if self.rect.x > 780: self.kill()
        if self.rect.y > 380: self.kill()

    def update(self):
        self.apply_movement()


class Map:
    def __init__(self, screen):
        self.screen = screen
        # TODO
        bg_surface = pg.Surface((800, 400))
        bg_surface.fill('green')
        wall1_surface = pg.Surface((800, 20))
        wall2_surface = pg.Surface((20, 400))
        wall3_surface = pg.Surface((800, 20))
        wall4_surface = pg.Surface((20, 400))
        wall1_surface.fill('brown')
        wall2_surface.fill('brown')
        wall3_surface.fill('brown')
        wall4_surface.fill('brown')
        self.surfaces = [(bg_surface, (0, 0)),
                         (wall1_surface, (0, 0)),
                         (wall2_surface, (0, 0)),
                         (wall3_surface, (0, 380)),
                         (wall4_surface, (780, 0)),
                         ]

    def update(self):
        for sur, (x, y) in self.surfaces:
            self.screen.blit(sur, (x, y))


class Client:
    def __init__(self):
        try:
            print("trying to connect to server ...")
            conf = (config.IP, config.PORT)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect(conf)
            print("connected to server successfully! please wait for other players ...")
        except:
            print("connecting to server failed!")

    def get_massage(self):
        try:
            return json.loads(self.sock.recv(config.PACKET_SIZE).decode())
        except:
            print("can not get respond from server!")
            return {}

    def send_massage(self, send_data):
        try:
            self.sock.send(str(json.dumps(send_data)).encode())
        except:
            print("can not send data to server!")


class Game:
    def __init__(self):
        self.client = Client()
        start_config = self.client.get_massage()
        print("game is runing!")
        self.screen = pg.display.set_mode((800, 400))
        pg.display.set_caption('TankNet')
        self.clock = pg.time.Clock()
        self.map = Map(self.screen)
        self.tank_group = pg.sprite.Group()
        self.bullet_group = pg.sprite.Group()
        self.tanks = []
        self.tank_number = 0
        self.my_pid = start_config['my_pid']
        pg.display.set_caption(f'TankNet: player{self.my_pid} - {start_config["players"][self.my_pid]["color"]}')
        for player in start_config['players']:
            tank = Tank(player['x'], player['y'], player['color'])
            self.tank_number += 1
            self.tank_group.add(tank)
            self.tanks.append(tank)

    def game_loop(self):
        while True:
            self.send_data()

            self.collision_logic()
            recv_data = self.client.get_massage()

            if 'winner' in recv_data.keys():
                self.print_game_result(recv_data)
            else:
                self.get_new_moves(recv_data)

            self.map.update()
            self.tank_group.draw(self.screen)
            self.tank_group.update()
            self.bullet_group.draw(self.screen)
            self.bullet_group.update()
            pg.display.update()
            self.clock.tick(60)

    def send_data(self):
        send_data = dict()
        keys = {
            'shot': False,
            'key_down_d': False,
            'key_up_d': False,
            'key_down_a': False,
            'key_up_a': False,
            'key_down_w': False,
            'key_up_w': False,
            'key_down_s': False,
            'key_up_s': False,
        }
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                quit()
            if event.type == pg.MOUSEBUTTONDOWN:
                keys["shot"] = True
                keys["shot_pos"] = event.pos
            if event.type == pg.KEYDOWN and event.key == pg.K_d:
                keys['key_down_d'] = True
            if event.type == pg.KEYUP and event.key == pg.K_d:
                keys['key_up_d'] = True
            if event.type == pg.KEYDOWN and event.key == pg.K_a:
                keys['key_down_a'] = True
            if event.type == pg.KEYUP and event.key == pg.K_a:
                keys['key_up_a'] = True
            if event.type == pg.KEYDOWN and event.key == pg.K_w:
                keys['key_down_w'] = True
            if event.type == pg.KEYUP and event.key == pg.K_w:
                keys['key_up_w'] = True
            if event.type == pg.KEYDOWN and event.key == pg.K_s:
                keys['key_down_s'] = True
            if event.type == pg.KEYUP and event.key == pg.K_s:
                keys['key_up_s'] = True
        send_data["keys"] = keys
        send_data["alive"] = self.tanks[self.my_pid].alive
        self.client.send_massage(send_data)

    def get_new_moves(self, recv_data):
        for i in range(self.tank_number):
            if f'player{i}_dead' not in recv_data or recv_data[f'player{i}_dead']:
                self.tanks[i].kill()
            else:
                keys = recv_data[f"player{i}_keys"]
                # print(keys)
                if keys['shot']:
                    self.tanks[i].shot(keys['shot_pos'], self.bullet_group)
                if keys['key_down_d']:
                    self.tanks[i].key_down_d()
                if keys['key_up_d']:
                    self.tanks[i].key_up_d()
                if keys['key_down_a']:
                    self.tanks[i].key_down_a()
                if keys['key_up_a']:
                    self.tanks[i].key_up_a()
                if keys['key_down_w']:
                    self.tanks[i].key_down_w()
                if keys['key_up_w']:
                    self.tanks[i].key_up_w()
                if keys['key_down_s']:
                    self.tanks[i].key_down_s()
                if keys['key_up_s']:
                    self.tanks[i].key_up_s()

    def collision_logic(self):
        stick = pg.sprite.groupcollide(self.tank_group, self.bullet_group, False, False, pg.sprite.collide_rect)
        for tank, bullet in stick.items():
            tank.kill()
            bullet[0].kill()

        stick = pg.sprite.groupcollide(self.tank_group, self.tank_group, False, False, pg.sprite.collide_rect)
        for tank1, tank2 in stick.items():
            for tanki in tank2:
                if tank1 != tanki:
                    tank1.kill()
                    tanki.kill()

    def print_game_result(self, recv_data):
        if recv_data['winner'] == -1:
            print("Draw!")
        else:
            print(f"player{recv_data['winner']} wins!")
        pg.quit()
        quit()


if __name__ == "__main__":
    game = Game()
    game.game_loop()
