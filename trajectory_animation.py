from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *  # Import all GLUT functions
from OpenGL.GLUT.fonts import GLUT_BITMAP_HELVETICA_12  # Explicitly import the font

from points_data import points  # ✅ 直接导入 points 列表
import math

class TrajectoryAnimation:
    def __init__(self):
        self.points = points  # 使用静态 Python 点列表

        # Calculate the bounding box of the points
        min_x = min(pt[0] for pt in self.points)
        max_x = max(pt[0] for pt in self.points)
        min_y = min(pt[1] for pt in self.points)
        max_y = max(pt[1] for pt in self.points)
        min_z = min(pt[2] for pt in self.points)
        max_z = max(pt[2] for pt in self.points)

        self.trajectory_extent = max(max_x - min_x, max_y - min_y, max_z - min_z) / 2.0

        self.angle_x = 0.0
        self.angle_y = 0.0

        self.camera_target = [
            (min_x + max_x) / 2.0,
            (min_y + max_y) / 2.0,
            (min_z + max_z) / 2.0
        ]
        initial_radius = self.trajectory_extent * 3.0
        self.current_eye_pos = [
            self.camera_target[0] + initial_radius * math.cos(math.radians(self.angle_y)) * math.cos(math.radians(self.angle_x)),
            self.camera_target[1] + initial_radius * math.sin(math.radians(self.angle_y)) * math.cos(math.radians(self.angle_x)),
            self.camera_target[2] + initial_radius * math.sin(math.radians(self.angle_x))
        ]

        self.current_index = 0
        self.timer_interval = 80
        self.scale_factor = 1.0
        self.lerp_factor = 0.1

    def setup_view(self, w, h):
        glutInit()
        glEnable(GL_MULTISAMPLE)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.0, 0.0, 0.2, 1.0)
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        gluPerspective(35, w / h if h != 0 else 1, 0.1, 10000.0)
        glLoadIdentity()
        gluPerspective(45, w / h if h != 0 else 1, 0.1, 10000.0)
        glMatrixMode(GL_MODELVIEW)

    def update_animation(self):
        self.current_index = (self.current_index + 1) % len(self.points)

    def draw_shadow(self, x, y, z, height):
        shadow_radius = 0.15 * height
        glPushMatrix()
        glTranslatef(x, y, 0)
        glColor4f(0.1, 0.1, 0.1, 0.5)#给圆锥体加点阴影
        glBegin(GL_POLYGON)
        for i in range(360):
            angle = math.radians(i)
            glVertex2f(shadow_radius * math.cos(angle), shadow_radius * math.sin(angle))
        glEnd()
        glPopMatrix()
    def draw_cone(self, x, y, z):
        height = 0.25 * self.trajectory_extent
        radius = 0.10 * self.trajectory_extent
        glPushMatrix()
        glTranslatef(x, y, z)
        glColor4f(1.0, 1.0, 1.0, 1.0)
        quad = gluNewQuadric()
        gluCylinder(quad, 0.0, radius, height, 16, 16)
        glPopMatrix()

    def draw_sphere(self, x, y, z, is_red=False):
        glPushMatrix()
        glTranslatef(x, y, z)
        if is_red:
            glColor4f(1.0, 0.0, 0.0, 1.0)  # 红球
        else:
            glColor4f(1.0, 1.0, 1.0, 1.0)  # 白球
        quad = gluNewQuadric()
        gluSphere(quad, 0.03 * self.trajectory_extent, 24, 24)  # 更大的球体
        glPopMatrix()
        if is_red:
            self.draw_cone(x, y, z)

    def draw_background_cube(self, size=None):
        size = size or self.trajectory_extent * 3.5
        hs = size / 2
        vertices = [
            (-hs, -hs, -hs), (hs, -hs, -hs), (hs, hs, -hs), (-hs, hs, -hs),
            (-hs, -hs, hs),  (hs, -hs, hs),  (hs, hs, hs),  (-hs, hs, hs)
        ]
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7)
        ]
        glColor4f(0.3, 0.7, 1.0, 0.5)
        glBegin(GL_LINES)
        for edge in edges:
            for vertex in edge:
                glVertex3f(*vertices[vertex])
        glEnd()

    def draw_axes(self, x, y, z):
        glDisable(GL_LIGHTING)
        length = 0.3 * self.trajectory_extent
        glPushMatrix()
        glLineWidth(2.0)
        glBegin(GL_LINES)
        glColor3f(1.0, 0.0, 0.0)
        glVertex3f(x, y, z)
        glVertex3f(x + length, y, z)
        glColor3f(0.0, 1.0, 1.0)
        glVertex3f(x, y, z)
        glVertex3f(x, y + length, z)
        glColor3f(0.0, 0.0, 1.0)
        glVertex3f(x, y, z)
        glVertex3f(x, y, z + length)
        glEnd()
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 1.0, 1.0)
        glEnable(GL_LIGHTING)
        glRasterPos3f(x + length, y, z)
        for char in b'x':
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)
        glRasterPos3f(x, y + length, z)
        for char in b'y':
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)
        glRasterPos3f(x, y, z + length)
        for char in b'z':
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, char)
        glLineWidth(1.0)
        glPopMatrix()

    def draw(self, w, h):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        desired_target_point = self.points[self.current_index]
        radius = self.trajectory_extent * 8.0 / self.scale_factor
        desired_eye_x = desired_target_point[0] + radius * math.cos(math.radians(self.angle_y)) * math.cos(math.radians(self.angle_x))
        desired_eye_z = desired_target_point[2] + radius * math.sin(math.radians(self.angle_x))
        desired_eye_y = desired_target_point[1] + radius * math.sin(math.radians(self.angle_y)) * math.cos(math.radians(self.angle_x))
        desired_eye_pos = [desired_eye_x, desired_eye_y, desired_eye_z]
        for i in range(3):
            self.camera_target[i] += (desired_target_point[i] - self.camera_target[i]) * self.lerp_factor
            self.current_eye_pos[i] += (desired_eye_pos[i] - self.current_eye_pos[i]) * self.lerp_factor
        gluLookAt(self.current_eye_pos[0], self.current_eye_pos[1], self.current_eye_pos[2],
                  self.camera_target[0], self.camera_target[1], self.camera_target[2],
                  0, 0, 1)
        cube_size = self.trajectory_extent * 4.5
        self.draw_background_cube(size=cube_size)
        glDisable(GL_LIGHTING)
        glColor4f(1.0, 1.0, 1.0, 0.8)
        glLineWidth(3.0)
        glBegin(GL_LINE_STRIP)
        for pt in self.points:
            glVertex3f(*pt)
        glEnd()
        glEnable(GL_LIGHTING)  # 恢复光照

        for i, pt in enumerate(self.points):
            if i % 200 == 0 or i == len(self.points) - 1:
                is_red = (i == self.current_index)
                self.draw_sphere(*pt, is_red=is_red)

        x, y, z = self.points[self.current_index]
        self.draw_cone(x, y, z)
        self.draw_axes(x, y, z)