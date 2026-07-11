import os
import cv2
import pygame
import moderngl
import numpy as np
import glm
import time
import config
from state.app_state import State
from render.ui_hud import UIHUD
from render.model_loader import ModelLoader
from render.particles import ParticleSystem

class Renderer:
    def __init__(self):
        # Initialize Pygame Video
        pygame.display.init()
        
        # Set OpenGL attributes
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
        
        self.screen = pygame.display.set_mode(
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT),
            pygame.OPENGL | pygame.DOUBLEBUF
        )
        pygame.display.set_caption(config.WINDOW_TITLE)
        
        # ModernGL Context
        self.ctx = moderngl.create_context()
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.ctx.enable(moderngl.DEPTH_TEST) # Depth test for 3D
        
        self.shader_dir = os.path.join(os.path.dirname(__file__), 'shaders')
        self._init_shaders()
        self._init_background()
        self._init_hologram()
        self._init_hud()
        
        # Particle System initialization
        self.particles = ParticleSystem(self.ctx, count=400)
        
        # Transformations
        self.cube_rotation = glm.vec3(0.0)
        self.sphere_rotation = glm.vec3(0.0)
        self.ring_rotation = 0.0
        
        self.last_time = time.time()
        
    def _read_shader_file(self, filename):
        with open(os.path.join(self.shader_dir, filename), 'r') as f:
            return f.read()
            
    def _init_shaders(self):
        # 1. Background shader
        self.bg_program = self.ctx.program(
            vertex_shader=self._read_shader_file('bg.vert'),
            fragment_shader=self._read_shader_file('bg.frag')
        )
        
        # 2. Bounding Cube shader
        self.cube_program = self.ctx.program(
            vertex_shader=self._read_shader_file('cube.vert'),
            fragment_shader=self._read_shader_file('cube.frag')
        )
        
        # 3. Hologram 3D shader
        self.holo_program = self.ctx.program(
            vertex_shader=self._read_shader_file('hologram.vert'),
            fragment_shader=self._read_shader_file('hologram.frag')
        )
        
        # 4. HUD overlay shader
        self.hud_program = self.ctx.program(
            vertex_shader=self._read_shader_file('bg.vert'),
            fragment_shader=self._read_shader_file('hud.frag')
        )
        
    def _init_background(self):
        # Screen-space quad vertices (x, y, u, v)
        vertices = np.array([
            -1.0, -1.0,  0.0, 1.0,
             1.0, -1.0,  1.0, 1.0,
            -1.0,  1.0,  0.0, 0.0,
            -1.0,  1.0,  0.0, 0.0,
             1.0, -1.0,  1.0, 1.0,
             1.0,  1.0,  1.0, 0.0,
        ], dtype='f4')
        
        self.bg_vbo = self.ctx.buffer(vertices.tobytes())
        self.bg_vao = self.ctx.simple_vertex_array(self.bg_program, self.bg_vbo, 'in_vert', 'in_texcoord')
        
        # Camera texture placeholder
        self.camera_tex = self.ctx.texture((config.CAMERA_WIDTH, config.CAMERA_HEIGHT), 3)
        self.camera_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        
    def _init_hologram(self):
        # A. Wireframe bounding cube vertices
        cube_vertices = np.array([
            # Front face
            -0.5, -0.5,  0.5,  0.5, -0.5,  0.5,
             0.5, -0.5,  0.5,  0.5,  0.5,  0.5,
             0.5,  0.5,  0.5, -0.5,  0.5,  0.5,
            -0.5,  0.5,  0.5, -0.5, -0.5,  0.5,
            # Back face
            -0.5, -0.5, -0.5,  0.5, -0.5, -0.5,
             0.5, -0.5, -0.5,  0.5,  0.5, -0.5,
             0.5,  0.5, -0.5, -0.5,  0.5, -0.5,
            -0.5,  0.5, -0.5, -0.5, -0.5, -0.5,
            # Connecting edges
            -0.5, -0.5,  0.5, -0.5, -0.5, -0.5,
             0.5, -0.5,  0.5,  0.5, -0.5, -0.5,
             0.5,  0.5,  0.5,  0.5,  0.5, -0.5,
            -0.5,  0.5,  0.5, -0.5,  0.5, -0.5,
        ], dtype='f4')
        
        self.cube_vbo = self.ctx.buffer(cube_vertices.tobytes())
        self.cube_vao = self.ctx.simple_vertex_array(self.cube_program, self.cube_vbo, 'in_vert')
        
        # B. Model Catalog programmatically generated
        # Model 0: Globe (Sphere)
        sphere_vertices, sphere_indices = ModelLoader.generate_sphere(radius=0.35, slices=32, stacks=20)
        self.sphere_vbo = self.ctx.buffer(sphere_vertices.tobytes())
        self.sphere_ibo = self.ctx.buffer(sphere_indices.tobytes())
        self.sphere_vao = self.ctx.vertex_array(
            self.holo_program,
            [(self.sphere_vbo, '3f 3f 2f', 'in_vert', 'in_normal', 'in_texcoord')],
            index_buffer=self.sphere_ibo
        )
        
        # Model 1: Pyramid
        pyramid_vertices, pyramid_indices = ModelLoader.generate_pyramid(width=0.55, height=0.6)
        self.pyramid_vbo = self.ctx.buffer(pyramid_vertices.tobytes())
        self.pyramid_ibo = self.ctx.buffer(pyramid_indices.tobytes())
        self.pyramid_vao = self.ctx.vertex_array(
            self.holo_program,
            [(self.pyramid_vbo, '3f 3f 2f', 'in_vert', 'in_normal', 'in_texcoord')],
            index_buffer=self.pyramid_ibo
        )
        
        # Model 2: Cylinder (Reactor)
        cylinder_vertices, cylinder_indices = ModelLoader.generate_cylinder(radius=0.25, height=0.55, segments=32)
        self.cylinder_vbo = self.ctx.buffer(cylinder_vertices.tobytes())
        self.cylinder_ibo = self.ctx.buffer(cylinder_indices.tobytes())
        self.cylinder_vao = self.ctx.vertex_array(
            self.holo_program,
            [(self.cylinder_vbo, '3f 3f 2f', 'in_vert', 'in_normal', 'in_texcoord')],
            index_buffer=self.cylinder_ibo
        )
        
        # Model 3: Torus
        torus_vertices, torus_indices = ModelLoader.generate_torus(major_radius=0.28, minor_radius=0.08, radial_segments=32, tubular_segments=16)
        self.torus_vbo = self.ctx.buffer(torus_vertices.tobytes())
        self.torus_ibo = self.ctx.buffer(torus_indices.tobytes())
        self.torus_vao = self.ctx.vertex_array(
            self.holo_program,
            [(self.torus_vbo, '3f 3f 2f', 'in_vert', 'in_normal', 'in_texcoord')],
            index_buffer=self.torus_ibo
        )
        
        self.model_vaos = [self.sphere_vao, self.pyramid_vao, self.cylinder_vao, self.torus_vao]
        
        # C. Energy Ring
        ring_vertices = ModelLoader.generate_ring(inner_radius=0.38, outer_radius=0.45, segments=64)
        self.ring_vbo = self.ctx.buffer(ring_vertices.tobytes())
        self.ring_vao = self.ctx.vertex_array(
            self.holo_program,
            [(self.ring_vbo, '3f 3f 2f', 'in_vert', 'in_normal', 'in_texcoord')]
        )
        
    def _init_hud(self):
        self.hud_renderer = UIHUD(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self.hud_vao = self.ctx.simple_vertex_array(self.hud_program, self.bg_vbo, 'in_vert', 'in_texcoord')
        
        # HUD texture
        self.hud_tex = self.ctx.texture((config.WINDOW_WIDTH, config.WINDOW_HEIGHT), 4)
        self.hud_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        
    def _render_hologram_instance(self, vao, model_matrix, build_progress, proj, view, camera_pos, now, color, glow_mode=False, slide_progress=1.0):
        self.holo_program['Time'].value = now
        self.holo_program['Color'].value = color
        self.holo_program['CameraPosition'].value = tuple(camera_pos)
        self.holo_program['BuildProgress'].value = build_progress
        self.holo_program['GlowMode'].value = glow_mode
        self.holo_program['SlideProgress'].value = slide_progress
        
        self.holo_program['Projection'].write(proj)
        self.holo_program['View'].write(view)
        self.holo_program['Model'].write(model_matrix)
        
        vao.render(moderngl.TRIANGLES)
        
    def _render_dual_pass_hologram(self, vao, model_matrix, build_progress, proj, view, camera_pos, now, color, slide_progress=1.0):
        # 1. Bloom glow envelope pass (scaled up, depth writes disabled)
        self.ctx.depth_write = False
        model_glow = glm.scale(model_matrix, glm.vec3(1.04))
        self._render_hologram_instance(vao, model_glow, build_progress, proj, view, camera_pos, now, color, glow_mode=True, slide_progress=slide_progress)
        
        # 2. Sharp core pass (normal scale, depth writes enabled)
        self.ctx.depth_write = True
        self._render_hologram_instance(vao, model_matrix, build_progress, proj, view, camera_pos, now, color, glow_mode=False, slide_progress=slide_progress)
        
    def render(self, camera_frame, app_state, hand_detected, gesture_type, extra_data):
        now = time.time()
        dt = now - self.last_time
        self.last_time = now
        
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)
        self.ctx.screen.use()
        
        # 1. Render camera background
        if camera_frame is not None:
            frame_rgb = cv2.cvtColor(camera_frame, cv2.COLOR_BGR2RGB)
            self.camera_tex.write(frame_rgb.tobytes())
            self.camera_tex.use(0)
            self.bg_program['Texture'].value = 0
            
            self.ctx.disable(self.ctx.DEPTH_TEST)
            self.bg_vao.render(moderngl.TRIANGLES)
            
        # 2. Render 3D Hologram Components
        show_hologram = app_state.current_state in [State.SPAWNING, State.SPAWNED, State.DESTROYING]
        
        if show_hologram:
            self.ctx.enable(self.ctx.DEPTH_TEST)
            
            # Setup Projection and View Matrices
            camera_pos = glm.vec3(0, 0, 2.3)
            proj = glm.perspective(glm.radians(45.0), config.WINDOW_WIDTH / config.WINDOW_HEIGHT, 0.1, 100.0)
            view = glm.lookAt(camera_pos, glm.vec3(0, 0, 0), glm.vec3(0, 1, 0))
            
            # Build transition progress
            build_progress = 1.0
            if app_state.current_state == State.SPAWNING:
                build_progress = app_state.transition_progress
            elif app_state.current_state == State.DESTROYING:
                build_progress = app_state.transition_progress
                
            # Hand scale / Zoom mapping
            hand_scale = extra_data.get("hand_scale", 0.5) # Normalized 0.0 (far) to 1.0 (close)
            scale_val = 0.5 + (hand_scale * 1.5)
            
            # Dynamic Color Morphing: High Saturation Cyan (cool) -> Intense Electric Magenta (hot)
            # Cool Cyan: (0.0, 0.95, 1.0, 0.65)
            # Hot Magenta: (1.0, 0.0, 1.0, 0.90)
            r = 0.0 + hand_scale * 1.0
            g = 0.95 - hand_scale * 0.95
            b = 1.0
            a = 0.65 + hand_scale * 0.25
            current_color = (r, g, b, a)
            
            # Bounding cube is scaled by build progress during spawning/destroying
            cube_scale = scale_val * build_progress
            
            # --- Pass A: Outer Bounding Cube ---
            self.cube_rotation.y += 0.008
            self.cube_rotation.x += 0.003
            
            model_cube = glm.mat4(1.0)
            model_cube = glm.rotate(model_cube, self.cube_rotation.x, glm.vec3(1, 0, 0))
            model_cube = glm.rotate(model_cube, self.cube_rotation.y, glm.vec3(0, 1, 0))
            model_cube = glm.scale(model_cube, glm.vec3(cube_scale))
            
            self.cube_program['Time'].value = now
            self.cube_program['Color'].value = current_color
            self.cube_program['Projection'].write(proj)
            self.cube_program['View'].write(view)
            self.cube_program['Model'].write(model_cube)
            
            self.cube_vao.render(moderngl.LINES)
            
            # --- Pass B: Interactive Object Rotation Calculation ---
            wrist_pos = extra_data.get("wrist_pos")
            if wrist_pos:
                # Tilt offset based on wrist position (yaw & pitch)
                yaw_offset = (wrist_pos[0] - 0.5) * glm.radians(70.0)
                pitch_offset = (wrist_pos[1] - 0.5) * glm.radians(70.0)
            else:
                yaw_offset = 0.0
                pitch_offset = 0.0
                
            # Wrist Roll rotation
            roll_angle = extra_data.get("roll_angle", 0.0)
            
            # Auto spin around Y (unless open palm gesture is active)
            if gesture_type != "OPEN_PALM":
                self.sphere_rotation.y -= 0.015
                
            self.sphere_rotation.x += 0.002
            
            # Base model matrix for inner object
            model_base = glm.mat4(1.0)
            model_base = glm.scale(model_base, glm.vec3(scale_val))
            
            # Apply interactive rotations
            model_base = glm.rotate(model_base, self.sphere_rotation.y, glm.vec3(0, 1, 0))
            model_base = glm.rotate(model_base, pitch_offset, glm.vec3(1, 0, 0))
            model_base = glm.rotate(model_base, yaw_offset, glm.vec3(0, 1, 0))
            model_base = glm.rotate(model_base, roll_angle, glm.vec3(0, 0, 1))
            
            # --- Pass C: Render Inner Objects (With Slide Transitions & Bloom) ---
            if app_state.slide_progress < 1.0:
                # Slide Transition active
                # 1. Slide out previous model
                offset_prev = -app_state.slide_progress * app_state.slide_direction * 1.6
                model_prev = glm.translate(model_base, glm.vec3(offset_prev, 0.0, 0.0))
                self._render_dual_pass_hologram(
                    self.model_vaos[app_state.prev_hologram_index],
                    model_prev,
                    build_progress,
                    proj,
                    view,
                    camera_pos,
                    now,
                    current_color,
                    slide_progress=app_state.slide_progress
                )
                
                # 2. Slide in current model
                offset_curr = (1.0 - app_state.slide_progress) * app_state.slide_direction * 1.6
                model_curr = glm.translate(model_base, glm.vec3(offset_curr, 0.0, 0.0))
                self._render_dual_pass_hologram(
                    self.model_vaos[app_state.hologram_index],
                    model_curr,
                    build_progress,
                    proj,
                    view,
                    camera_pos,
                    now,
                    current_color,
                    slide_progress=app_state.slide_progress
                )
            else:
                # No transition, just render current model in dual pass
                self._render_dual_pass_hologram(
                    self.model_vaos[app_state.hologram_index],
                    model_base,
                    build_progress,
                    proj,
                    view,
                    camera_pos,
                    now,
                    current_color,
                    slide_progress=1.0
                )
                
            # --- Pass D: Bottom Energy Ring (Also Dual-pass Bloomed) ---
            self.ring_rotation += 0.02
            model_ring = glm.mat4(1.0)
            model_ring = glm.translate(model_ring, glm.vec3(0.0, -0.3 * scale_val, 0.0))
            model_ring = glm.rotate(model_ring, self.ring_rotation, glm.vec3(0, 1, 0))
            model_ring = glm.scale(model_ring, glm.vec3(scale_val * build_progress))
            
            self.holo_program['Time'].value = now
            self.holo_program['Color'].value = current_color
            self.holo_program['CameraPosition'].value = tuple(camera_pos)
            self.holo_program['BuildProgress'].value = build_progress
            self.holo_program['Projection'].write(proj)
            self.holo_program['View'].write(view)
            
            # Glow pass for energy ring
            self.ctx.depth_write = False
            self.holo_program['GlowMode'].value = True
            model_ring_glow = glm.scale(model_ring, glm.vec3(1.04, 1.0, 1.04))
            self.holo_program['Model'].write(model_ring_glow)
            self.ring_vao.render(moderngl.TRIANGLE_STRIP)
            
            # Sharp pass for energy ring
            self.ctx.depth_write = True
            self.holo_program['GlowMode'].value = False
            self.holo_program['Model'].write(model_ring)
            self.ring_vao.render(moderngl.TRIANGLE_STRIP)
            
            # --- Pass E: Orbiting/Exploding Particles ---
            self.particles.update(dt, app_state.current_state, build_progress)
            
            model_particles = glm.mat4(1.0)
            model_particles = glm.scale(model_particles, glm.vec3(scale_val))
            self.particles.render(proj, view, model_particles, current_color)
            
        # 3. Render HUD overlay
        hud_surface = self.hud_renderer.draw(app_state, hand_detected, gesture_type, extra_data)
        hud_data = pygame.image.tostring(hud_surface, 'RGBA', False)
        
        self.hud_tex.write(hud_data)
        self.hud_tex.use(1)
        self.hud_program['Texture'].value = 1
        
        self.ctx.disable(self.ctx.DEPTH_TEST)
        self.hud_vao.render(moderngl.TRIANGLES)
        
        # Swap buffers
        pygame.display.flip()
        
    def close(self):
        pygame.quit()
