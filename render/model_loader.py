import numpy as np

class ModelLoader:
    @staticmethod
    def generate_sphere(radius=0.5, slices=32, stacks=16):
        """Generates sphere vertices with positions, normals, and texture coordinates."""
        vertices = []
        indices = []
        
        # Generate vertices
        for i in range(stacks + 1):
            phi = np.pi * i / stacks
            for j in range(slices + 1):
                theta = 2.0 * np.pi * j / slices
                
                # Position
                x = radius * np.sin(phi) * np.cos(theta)
                y = radius * np.cos(phi)
                z = radius * np.sin(phi) * np.sin(theta)
                
                # Normal
                nx = x / radius
                ny = y / radius
                nz = z / radius
                
                # Texcoord
                u = j / slices
                v = i / stacks
                
                vertices.extend([x, y, z, nx, ny, nz, u, v])
                
        # Generate indices
        for i in range(stacks):
            for j in range(slices):
                p1 = i * (slices + 1) + j
                p2 = p1 + slices + 1
                
                # First triangle
                indices.extend([p1, p2, p1 + 1])
                # Second triangle
                indices.extend([p1 + 1, p2, p2 + 1])
                
        return np.array(vertices, dtype='f4'), np.array(indices, dtype='i4')

    @staticmethod
    def generate_ring(inner_radius=0.4, outer_radius=0.6, segments=64):
        """Generates a flat horizontal ring (disc with hole) for GL_TRIANGLE_STRIP."""
        vertices = []
        for i in range(segments + 1):
            angle = 2.0 * np.pi * i / segments
            cos_a = np.cos(angle)
            sin_a = np.sin(angle)
            
            # Inner vertex: pos(x, y, z), normal(0, 1, 0), texcoord(0, i/segments)
            vertices.extend([inner_radius * cos_a, 0.0, inner_radius * sin_a, 0.0, 1.0, 0.0, 0.0, i / segments])
            # Outer vertex: pos(x, y, z), normal(0, 1, 0), texcoord(1, i/segments)
            vertices.extend([outer_radius * cos_a, 0.0, outer_radius * sin_a, 0.0, 1.0, 0.0, 1.0, i / segments])
            
        return np.array(vertices, dtype='f4')

    @staticmethod
    def generate_pyramid(width=0.6, height=0.7):
        """Generates a 3D pyramid with positions, normals, and texture coordinates."""
        half_w = width / 2.0
        half_h = height / 2.0
        
        # 5 vertices: 0=tip, 1=bot-left-front, 2=bot-right-front, 3=bot-right-back, 4=bot-left-back
        # To compute correct normals, we define vertices per face (triangles)
        vertices = []
        indices = []
        
        # Face vertices definition helper (pos, normal, texcoord)
        # Faces: Front, Right, Back, Left, Bottom (2 triangles)
        faces_data = [
            # Front Face: Tip (0, hh, 0), Bot-Left-Front (-hw, -hh, hw), Bot-Right-Front (hw, -hh, hw)
            # Normal: cross(BLF-Tip, BRF-BLF) -> approx normal pointing forward-up
            ([0.0, half_h, 0.0], [-half_w, -half_h, half_w], [half_w, -half_h, half_w]),
            # Right Face: Tip (0, hh, 0), Bot-Right-Front (hw, -hh, hw), Bot-Right-Back (hw, -hh, -hw)
            ([0.0, half_h, 0.0], [half_w, -half_h, half_w], [half_w, -half_h, -half_w]),
            # Back Face: Tip (0, hh, 0), Bot-Right-Back (hw, -hh, -hw), Bot-Left-Back (-hw, -hh, -hw)
            ([0.0, half_h, 0.0], [half_w, -half_h, -half_w], [-half_w, -half_h, -half_w]),
            # Left Face: Tip (0, hh, 0), Bot-Left-Back (-hw, -hh, -hw), Bot-Left-Front (-hw, -hh, hw)
            ([0.0, half_h, 0.0], [-half_w, -half_h, -half_w], [-half_w, -half_h, half_w]),
        ]
        
        v_idx = 0
        for f_idx, face in enumerate(faces_data):
            p0, p1, p2 = np.array(face[0]), np.array(face[1]), np.array(face[2])
            # Normal calculation
            edge1 = p1 - p0
            edge2 = p2 - p1
            normal = np.cross(edge1, edge2)
            normal = normal / np.linalg.norm(normal)
            
            # Add vertices: (pos, normal, texcoord)
            # Tip
            vertices.extend(list(p0) + list(normal) + [0.5, 1.0])
            # BL
            vertices.extend(list(p1) + list(normal) + [0.0, 0.0])
            # BR
            vertices.extend(list(p2) + list(normal) + [1.0, 0.0])
            
            indices.extend([v_idx, v_idx + 1, v_idx + 2])
            v_idx += 3
            
        # Bottom Face (2 triangles)
        # BLF, BRF, BRB, BLB
        blf = [-half_w, -half_h, half_w]
        brf = [half_w, -half_h, half_w]
        brb = [half_w, -half_h, -half_w]
        blb = [-half_w, -half_h, -half_w]
        normal = [0.0, -1.0, 0.0]
        
        vertices.extend(blf + normal + [0.0, 1.0])
        vertices.extend(brf + normal + [1.0, 1.0])
        vertices.extend(brb + normal + [1.0, 0.0])
        vertices.extend(blb + normal + [0.0, 0.0])
        
        indices.extend([v_idx, v_idx + 1, v_idx + 2])
        indices.extend([v_idx, v_idx + 2, v_idx + 3])
        
        return np.array(vertices, dtype='f4'), np.array(indices, dtype='i4')

    @staticmethod
    def generate_cylinder(radius=0.3, height=0.7, segments=32):
        """Generates a 3D cylinder with positions, normals, and texture coordinates."""
        vertices = []
        indices = []
        half_h = height / 2.0
        
        # We'll build the side wall, top cap, and bottom cap
        # 1. Side wall vertices
        side_start = 0
        for i in range(segments + 1):
            angle = 2.0 * np.pi * i / segments
            cos_a = np.cos(angle)
            sin_a = np.sin(angle)
            
            x = radius * cos_a
            z = radius * sin_a
            
            # Normal points outwards radially
            nx, ny, nz = cos_a, 0.0, sin_a
            u = i / segments
            
            # Top vertex
            vertices.extend([x, half_h, z, nx, ny, nz, u, 1.0])
            # Bottom vertex
            vertices.extend([x, -half_h, z, nx, ny, nz, u, 0.0])
            
        # Side indices (triangle strip)
        for i in range(segments):
            p1 = side_start + 2 * i
            p2 = p1 + 1
            p3 = p1 + 2
            p4 = p1 + 3
            indices.extend([p1, p2, p3])
            indices.extend([p3, p2, p4])
            
        v_idx = 2 * (segments + 1)
        
        # 2. Top cap vertices & indices
        top_center_idx = v_idx
        vertices.extend([0.0, half_h, 0.0, 0.0, 1.0, 0.0, 0.5, 0.5])
        v_idx += 1
        
        top_start = v_idx
        for i in range(segments + 1):
            angle = 2.0 * np.pi * i / segments
            x = radius * np.cos(angle)
            z = radius * np.sin(angle)
            vertices.extend([x, half_h, z, 0.0, 1.0, 0.0, 0.5 + 0.5 * np.cos(angle), 0.5 + 0.5 * np.sin(angle)])
            v_idx += 1
            
        for i in range(segments):
            indices.extend([top_center_idx, top_start + i, top_start + i + 1])
            
        # 3. Bottom cap vertices & indices
        bot_center_idx = v_idx
        vertices.extend([0.0, -half_h, 0.0, 0.0, -1.0, 0.0, 0.5, 0.5])
        v_idx += 1
        
        bot_start = v_idx
        for i in range(segments + 1):
            angle = 2.0 * np.pi * i / segments
            x = radius * np.cos(angle)
            z = radius * np.sin(angle)
            vertices.extend([x, -half_h, z, 0.0, -1.0, 0.0, 0.5 + 0.5 * np.cos(angle), 0.5 + 0.5 * np.sin(angle)])
            v_idx += 1
            
        for i in range(segments):
            indices.extend([bot_center_idx, bot_start + i + 1, bot_start + i]) # Counter-clockwise winding
            
        return np.array(vertices, dtype='f4'), np.array(indices, dtype='i4')

    @staticmethod
    def generate_torus(major_radius=0.28, minor_radius=0.08, radial_segments=32, tubular_segments=16):
        """Generates a 3D Torus (energy donut) with positions, normals, and texture coordinates."""
        vertices = []
        indices = []
        
        for i in range(radial_segments + 1):
            u = i * 2.0 * np.pi / radial_segments
            cos_u = np.cos(u)
            sin_u = np.sin(u)
            
            for j in range(tubular_segments + 1):
                v = j * 2.0 * np.pi / tubular_segments
                cos_v = np.cos(v)
                sin_v = np.sin(v)
                
                # Position
                x = (major_radius + minor_radius * cos_v) * cos_u
                y = minor_radius * sin_v
                z = (major_radius + minor_radius * cos_v) * sin_u
                
                # Normal: vector from center of tube out
                nx = cos_v * cos_u
                ny = sin_v
                nz = cos_v * sin_u
                
                # Texcoords
                tx = i / radial_segments
                ty = j / tubular_segments
                
                vertices.extend([x, y, z, nx, ny, nz, tx, ty])
                
        # Generate indices
        for i in range(radial_segments):
            for j in range(tubular_segments):
                p1 = i * (tubular_segments + 1) + j
                p2 = p1 + tubular_segments + 1
                
                indices.extend([p1, p2, p1 + 1])
                indices.extend([p1 + 1, p2, p2 + 1])
                
        return np.array(vertices, dtype='f4'), np.array(indices, dtype='i4')
