from raylib import *
from pyray import *
from os.path import join
from math import sin,cos,radians,atan2,degrees
from random import choice
import os


class Explosion:
    def __init__(self,texture_strip,position,anim_speed):
        self.texture_strip = texture_strip
        self.position = position
        self.anim_speed = anim_speed
        self.max_frames = 10
        self.frame_width = self.texture_strip.width / self.max_frames
        self.frame_height = self.frame_width
        self.frame_rec = Rectangle(0,0,self.frame_width,self.frame_height)
        self.current_frame = 0
        self.active = True


    def update(self,delta_time):
        self.current_frame += self.anim_speed * delta_time
        if self.current_frame > self.max_frames:
            self.active = False
            self.current_frame = 0

        self.frame_rec.x = int(self.current_frame) * self.frame_width

    def draw(self):
        draw_texture_rec(self.texture_strip,self.frame_rec,self.position,WHITE)

class Enemy:
    def __init__(self,texture,position,speed,player_pos):
        self.texture = texture
        self.width = texture.width
        self.height = texture.height
        self.position = Vector2(int(position.x),int(position.y))
        self.speed = speed
        self.dist_to_player = Vector2(player_pos.x - self.position.x,player_pos.y - self.position.y)
        self.angle_deg = degrees(atan2(self.dist_to_player.y,self.dist_to_player.x))
        self.rot_origin = Vector2(self.width/2,self.height/2)
        self.direction = Vector2(cos(radians(self.angle_deg)),sin(radians(self.angle_deg)))
        self.source_rec = Rectangle(0,0,self.texture.width,self.texture.height)
        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)
        self.active = True

    def get_collision_rec(self):
        col_rec = Rectangle(self.position.x - self.texture.width/2,self.position.y - self.texture.height/2,self.texture.width,self.texture.height)
        return col_rec

    def update(self,delta_time,player_position):
        self.dist_to_player = Vector2(player_position.x - self.position.x,player_position.y - self.position.y)
        self.angle_deg = degrees(atan2(self.dist_to_player.y,self.dist_to_player.x))
        self.direction = Vector2(cos(radians(self.angle_deg)),sin(radians(self.angle_deg)))
        self.position.x += self.direction.x * self.speed * delta_time
        self.position.y += self.direction.y * self.speed * delta_time
        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)
        self.rot_origin = Vector2(self.width/2,self.height/2)
        
        
        # self.dist_to_player = Vector2(self.position.x - player_position.x, self.position.y - player_position.y)


    def draw(self):
        draw_texture_pro(self.texture,self.source_rec,self.target_rec,self.rot_origin,self.angle_deg,WHITE)


class Bullet:
    def __init__(self,texture,position,speed,angle_deg,active):
        self.texture = texture
        self.width = texture.width
        self.height = texture.height
        self.position = position
        self.speed = speed
        self.angle_deg = angle_deg
        self.active = active
        self.direction = Vector2(cos(radians(self.angle_deg)),sin(radians(self.angle_deg)))
        self.source_rec = Rectangle(0,0,self.texture.width,self.texture.height)
        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)
        self.rot_origin = Vector2(self.width/2,self.height/2)

    def get_collision_rec(self):
        col_rec = Rectangle(self.position.x-5 + self.direction.x * 20,self.position.y-5 + self.direction.y * 20,10,10)
        return col_rec


    def update(self,delta_time):
        self.position.x += self.direction.x * self.speed * delta_time
        self.position.y += self.direction.y * self.speed * delta_time
        self.rot_origin = Vector2(self.width/2,self.height/2)
        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)

        if self.position.x > get_screen_width() or self.position.x < 0:
            self.active = False
        if self.position.y > get_screen_height() or self.position.y < 0:
            self.active = False

    def draw(self):
        draw_texture_pro(self.texture,self.source_rec,self.target_rec,self.rot_origin,self.angle_deg,WHITE)
        # draw_rectangle_rec(self.get_collision_rec(),PURPLE)

class Player:
    def __init__(self,texture,position,speed):
        self.texture = texture
        self.width = texture.width
        self.height = texture.height
        self.position = position
        self.direction = Vector2() 
        self.speed = speed
        self.angle_deg = 0
        self.rot_dir = 0
        self.rotation_speed = 180
        self.rot_origin = Vector2(self.width/2,self.height/2)
        self.source_rec = Rectangle(0,0,self.texture.width,self.texture.height)
        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)
        
    def get_collision_rec(self):
        col_rec = Rectangle(self.position.x-self.texture.width/2,self.position.y-self.texture.height/2,self.texture.width,self.texture.height)
        return col_rec


    def update(self,delta_time):
        self.angle_deg += self.rot_dir * self.rotation_speed * delta_time
        if(abs(self.angle_deg) >= 360.0):
            self.angle_deg = 0.0

        self.target_rec = Rectangle(self.position.x,self.position.y,self.width,self.height)
        self.rot_origin = Vector2(self.width/2,self.height/2)
        self.direction = Vector2(cos(radians(self.angle_deg)),sin(radians(self.angle_deg)))

    def draw(self):
        draw_texture_pro(self.texture,self.source_rec,self.target_rec,self.rot_origin,self.angle_deg,WHITE)
        # draw_rectangle_rec(self.get_collision_rec(),PURPLE)

class Game:
    def __init__(self):
        self.screen_width = 800
        self.screen_height = 450
        self.app_title = "Tank Game"
        init_window(self.screen_width,self.screen_height,self.app_title)
        init_audio_device()
        self.bgm = load_music_stream(join("assets","1918.mp3"))
        play_music_stream(self.bgm)
        self.game_state = 0
        self.fps_cap = 60
        set_target_fps(self.fps_cap)
        original_bg_texture = load_texture(join("assets","tileGrass_transitionW.png"))
        bg_image = load_image_from_texture(original_bg_texture)
        image_resize_nn(bg_image,self.screen_width,self.screen_height)
        self.bg_resized_tex = load_texture_from_image(bg_image)
        unload_texture(original_bg_texture)
        unload_image(bg_image)
        self.player_tank_tex = load_texture(join("assets","tank_green.png"))
        self.player_tank = Player(self.player_tank_tex,Vector2(self.screen_width/2,self.screen_height/2),300)
        self.player_score = 0
        self.highscore = 0
        self.load_highscore_from_file()
        self.font = load_font_ex(join("assets","monogram.ttf"),64,ffi.NULL,0)

        self.explosion_texture_strip = load_texture(join("assets","explodeA.png"))
        explosion_frame_num = 10
        self.explo_frame_width = self.explosion_texture_strip.width / explosion_frame_num
        self.explo_frame_height = self.explo_frame_width
        self.explosion_anim_list = []

        self.bullet_texture = load_texture(join("assets","laserRed01.png"))
        self.player_bullet_list = []
        self.player_last_time_fired = 0
        self.player_fire_interval = 0.25

        self.laser_bullet_sound = load_sound(join("assets","laser1.ogg"))
        self.explosion_sound_list = []
        for file_num in range(2):
            self.explosion_sound_list.append(load_sound(join("assets",f"explosion{file_num+1}.wav")))
        
        self.game_over_sound_list = []
        for file_num in range(2):
            self.game_over_sound_list.append(load_sound(join("assets",f"gameover{file_num+1}.wav")))


        self.enemy_tank_colors = ["blue","dark","red","sand"]
        self.enemy_tank_texture_list = []
        for e_tank_col in self.enemy_tank_colors:
            self.enemy_tank_texture_list.append(load_texture(join("assets",f"tank_{e_tank_col}.png")))

        self.enemy_tank_list = []
        
        self.enemy_spawn_point_list = [
            Vector2(0.0,get_screen_height()*0.25),
            Vector2(get_screen_width() * 0.25,0.0),
            Vector2(get_screen_width() * 0.75,0.0),
            Vector2(get_screen_width(),get_screen_height()*0.25),
            Vector2(get_screen_width(),get_screen_height()*0.75),
            Vector2(get_screen_width()*0.75,get_screen_height()),
            Vector2(get_screen_width()*0.25,get_screen_height()),
            Vector2(0.0,get_screen_height()*0.75)
        ]

        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 5.5

    def load_highscore_from_file(self):
        if os.path.exists(join("assets","highscore.txt")):
            with open(join("assets","highscore.txt"),"r") as file_handle:
                self.highscore = int(file_handle.read())
        else:
            self.highscore = 0


    def save_highscore_to_file(self):
        with open(join("assets","highscore.txt"),"w") as file_handle:
            file_handle.write(str(self.highscore))

    def check_for_highscore(self):
        if self.player_score > self.highscore:
            self.highscore = self.player_score
            self.save_highscore_to_file()


    def update_explosion_anim(self,delta_time):
        for explosion in self.explosion_anim_list:
            explosion.update(delta_time)

    def draw_explosion_anim(self):
        for explosion in self.explosion_anim_list:
            explosion.draw()


    def show_player_score(self):
        draw_text_ex(self.font,f"Score: {self.player_score}",Vector2(10,10,),40,0,PURPLE)

    def show_player_highscore(self):
        draw_text_ex(self.font,f"Hi-Score: {self.highscore}",Vector2(get_screen_width()/2,10),40,0,PURPLE)
    

    def reset_player_position(self):
        self.player_tank.position = Vector2(get_screen_width()/2,get_screen_height()/2)
        self.player_tank.angle_deg = 0
        self.player_score = 0

    def reset_enemy_tanks(self):
        self.enemy_tank_list.clear()
        self.enemy_spawn_timer = 0

    def game_start_screen(self):
        begin_drawing()
        clear_background(BLACK)

        start_game_str = "START TANK BUSTER GAME"
        start_game_str_size = measure_text_ex(self.font,start_game_str,64,0)
        draw_text_ex(self.font,start_game_str,Vector2(get_screen_width()/2.0 - start_game_str_size.x/2.0,
                                                      get_screen_height()/2 - start_game_str_size.y/2),64,0,PURPLE)
        
        if is_key_pressed(KEY_ENTER):
            self.game_state = 1

        end_drawing()

    def game_end_screen(self):
        begin_drawing()
        clear_background(BLACK)
        game_over_str = "GAME OVER"
        game_over_str_size = measure_text_ex(self.font,game_over_str,64,0)

        high_score_str = f"Highscore: {self.highscore}"
        high_score_str_size = measure_text_ex(self.font,high_score_str,64,0)
        draw_text_ex(self.font,high_score_str,Vector2(get_screen_width()/2 - high_score_str_size.x/2,get_screen_height() * 0.25),64,0,PURPLE)
        draw_text_ex(self.font,game_over_str,Vector2(get_screen_width()/2 - game_over_str_size.x/2,get_screen_height()/2 - game_over_str_size.y/2),64,0,PURPLE)

        if is_key_pressed(KEY_ENTER):
            self.reset_player_position()
            self.reset_enemy_tanks()
            self.game_state = 1
        end_drawing()

    def spawn_enemy_tanks(self):
        if(get_time() >= self.enemy_spawn_timer + self.enemy_spawn_interval):
            # rand_coord = choice(self.enemy_spawn_point_list)
            # print(rand_coord.x,rand_coord.y)
            rand_color_tex = choice(self.enemy_tank_texture_list)
            # self.enemy_tank_list.append(Enemy(rand_color_tex,rand_coord,50))
            # self.enemy_tank_list.append(Enemy(rand_color_tex,self.enemy_spawn_point_list[get_random_value(0,7)],50,self.player_tank.position))
            enemy_tank = Enemy(rand_color_tex,self.enemy_spawn_point_list[get_random_value(0,7)],50,self.player_tank.position)
            self.enemy_tank_list.append(enemy_tank)
            # print(enemy_tank.position.x,enemy_tank.position.y)
            self.enemy_spawn_timer = get_time()

    def update_enemy_tanks(self,delta_time):
        for e_tank in self.enemy_tank_list:
            if e_tank.active:
                e_tank.update(delta_time,self.player_tank.position)


    def draw_enemy_tanks(self):
        for e_tank in self.enemy_tank_list:
            e_tank.draw()

    def delete_inactive_enemy_tanks(self):
        self.enemy_tank_list = [enemy_tank for enemy_tank in self.enemy_tank_list if enemy_tank.active]
        

    def take_player_input(self,delta_time):
        self.player_tank.rot_dir = int(is_key_down(KEY_D)) - int(is_key_down(KEY_A))

        if is_key_down(KEY_W):
            self.player_tank.position.x += self.player_tank.direction.x * self.player_tank.speed * delta_time
            self.player_tank.position.y += self.player_tank.direction.y * self.player_tank.speed * delta_time
        elif is_key_down(KEY_S):
            self.player_tank.position.x -= self.player_tank.direction.x * self.player_tank.speed * delta_time
            self.player_tank.position.y -= self.player_tank.direction.y * self.player_tank.speed * delta_time

        if is_key_down(KEY_SPACE):
            self.fire_player_bullet()

    def fire_player_bullet(self):
        current_time = get_time()
        if current_time >= self.player_last_time_fired + self.player_fire_interval:
            play_sound(self.laser_bullet_sound)
            self.player_bullet_list.append(Bullet(self.bullet_texture,Vector2(self.player_tank.position.x + cos(radians(self.player_tank.angle_deg))*50,
                                                                              self.player_tank.position.y + sin(radians(self.player_tank.angle_deg))*50),
                                                                              600,self.player_tank.angle_deg,True))
            self.player_last_time_fired = get_time()
        


    def update_player_bullets(self,delta_time):
        for bullet in self.player_bullet_list:
            bullet.update(delta_time)


    def draw_player_bullets(self):
        for bullet in self.player_bullet_list:
            bullet.draw()


    def delete_inactive_bullets(self):
        self.player_bullet_list = [bullet for bullet in self.player_bullet_list if bullet.active]

    def delete_inactive_explosions(self):
        self.explosion_anim_list = [explosion for explosion in self.explosion_anim_list if explosion.active]


    def player_enemy_collision(self):
        for enemy_tank in self.enemy_tank_list:
            if check_collision_recs(enemy_tank.get_collision_rec(),self.player_tank.get_collision_rec()):
                play_sound(choice(self.game_over_sound_list))
                wait_time(2)
                self.game_state = 2


    def enemy_player_bullet_collision(self):
        for player_bullet in self.player_bullet_list:
            for enemy_tank in self.enemy_tank_list:
                if check_collision_recs(player_bullet.get_collision_rec(),enemy_tank.get_collision_rec()):
                    # self.explosion_anim_list.append(Explosion(self.explosion_texture_strip,enemy_tank.position,20))
                    self.explosion_anim_list.append(Explosion(self.explosion_texture_strip,
                                                              Vector2(enemy_tank.target_rec.x - self.explo_frame_width/2,
                                                                      enemy_tank.target_rec.y - self.explo_frame_height/2),20))
                    play_sound(choice(self.explosion_sound_list))
                    self.player_score += 1
                    player_bullet.active = False
                    enemy_tank.active = False

    def draw_bg(self):
        draw_texture(self.bg_resized_tex,0,0,WHITE)

    def update(self):
        delta_time = get_frame_time()
        update_music_stream(self.bgm)
        self.spawn_enemy_tanks()
        self.take_player_input(delta_time)
        self.player_tank.update(delta_time)
        self.update_enemy_tanks(delta_time)
        self.update_player_bullets(delta_time)
        self.delete_inactive_bullets()
        self.enemy_player_bullet_collision()
        self.delete_inactive_enemy_tanks()
        self.player_enemy_collision()
        self.update_explosion_anim(delta_time)
        self.delete_inactive_explosions()
        self.check_for_highscore()

        
        
        

    def draw(self):
        begin_drawing()
        clear_background(BLACK)
        self.draw_bg()
        self.show_player_score()
        self.show_player_highscore()
        self.draw_player_bullets()            
        self.player_tank.draw()

        self.draw_enemy_tanks()
        self.draw_explosion_anim()

        end_drawing()
        


    def run(self):
        while not window_should_close():
            match(self.game_state):
                case 0:
                   self.game_start_screen()
                case 1:
                    self.update()
                    self.draw()
                case 2:
                    self.game_end_screen()

        self.unload() 
        close_audio_device()   
        close_window()
        

    def unload(self):
        unload_texture(self.bg_resized_tex)
        unload_texture(self.player_tank.texture)
        for bullet in self.player_bullet_list:
            unload_texture(bullet.texture)
        unload_texture(self.bullet_texture)
        unload_sound(self.laser_bullet_sound)
        for texture in self.enemy_tank_texture_list:
            unload_texture(texture)
        for enemy in self.enemy_tank_list:
            unload_texture(enemy.texture)
        for sound in self.explosion_sound_list:
            unload_sound(sound)
        for sound in self.game_over_sound_list:
            unload_sound(sound)
        unload_music_stream(self.bgm)
        unload_texture(self.explosion_texture_strip)
        for explo in self.explosion_anim_list:
            unload_texture(explo.texture_strip)



if __name__ == "__main__":
    game = Game()
    game.run()