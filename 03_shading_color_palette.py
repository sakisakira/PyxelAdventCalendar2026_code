import pyxel
from pyxel.cube import Node, Vec3, Camera, Mat4, Mesh, Shading
from PIL import Image

TITLE = "Shading Color Palette"
REVISION = "2026-12-13"

GIF = "03.gif"
FRAES = 120

class ColorPalette:
    FilePaths = ["palette00.png", "palette01.png", "palette02.png", "palette03.png"]
    MaxColors = 100

    def __init__(self):
        rgbs = set()
        for file_path in self.FilePaths:
            rgbs.update(self._load_color_palette(file_path))
        self._loaded_colors = list(rgbs)[:self.MaxColors]
        self._calc_dark0_colors()
        self._calc_dark1_colors()
        self._calc_bright_colors()        

    def _load_color_palette(self, file_path):
        rgbs = set()
        image = Image.open(file_path)
        cols = image.getcolors(maxcolors=self.MaxColors)
        for col in cols:
            r, g, b, _ = col[1]
            rgbs.add(r * 65536 + g * 256 + b)
        return rgbs

    def colors(self):
        return self._loaded_colors + self.dark0_colors + self.dark1_colors + self.bright_colors
    
    def loaded_colors(self):
        return list(self._loaded_colors)

    def _change_value(self, color, value):
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF
        r = min(max(int(r * value), 0), 255)
        g = min(max(int(g * value), 0), 255)
        b = min(max(int(b * value), 0), 255)
        return (r << 16) | (g << 8) | b

    def _calc_dark0_colors(self):
        cols = []
        for color in self._loaded_colors:
            cols.append(self._change_value(color, 0.5))
        self.dark0_colors = cols

    def _calc_dark1_colors(self):
        cols = []
        for color in self._loaded_colors:
            cols.append(self._change_value(color, 0.75))
        self.dark1_colors = cols

    def _calc_bright_colors(self):
        cols = []
        for color in self._loaded_colors:
            cols.append(self._change_value(color, 1.15))
        self.bright_colors = cols

class Girl(Node):
    def __init__(self):
        super().__init__()
        mesh = Mesh.from_glb("girl_model.glb")
        self.motions = [
            next(motion for motion in mesh.motions if motion.name == name)
            for name in ["standby"]
        ]
        self.actor = Node.from_mesh(mesh)
        self.transform = Mat4.from_translation(Vec3(0.0, 0.0, 0.0))
        self.add_child(self.actor)
        self.actor.play_motion(self.motions[0], speed=1.0, loop=True)

    def coordinate(self):
        return self.transform.pos + Vec3(0.0, 2.3, 0.0)

class App:
    def __init__(self):
        self.width = 320
        self.height = 240
        pyxel.init(self.width, self.height, title=TITLE)
        pyxel.mouse(True)

        self.scene = Node()
        self.scene.camera = Camera()
        self.scene.camera.near = 0.1
        self.scene.camera.far = 10.0
        self.scene.camera.clear_color = 7
        self.scene.camera.fov = 45.0

        # モデル読み込み前にカラーパレットを設定する
        self.color_palette = ColorPalette()
        orig_colors = list(pyxel.colors)
        loaded_colors = self.color_palette.loaded_colors()
        print("Loaded colors:", len(loaded_colors))
        pyxel.colors[:] = orig_colors + loaded_colors

        self.girl = Girl()
        self.scene.add_child(self.girl)

        # シェーディングを設定する
        pyxel.colors[:] = orig_colors + self.color_palette.colors()        
        shading = Shading(pyxel.colors)
        shading.direction = Vec3(0.0, -1.0, -1.0).normalize()
        self.scene.shading = shading

        init_pos = Vec3(-1.0, 0, 1.0).normalize()
        self.update_camera(init_pos.x, init_pos.z)

        pyxel.run(self.update, self.draw)

    def update(self):
        xy = self.touch_input()
        if (xy):
            x, y = xy
            self.update_camera(x, y)

        self.scene.update()

        if GIF and pyxel.frame_count > FRAES:
            pyxel.screencast(GIF, scale=2)
            pyxel.quit()

    def touch_input(self):
        if not pyxel.btn(pyxel.MOUSE_BUTTON_LEFT):
            return False
        x = (pyxel.mouse_x - self.width / 2) / self.width * 2
        y = (pyxel.mouse_y - self.height / 2) / self.height * 2
        if abs(x) < 0.5 and abs(y) < 0.5:
            return False
        len = (x * x + y * y) ** 0.5
        return (x / len, y / len)

    def update_camera(self, x, y):
        eye = Vec3(-6.0 * x, 4.0, 6.0 * y)
        self.scene.camera.transform = Mat4.look_at(eye, self.girl.coordinate())

    def draw(self):
        self.scene.draw(0, 0, pyxel.width, pyxel.height)
        pyxel.text(5, 5, f"{TITLE}, Revision: {REVISION}", 13)

App()
