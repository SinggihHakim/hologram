import numpy as np
import moderngl
import time
import config
from state.app_state import State

class ParticleSystem:
    def __init__(self, ctx, count=400):
        self.ctx = ctx
        self.count = count
        
        # Particle properties: positions (x, y, z), alphas (a)
        # Format: [x, y, z, alpha] -> size = count * 4
        self.data = np.zeros((self.count, 4), dtype='f4')
        
        # Simulation parameters on CPU
        self.radii = np.random.uniform(0.3, 0.7, self.count)
        self.angles = np.random.uniform(0, 2.0 * np.pi, self.count)
        self.speeds = np.random.uniform(0.3, 1.0, self.count)
        self.heights = np.random.uniform(-0.5, 0.5, self.count)
        self.vertical_speeds = np.random.uniform(-0.1, 0.1, self.count)
        self.alphas = np.random.uniform(0.3, 0.9, self.count)
        
        # Create buffer & VAO
        self.vbo = self.ctx.buffer(reserve=self.count * 16) # 4 floats * 4 bytes = 16 bytes per particle
        
        # Simple point shader for particles with GlowMode support
        self.program = self.ctx.program(
            vertex_shader="""
                #version 330
                in vec4 in_pos_alpha;
                out float v_alpha;
                
                uniform mat4 Projection;
                uniform mat4 View;
                uniform mat4 Model;
                uniform bool GlowMode;
                
                void main() {
                    v_alpha = in_pos_alpha.w;
                    gl_Position = Projection * View * Model * vec4(in_pos_alpha.xyz, 1.0);
                    
                    // Adjust point size based on depth distance and glow mode
                    float base_size = GlowMode ? 26.0 : 12.0;
                    gl_PointSize = clamp(base_size / gl_Position.w, 1.5, 24.0);
                }
            """,
            fragment_shader="""
                #version 330
                in float v_alpha;
                out vec4 f_color;
                
                uniform vec4 Color;
                uniform bool GlowMode;
                
                void main() {
                    // Make points circular instead of square
                    vec2 circ_coord = gl_PointCoord - vec2(0.5);
                    if (dot(circ_coord, circ_coord) > 0.25) {
                        discard;
                    }
                    
                    float dist = length(circ_coord);
                    float edge_glow = smoothstep(0.5, 0.0, dist);
                    
                    if (GlowMode) {
                        // Soft, wide emissive outer bloom envelope
                        f_color = vec4(Color.rgb * 2.5, Color.a * v_alpha * edge_glow * 0.35);
                    } else {
                        // Sharp, bright core point
                        float core = smoothstep(0.25, 0.0, dist);
                        f_color = vec4(Color.rgb * 1.5, Color.a * v_alpha * (edge_glow * 0.6 + core * 0.4));
                    }
                }
            """
        )
        
        self.vao = self.ctx.simple_vertex_array(self.program, self.vbo, 'in_pos_alpha')
        
    def update(self, dt, current_state=None, transition_progress=1.0):
        # We check if the hologram is currently exploding/destroying
        is_destroying = (current_state == State.DESTROYING)
        
        for i in range(self.count):
            if is_destroying:
                # Radial explosion: move particles outwards from the center very fast
                pos = self.data[i, 0:3]
                dist = np.linalg.norm(pos)
                if dist < 0.01:
                    dir_vec = np.array([0.0, 1.0, 0.0])
                else:
                    dir_vec = pos / dist
                
                # Move outwards fast
                speed = 2.0
                self.data[i, 0:3] += dir_vec * speed * dt
                # Fade out particles based on destroy transition progress
                self.data[i, 3] = self.alphas[i] * transition_progress
            else:
                # Normal cylindrical orbits
                self.angles[i] += self.speeds[i] * dt
                self.heights[i] += self.vertical_speeds[i] * dt
                
                # Reset if particle drifts out of bounds vertically
                if self.heights[i] > 0.5:
                    self.heights[i] = -0.5
                elif self.heights[i] < -0.5:
                    self.heights[i] = 0.5
                    
                x = self.radii[i] * np.cos(self.angles[i])
                z = self.radii[i] * np.sin(self.angles[i])
                y = self.heights[i]
                
                self.data[i, 0] = x
                self.data[i, 1] = y
                self.data[i, 2] = z
                self.data[i, 3] = self.alphas[i]
            
        # Upload data to VBO
        self.vbo.write(self.data.tobytes())
        
    def render(self, proj, view, model, color):
        self.ctx.enable(moderngl.PROGRAM_POINT_SIZE)
        
        # Write shared uniforms
        self.program['Projection'].write(proj)
        self.program['View'].write(view)
        self.program['Model'].write(model)
        self.program['Color'].value = color
        
        # Pass 1: Bloom glow envelope pass (scaled up, depth writes disabled)
        self.ctx.depth_write = False
        self.program['GlowMode'].value = True
        self.vao.render(moderngl.POINTS)
        
        # Pass 2: Sharp core pass (normal scale, depth writes enabled)
        self.ctx.depth_write = True
        self.program['GlowMode'].value = False
        self.vao.render(moderngl.POINTS)
