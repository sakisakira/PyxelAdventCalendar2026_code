import pyxel
from pyxel.cube import Node, Vec3, Camera, Mat4, Mesh, Shading
from PIL import Image

TITLE = "Custom Shading Palette"
REVISION = "2026-12-13"

GIF = None
FRAES = 120

class ColorPalette:
    FilePaths = ["palette00.png", "palette01.png", "palette02.png", "palette03.png"]
    MaxColors = 48 # (16 + 48) * 4 = 256 colors

    def __init__(self, orig_colors):
        rgbs = set()
        for file_path in self.FilePaths:
            rgbs.update(self._load_color_palette(file_path))
        loaded = [c for c in rgbs if c not in orig_colors][:self.MaxColors]
        self._base_colors = list(orig_colors) + loaded
        self._calc_mid_colors()
        self._calc_dark0_colors()
        self._calc_dark1_colors()
        self._calc_bright_colors()        

    def base_colors(self):
        return list(self._base_colors)
    
    def colors(self):
        return self._mid_colors + self._dark0_colors + self._dark1_colors + self._bright_colors
    
    def _load_color_palette(self, file_path):
        rgbs = set()
        image = Image.open(file_path)
        cols = image.getcolors(maxcolors=self.MaxColors)
        for col in cols:
            r, g, b, _ = col[1]
            rgbs.add(r * 65536 + g * 256 + b)
        return rgbs

    def _change_value(self, color, value):
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF
        r = min(max(int(r * value), 0), 255)
        g = min(max(int(g * value), 0), 255)
        b = min(max(int(b * value), 0), 255)
        return (r << 16) | (g << 8) | b

    def _calc_mid_colors(self):
        cols = []
        for color in self._base_colors:
            cols.append(self._change_value(color, 1.2))
        self._mid_colors = cols

    def _calc_dark0_colors(self):
        cols = []
        for color in self._base_colors:
            cols.append(self._change_value(color, 0.85))
        self._dark0_colors = cols

    def _calc_dark1_colors(self):
        cols = []
        for color in self._base_colors:
            cols.append(self._change_value(color, 1.1))
        self._dark1_colors = cols

    def _calc_bright_colors(self):
        cols = []
        for color in self._base_colors:
            cols.append(self._change_value(color, 1.5))
        self._bright_colors = cols

class ShadingPalette:
    def __init__(self, base_colors_count):
        self._base_colors_count = base_colors_count

    def palette(self, col, bright):
        cols_count = self._base_colors_count
        if col < 0 or col >= cols_count:
            print(f"Invalid color index: {col}, should be in range [0, {cols_count})")
            return None
        if bright < 0 or bright >= 8:
            print(f"Invalid brightness index: {bright}, should be in range [0, 8)")
            return None
        if bright == 0:
            return (cols_count + col, cols_count + col)
        elif bright == 1:
            return (cols_count + col, cols_count * 2 + col)
        elif bright == 2:
            return (cols_count * 2 + col, cols_count * 2 + col)
        elif bright == 3:
            return (col, cols_count * 2 + col)
        elif bright == 4 or bright == 5:
            return (col, col)
        elif bright == 6:
            return (cols_count * 3 + col, col)
        elif bright == 7:
            return (cols_count * 3 + col, cols_count * 3 + col)
        return None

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
        self.color_palette = ColorPalette(pyxel.colors)
        base_colors = self.color_palette.base_colors()
        print("Base colors:", len(base_colors))
        pyxel.colors[:] = base_colors

        self.girl = Girl()
        self.scene.add_child(self.girl)

        # シェーディング用のカスタムカラーパレットを設定する
        self.shading_palette = ShadingPalette(len(base_colors))
        pyxel.colors[:] = self.color_palette.colors()

        # シェーディングを設定する
        shading = Shading(pyxel.colors)
        shading.direction = Vec3(0.0, -1.0, -1.0).normalize()
        for col_index in range(len(base_colors)):
            for bright_index in range(8):
                cols = self.shading_palette.palette(col_index, bright_index)
                if cols is not None:
                    shading[col_index, bright_index] = cols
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
