import pyxel
from pyxel.cube import Node, Vec3, Camera, Mat4, Mesh, Shading
from PIL import Image

TITLE = "Imported Color Palette"
REVISION = "2026-12-13"

class ColorPalette:
    FilePaths = ["palette00.png", "palette01.png", "palette02.png", "palette03.png"]
    MaxColors = 100

    def __init__(self):
        rgbs = set()
        for file_path in self.FilePaths:
            rgbs.update(self._load_color_palette(file_path))
        self._colors = list(rgbs)[:self.MaxColors]

    def _load_color_palette(self, file_path):
        rgbs = set()
        image = Image.open(file_path)
        cols = image.getcolors(maxcolors=self.MaxColors)
        for col in cols:
            r, g, b, _ = col[1]
            rgbs.add(r * 65536 + g * 256 + b)
        return rgbs

    def colors(self):
        return list(self._colors)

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
        colors = pyxel.colors + self.color_palette.colors()
        pyxel.colors[:] = colors
        print("Loaded colors:", len(colors))

        self.girl = Girl()
        self.scene.add_child(self.girl)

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

    def touch_input(self):
        if not pyxel.btn(pyxel.MOUSE_BUTTON_LEFT):
            self.last_pressed = False
            return False
        just_pressed = not self.last_pressed
        self.last_pressed = True
        x = (pyxel.mouse_x - self.width / 2) / self.width * 2
        y = (pyxel.mouse_y - self.height / 2) / self.height * 2
        if abs(x) < 0.5 and abs(y) < 0.5:
            if just_pressed:
                return (0, 0)
            else:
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
