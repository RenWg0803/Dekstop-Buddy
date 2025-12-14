import tkinter as tk
from PIL import Image, ImageTk, ImageSequence, ImageOps
import random
import time
import os
import sys

# Fungsi penting agar gambar tetap ditemukan saat build .exe
def resource_path(relative_path):
    try:
        # PyInstaller menyimpan sementara file di _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class DesktopBuddy:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.config(bg="#123456")  # warna unik untuk transparansi
        self.root.wm_attributes("-transparentcolor", "#123456")

        self.canvas = tk.Canvas(root, width=250, height=160, highlightthickness=0, bg="#123456")
        self.canvas.pack()
        self.exit_button = None
        self.canvas.bind("<Button-3>", self.show_exit_button)


        char_size = (100, 100)
        self.char_size = char_size

        # Load semua gambar dengan path dari resource_path
        self.idle_image_right = ImageTk.PhotoImage(Image.open(resource_path("buddy_idle.png")).resize(char_size, Image.Resampling.LANCZOS))
        self.idle_image_left = ImageTk.PhotoImage(ImageOps.mirror(Image.open(resource_path("buddy_idle.png")).resize(char_size, Image.Resampling.LANCZOS)))

        self.walking_frames_right = self.load_gif("buddy_walking.gif", char_size)
        self.walking_frames_left = self.load_gif("buddy_walking.gif", char_size, flip=True)

        self.jumping_frames_right = self.load_gif("buddy_jumping.gif", char_size)
        self.jumping_frames_left = self.load_gif("buddy_jumping.gif", char_size, flip=True)

        self.sleeping_anim_right = self.load_gif("buddy_sleep.gif", char_size)
        self.sleeping_anim_left = self.load_gif("buddy_sleep.gif", char_size, flip=True)

        self.sleeping_static_right = ImageTk.PhotoImage(Image.open(resource_path("buddy_sleep.png")).resize(char_size, Image.Resampling.LANCZOS))
        self.sleeping_static_left = ImageTk.PhotoImage(ImageOps.mirror(Image.open(resource_path("buddy_sleep.png")).resize(char_size, Image.Resampling.LANCZOS)))

        self.bubble_image = ImageTk.PhotoImage(Image.open(resource_path("bubble.png")).resize((70, 50), Image.Resampling.LANCZOS))

        self.facing = "right"
        self.current_frames = [self.idle_image_right]
        self.frame_index = 0
        self.animation_active = False
        self.is_sleeping = False
        self.has_fallen_asleep = False
        self.is_walking = False
        self.last_click_time = self.get_time_ms()

        self.character = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.idle_image_right)
        self.bubble = None

        self.animate()
        self.schedule_next_move()
        self.schedule_jump_loop()

        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.drag)

    def schedule_jump_loop(self):
        if not self.is_sleeping and not self.is_walking:
            self.try_random_jump()
        self.root.after(5000, self.schedule_jump_loop)

    def load_gif(self, filename, size, flip=False):
        frames = []
        img = Image.open(resource_path(filename))
        for frame in ImageSequence.Iterator(img):
            frame = frame.resize(size, Image.Resampling.LANCZOS)
            if flip:
                frame = ImageOps.mirror(frame)
            frames.append(ImageTk.PhotoImage(frame))
        return frames

    def get_time_ms(self):
        return int(time.time() * 1000)

    def animate(self):
        if self.animation_active:
            self.frame_index = (self.frame_index + 1) % len(self.current_frames)
            self.canvas.itemconfig(self.character, image=self.current_frames[self.frame_index])
        else:
            self.canvas.itemconfig(self.character, image=self.current_frames[0])
        self.root.after(100, self.animate)

    def set_animation(self, frames):
        self.current_frames = frames
        self.frame_index = 0
        self.animation_active = len(frames) > 1

    def set_idle(self):
        self.is_walking = False
        if self.facing == "right":
            self.set_animation([self.idle_image_right])
        else:
            self.set_animation([self.idle_image_left])

    def schedule_next_move(self):
        if self.is_sleeping:
            if not self.has_fallen_asleep:
                self.start_sleep_animation()
            return

        if not self.is_walking:
            self.try_random_jump()

        if not self.is_walking and random.random() < 0.4:
            self.smooth_walk()
        else:
            self.set_idle()

        if self.get_time_ms() - self.last_click_time > 25000:
            self.go_to_sleep()

        self.root.after(6000, self.schedule_next_move)

    def try_random_jump(self):
        if self.is_sleeping:
            return
        if random.random() < 0.2:
            if self.facing == "right":
                self.set_animation(self.jumping_frames_right)
            else:
                self.set_animation(self.jumping_frames_left)
            self.root.after(len(self.current_frames) * 100, self.set_idle)

    def smooth_walk(self):
        self.is_walking = True
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        target_x = random.randint(0, screen_w - 250)
        target_y = random.randint(0, screen_h - 160)

        current_x = self.root.winfo_x()
        if target_x < current_x:
            self.facing = "left"
            self.set_animation(self.walking_frames_left)
        else:
            self.facing = "right"
            self.set_animation(self.walking_frames_right)

        self.step_toward(target_x, target_y)

    def step_toward(self, target_x, target_y, step=5):
        if not self.is_walking:
            return

        current_x = self.root.winfo_x()
        current_y = self.root.winfo_y()

        dx = target_x - current_x
        dy = target_y - current_y
        dist = (dx ** 2 + dy ** 2) ** 0.5

        if dist < step:
            self.root.geometry(f"+{target_x}+{target_y}")
            self.is_walking = False
            self.set_idle()
            return

        move_x = int(current_x + step * dx / dist)
        move_y = int(current_y + step * dy / dist)
        self.root.geometry(f"+{move_x}+{move_y}")

        if self.is_walking:
            self.root.after(40, lambda: self.step_toward(target_x, target_y, step))

    def on_click(self, event):
        self.is_walking = False
        self.last_click_time = self.get_time_ms()
        if self.is_sleeping:
            self.wake_up()
        else:
            self.show_bubble()

    def drag(self, event):
        self.is_walking = False
        x = self.root.winfo_pointerx() - 50
        y = self.root.winfo_pointery() - 50
        self.root.geometry(f"+{x}+{y}")
        self.last_click_time = self.get_time_ms()

    def show_bubble(self):
        if self.bubble:
            self.canvas.delete(self.bubble)
        self.bubble = self.canvas.create_image(90, 30, anchor=tk.W, image=self.bubble_image)
        self.root.after(3000, lambda: self.canvas.delete(self.bubble))

    def go_to_sleep(self):
        self.is_sleeping = True
        self.has_fallen_asleep = False

    def start_sleep_animation(self):
        self.has_fallen_asleep = True
        if self.facing == "right":
            self.set_animation(self.sleeping_anim_right)
        else:
            self.set_animation(self.sleeping_anim_left)
        self.root.after(len(self.current_frames) * 100, self.set_static_sleep)

    def set_static_sleep(self):
        if self.is_sleeping:
            if self.facing == "right":
                self.set_animation([self.sleeping_static_right])
            else:
                self.set_animation([self.sleeping_static_left])

    def wake_up(self):
        self.is_sleeping = False
        self.has_fallen_asleep = False
        self.set_idle()
        self.show_bubble()
        self.schedule_next_move()

    def show_exit_button(self, event):
        # Hapus tombol exit sebelumnya jika ada
        if self.exit_button:
            self.canvas.delete(self.exit_button)
            self.canvas.delete(self.exit_button_text)

        # Posisi tombol di dekat buddy (misalnya pojok kanan atas)
        x, y = 220, 10

        # Gambar lingkaran kecil
        self.exit_button = self.canvas.create_oval(x, y, x + 20, y + 20, fill="red", outline="")
        self.exit_button_text = self.canvas.create_text(x + 10, y + 10, text="X", fill="white", font=("Arial", 10, "bold"))

        # Bind klik ke oval/text
        self.canvas.tag_bind(self.exit_button, "<Button-1>", lambda e: self.exit_app())
        self.canvas.tag_bind(self.exit_button_text, "<Button-1>", lambda e: self.exit_app())

        # Sembunyikan tombol setelah beberapa detik (opsional)
        self.root.after(5000, self.hide_exit_button)

    def hide_exit_button(self):
        if self.exit_button:
            self.canvas.delete(self.exit_button)
            self.canvas.delete(self.exit_button_text)
            self.exit_button = None

    def exit_app(self):
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    root.geometry(f"250x160+{screen_w//2 - 125}+{screen_h//2 - 80}")
    app = DesktopBuddy(root)
    root.mainloop()
