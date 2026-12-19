"""Змейка • Python 3 + Tkinter. Запуск: python TechdromSnake.py"""
import random
import tkinter as tk
from pathlib import Path

BLUE, SKY, YELLOW = "#0022ac", "#009fd6", "#ffdf51"
GREEN, RED, INK = "#91e465", "#e53328", "#1a1a2e"
BG, WHITE = "#f0f5ff", "#ffffff"
N, STEP = 20, 26
KEYS = {key: direction for direction, group in [
    ((0,-1), ("up","w","ц")), ((0,1), ("down","s","ы")),
    ((-1,0), ("left","a","ф")), ((1,0), ("right","d","в"))
] for key in group}


class Game:
    def __init__(self):
        self.body = [(x,8) for x in range(11,5,-1)] + [(6,y) for y in range(9,13)] + [(5,12),(4,12)]
        self.food = (15,8)
        self.direction = (1,0)
        self.queue = []
        self.score = 0
        self.state = "ready"

    def turn(self, direction):
        dx, dy = self.queue[-1] if self.queue else self.direction
        if len(self.queue) < 2 and dx*direction[0] + dy*direction[1] == 0:
            self.queue.append(direction)

    def advance(self):
        if self.state != "play":
            return
        if self.queue:
            self.direction = self.queue.pop(0)
        x,y = self.body[0]
        dx,dy = self.direction
        head = x+dx, y+dy
        eat = head == self.food
        if min(head) < 0 or max(head) >= N or head in (self.body if eat else self.body[:-1]):
            self.state = "lost"
            return
        self.body.insert(0, head)
        if not eat:
            self.body.pop()
            return
        self.score += 1
        used = set(self.body)
        free = [(x,y) for x in range(N) for y in range(N) if (x,y) not in used]
        self.food = random.choice(free) if free else None
        if not free:
            self.state = "won"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Технодром  •  Змейка")
        root.resizable(False, False)
        self.scale = min(1, (root.winfo_screenheight()-100)/660, (root.winfo_screenwidth()-30)/900)
        self.c = tk.Canvas(root,width=int(900*self.scale),height=int(660*self.scale),
                           bg=BG,highlightthickness=0)
        self.c.pack()
        self.face = "Segoe UI" if root.tk.call("tk","windowingsystem") == "win32" else "DejaVu Sans"
        self.path = Path.home()/".techdrom_snake_record"
        try:
            self.best = int(self.path.read_text(encoding="utf8"))
        except (OSError,ValueError):
            self.best = 0
        self.game = Game()
        self.timer = None
        self.layer = "base"
        self.static()
        self.layer = "live"
        self.draw()
        root.bind("<KeyPress>",self.key)
        root.bind("<FocusOut>",self.blur)
        self.c.bind("<Button-1>",self.click)
        self.c.bind("<Motion>",lambda e: self.c.configure(cursor="hand2" if self.hit(e) else ""))

    def coords(self,*nums):
        return [v*self.scale for v in nums]

    def box(self,x,y,w,h,r,color):
        points = (x+r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+h-r,x+w,y+h,
                  x+w-r,y+h,x+r,y+h,x,y+h,x,y+h-r,x,y+r,x,y)
        self.c.create_polygon(*self.coords(*points),smooth=True,splinesteps=20,
                              fill=color,outline="",tags=self.layer)

    def dot(self,x,y,r,color):
        self.c.create_oval(*self.coords(x-r,y-r,x+r,y+r),fill=color,outline="",tags=self.layer)

    def label(self,x,y,value,size,color=INK,anchor="w",weight="bold"):
        self.c.create_text(*self.coords(x,y),text=value,anchor=anchor,fill=color,
                           font=(self.face,-round(size*self.scale),weight),tags=self.layer)

    def static(self):
        self.box(0,0,900,76,0,WHITE)
        for i,col in enumerate((RED,SKY,YELLOW,GREEN)):
            self.box(28+i%2*20,19+i//2*20,18,18,5,col)
        self.label(76,38,"Технодром",26)
        self.box(743,19,129,38,19,BG)
        self.label(807,38,"Игродром",16,BLUE,"center")
        self.box(24,104,544,544,26,"#dbe5fc")
        self.box(24,98,544,544,26,BLUE)
        for i in range(N):
            for j in range(N):
                self.dot(*self.center((i,j)),1.6,"#3455ca")
        self.box(590,98,286,544,24,WHITE)
        self.label(614,149,"Змейка",44,SKY)
        for x,y,r,col in [(837,135,9,YELLOW),(821,154,6,GREEN),(848,159,4,RED)]:
            self.dot(x,y,r,col)
        for i,title in enumerate(("Счёт","Рекорд")):
            x = 611+i*128
            self.box(x,198,116,100,16,BG)
            self.label(x+58,222,title,15,"#526489","center")
        self.box(614,451,238,2,1,BG)
        self.label(614,487,"Управление",19)
        for i,(key,action) in enumerate([("WASD / ↑↓←→","Ход"),("Пробел","Пауза"),("R","Заново")]):
            y = 528+i*39
            self.label(614,y,key,15,BLUE)
            self.label(852,y,action,15,INK,"e","normal")

    @staticmethod
    def center(pos):
        return 49+STEP*pos[0],123+STEP*pos[1]

    def draw(self):
        self.c.delete("live")
        g = self.game
        if g.food:
            x,y = self.center(g.food)
            self.dot(x,y,16,"#173fcb")
            self.dot(x-3,y+1,9,RED)
            self.dot(x+3,y+1,9,RED)
            self.box(x,y-13,9,5,3,GREEN)
            self.dot(x-5,y-2,2,WHITE)
        for index,pos in reversed(list(enumerate(g.body))):
            x,y = self.center(pos)
            if index:
                self.box(x-12,y-12,24,24,8,GREEN if index%2 else "#adf47d")
            else:
                self.box(x-14,y-14,28,28,10,GREEN)
                dx,dy = g.direction
                for sign in (-1,1):
                    a,b = x+dx*4+dy*6*sign,y+dy*4+dx*6*sign
                    self.dot(a,b,5,WHITE)
                    self.dot(a+dx*1.5,b+dy*1.5,2.7,INK)
        for i,num in enumerate((g.score,self.best)):
            self.label(669+128*i,263,str(num).zfill(2),34,BLUE,"center")
        status,button = {"ready":("Собирай яблоки!","Играть"),
                         "play":("Скорость  ×%.1f" % (160/self.delay()),"Пауза"),
                         "pause":("На паузе","Продолжить"),
                         "lost":("Игра окончена","Ещё раз"),
                         "won":("Победа!","Ещё раз")}[g.state]
        self.label(733,334,status,18,INK,"center")
        self.box(611,367,244,56,28,"#ffcb21")
        self.box(611,363,244,56,28,YELLOW)
        self.label(733,390,button,21,INK,"center")

    def delay(self):
        return max(65,160-self.game.score*4)

    def tick(self):
        self.timer = None
        self.game.advance()
        if self.game.score > self.best:
            self.best = self.game.score
            try:
                self.path.write_text(str(self.best),encoding="utf8")
            except OSError:
                pass
        self.refresh()

    def refresh(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.draw()
        if self.game.state == "play":
            self.timer = self.root.after(self.delay(),self.tick)

    def toggle(self):
        if self.game.state in ("lost","won"):
            self.game = Game()
        self.game.state = "pause" if self.game.state == "play" else "play"
        self.refresh()

    def blur(self,event):
        if self.game.state == "play":
            self.toggle()

    def hit(self,event):
        return 611 <= event.x/self.scale <= 855 and 363 <= event.y/self.scale <= 423

    def click(self,event):
        if self.hit(event):
            self.toggle()

    def key(self,event):
        key = event.keysym.lower()
        if event.char.lower() in ("ц","ф","ы","в","к"):
            key = event.char.lower()
        if key in KEYS and self.game.state in ("ready","play"):
            self.game.turn(KEYS[key])
            if self.game.state == "ready":
                self.toggle()
        elif key in ("space","return"):
            self.toggle()
        elif key in ("r","к"):
            self.game = Game()
            self.toggle()
        elif key == "escape" and self.game.state == "play":
            self.toggle()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
